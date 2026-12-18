// Offline candidate files and diagnostics only. No unseal, submission or admission API.
import { createHash, randomUUID } from 'node:crypto'
import { closeSync, constants, fstatSync, fsyncSync, linkSync, lstatSync, mkdirSync,
  openSync, readFileSync, realpathSync, unlinkSync, writeFileSync } from 'node:fs'
import { types } from 'node:util'
import { isAbsolute, join, resolve } from 'node:path'
import { canonical, parseCanonical, sha } from '../df-kernel/engine/jcs.mjs'

const families = 'ENUM SIEVE ALG OPT SIM SDP DP DESK GRAPHON QEC TDA OTHER'.split(' ')
const fields = ['pool_id','verdict','q','completeness_tag','margin_statistic',
  'margin_threshold','evaluator_family','framework_version','artefact_ref']
const closed = Object.freeze({ nativeExchangeOpen:false, admission:false })
const hash = text => createHash('sha256').update(text,'utf8').digest('hex')
const byteSize = text => Buffer.byteLength(text,'utf8')
function need(ok, code) {
  if (!ok) throw new TypeError(code)
}
function exact(x, keys) {
  need(x && typeof x === 'object' && !Array.isArray(x) && Object.keys(x).length === keys.length &&
       keys.every(k => Object.hasOwn(x,k)), 'unexpected-shape')
}
function digest(x) {
  need(typeof x === 'string' && /^[a-f0-9]{64}$/.test(x), 'opaque-digest')
}
function copy(x) {
  const text = canonical(x)
  need(byteSize(text) <= 1_048_576, 'input-limit')
  return parseCanonical(text)
}
function list(rows, max) {
  need(Array.isArray(rows) && rows.length > 0 && rows.length <= max, 'row-count')
}
const compare = (a,b) => a < b ? -1 : a > b ? 1 : 0

// The run id commits to its context and a per-run nonce before any outcome exists.
// A changed outcome under that same id must be logged as a new run, never a retry.
export function nativeShard(input) {
  const x = copy(input)
  exact(x, ['nonce','context','pool','rows'])
  digest(x.nonce)
  digest(x.context)
  list(x.rows,600)
  const pool = '51f51a88a1cd0ee707d80843b4cc8467e28c0c0170aabb24a5b21b93a12debf0'
  need(x.pool === pool, 'pool-pin')
  const runId = sha(['df.native-shard/1',pool,x.context,x.nonce])
  const counted = Object.hasOwn(x.rows[0] ?? {},'run_count')
  const columns = counted ? [...fields,'run_count'] : fields
  const ids = new Set()
  for (const r of x.rows) {
    exact(r,columns)
    const {pool_id:id, verdict:v, evaluator_family:f, margin_statistic:m, margin_threshold:t} = r
    need(typeof id === 'string' && /^(?:[A-Z]{1,6}-?[0-9]{1,6}|[1-9][0-9]{0,5})$/.test(id) &&
         !ids.has(id),'pool-id')
    ids.add(id)
    need(r.framework_version === 'fw-2026-12-09-r2' && families.includes(f),'edition-or-family')
    need(['CONTINUE','PARK','RETIRED','DESK','PRIOR'].includes(v),'verdict')
    const empty = m === '' && t === ''
    need(empty || (Number.isFinite(m) && Number.isFinite(t)), 'margin-pair')
    if (['ENUM','SIEVE','ALG','DP','DESK'].includes(f)) need(empty, 'exact-margin')
    if (v === 'DESK') {
      need(r.q === null && r.completeness_tag === 'n/a' && empty,'desk-unscored')
    } else {
      need(f !== 'DESK' && [0,0.25,0.5,0.8,1].includes(r.q) &&
           ['bound','sieve','sampled'].includes(r.completeness_tag),'grade')
      if (f === 'SIM') need(r.completeness_tag === 'sampled','sim-tag')
    }
    need(typeof r.artefact_ref === 'string' &&
         /^artifacts\/[a-f0-9]{64}\.json$/.test(r.artefact_ref),'opaque-reference')
    if (counted) need(Number.isSafeInteger(r.run_count) && r.run_count >= 0,'run-count')
  }
  // The allowlists above exclude delimiters, spreadsheet commands and free text.
  x.rows.sort((a,b) => compare(a.pool_id,b.pool_id))
  const csv = [columns.join(','), ...x.rows.map(r => columns.map(k => r[k]).join(','))].join('\n')+'\n'
  return { runId, pool, context:x.context, path:'exchange/runs/'+runId+'.csv',
    sha256:hash(csv), csv, count:x.rows.length, verification:'UNVERIFIED', ...closed }
}

function directory(path, create) {
  if (create) {
    try { mkdirSync(path,{mode:0o700}) }
    catch (e) { if (e.code !== 'EEXIST') throw e }
  }
  need(lstatSync(path).isDirectory() && realpathSync.native(path) === path,'unsafe-directory')
  return path
}
function retry(path, csv) {
  const s = lstatSync(path)
  need(s.isFile() && s.nlink === 1 && s.size === byteSize(csv),'shard-conflict')
  const fd = openSync(path,constants.O_RDONLY | (constants.O_NOFOLLOW ?? 0))
  try {
    const f = fstatSync(fd)
    need(f.isFile() && f.nlink === 1 && f.dev === s.dev && f.ino === s.ino &&
         f.size === s.size && readFileSync(fd).equals(Buffer.from(csv)),'shard-conflict')
  } finally { closeSync(fd) }
}

// The parent directory is operator-controlled and quiescent. Publish complete
// bytes with an exclusive link. Never fall back to a replacing rename.
export function writeShard(root, input) {
  const {csv,...receipt} = nativeShard(input)
  need(typeof root === 'string' && !/^[\\/]{2}/.test(root) && isAbsolute(root) && resolve(root) === root,'unsafe-root')
  const out = directory(join(directory(root,false),'exchange'),true)
  const dir = directory(join(out,'runs'),true)
  const path = join(dir,receipt.runId+'.csv')
  const temp = join(dir,'.pending-'+randomUUID())
  const fd = openSync(temp,'wx',0o600)
  let duplicate = false
  try {
    try { writeFileSync(fd,csv); fsyncSync(fd) } finally { closeSync(fd) }
    try { linkSync(temp,path) }
    catch (e) {
      if (e.code !== 'EEXIST') throw e
      retry(path,csv)
      duplicate = true
    }
  } finally { unlinkSync(temp) }
  return {...receipt, duplicate}
}

const limit = 4096
const maxRows = 32
function rollup(input) {
  const x = copy(input)
  exact(x,['runId','rows'])
  digest(x.runId)
  list(x.rows,2048)
  const keys = new Map()
  for (const r of x.rows) {
    exact(r,['batch','family','checked','held','deferred','withdrawn','controlsFailed','total'])
    need(families.includes(r.family) && Number.isSafeInteger(r.batch) &&
         r.batch >= 1 && r.batch <= 1_000_000, 'batch')
    for (const k of ['checked','held','deferred','withdrawn','controlsFailed','total']) {
      need(Number.isSafeInteger(r[k]) && r[k] >= 0 && r[k] <= 1_000_000, 'counter')
    }
    need(r.total > 0 && r.total === r.checked+r.held+r.deferred+r.withdrawn+r.controlsFailed,'sum')
    const key = r.batch+'/'+r.family
    if (keys.has(key)) need(canonical(keys.get(key)) === canonical(r),'summary-conflict')
    keys.set(key,r)
  }
  const rows = [...keys.values()].sort((a,b) => a.batch-b.batch || compare(a.family,b.family))
  return {runId:x.runId, rows}
}

// Only aggregate counters. The envelopes do not carry pool ids or native results.
export function telemetryPages(input) {
  const {runId, rows} = rollup(input)
  const report = sha(['df.counters/1',runId,rows])
  const pages = []
  let batch = []
  function encode(group) {
    return canonical({schema:'df.counters/1',runId,report,page:pages.length,rows:group})
  }
  function flush() {
    const body = encode(batch)
    need(batch.length > 0 && byteSize(body) <= limit, 'wire-limit')
    pages.push({idempotencyKey:hash(body),body})
    batch = []
  }
  for (const row of rows) {
    if (batch.length === maxRows || byteSize(encode([...batch,row])) > limit) flush()
    batch.push(row)
  }
  flush()
  return { report, pages, count:rows.length, release:'REVIEW_REQUIRED', ...closed }
}

// Rebuild against a separately retained commitment before reporting totals.
// Retries are byte-identical or fail. Partial or rebatched sets are never counted.
export function readPages(input, expected) {
  digest(expected)
  need(!types.isProxy(input) && Array.isArray(input) && Object.getPrototypeOf(input) === Array.prototype &&
       Reflect.ownKeys(input).length === input.length+1,'page-array')
  list(input,4096)
  const unique = new Map()
  for (let i=0; i<input.length; i++) {
    const p = copy(Object.getOwnPropertyDescriptor(input,i)?.value)
    exact(p,['idempotencyKey','body'])
    need(typeof p.body === 'string' && byteSize(p.body) <= limit &&
         p.idempotencyKey === hash(p.body),'wire-digest')
    const data = parseCanonical(p.body)
    exact(data,['schema','runId','report','page','rows'])
    digest(data.runId)
    list(data.rows,maxRows)
    need(data.schema === 'df.counters/1' && data.report === expected &&
         Number.isSafeInteger(data.page) && data.page >= 0 && data.page < 2048,'report')
    const seen = unique.get(data.page)
    if (seen) need(seen.body === p.body,'page-conflict')
    unique.set(data.page,{...data,body:p.body})
  }
  const ordered = [...unique.values()].sort((a,b) => a.page-b.page)
  const rows = ordered.flatMap(p => p.rows)
  list(rows,2048)
  const runId = ordered[0].runId
  const rebuilt = telemetryPages({runId,rows})
  need(rebuilt.report === expected && rebuilt.pages.length === ordered.length &&
       ordered.every((p,i) => rebuilt.pages[i].body === p.body),'incomplete-or-changed')
  return {runId,report:expected,rows,retries:input.length-ordered.length,
    release:'REVIEW_REQUIRED', ...closed}
}

// Prospective diagnostic layout. This is deliberately not a native membership
// commitment. Family labels and complete rosters stay with the coordinator.
export function tilePlan(input) {
  const x = copy(input)
  exact(x,['runId','members'])
  digest(x.runId)
  list(x.members,191)
  need(x.members.length === 191,'cohort-count')
  const ids = new Set()
  for (const m of x.members) {
    exact(m,['unit','family'])
    digest(m.unit)
    need(!ids.has(m.unit) && families.includes(m.family),'member')
    ids.add(m.unit)
  }
  x.members.sort((a,b) => compare(a.family,b.family) || compare(a.unit,b.unit))
  const cohort = sha(['df.tile-cohort/1',x.members])
  const tiles = Array.from({length:8}, (_,i) => ({tile:i+1,units:[]}))
  x.members.forEach((m,i) => tiles[i%8].units.push(m.unit))
  return {runId:x.runId,cohort,tiles,plan:sha(['df.tile-plan/1',x.runId,cohort,tiles]),...closed}
}

function history(plan,events) {
  digest(plan)
  const rows = copy(events)
  need(Array.isArray(rows) && rows.length <= 2048,'history')
  let head = sha(['df.tile-events/1',plan])
  const proofs = new Set()
  for (const row of rows) {
    exact(row,['tile','proof','status'])
    digest(row.proof)
    need(Number.isInteger(row.tile) && row.tile >= 1 && row.tile <= 8 &&
         !proofs.has(row.proof) && ['sealed','exposed','unknown'].includes(row.status),'event')
    proofs.add(row.proof)
    head = sha([head,row])
  }
  return {head,rows}
}

export function exposureHead(plan, events) {
  return history(plan,events).head
}

export function diagnoseTiles(input,expectedPlan,events,expectedHead,studyState) {
  const {runId,plan,tiles} = tilePlan(input)
  need(plan === expectedPlan && ['sealed','TAINTED_ANALYSIS_ONLY'].includes(studyState),'plan-or-study')
  const {head,rows} = history(plan,events)
  need(head === expectedHead,'history-drift')
  let tainted = studyState === 'TAINTED_ANALYSIS_ONLY'
  const states = tiles.map(({tile}) => ({tile,status:'unseen'}))
  for (const e of rows) {
    if (e.status !== 'sealed') tainted = true
    const t = states[e.tile-1]
    if (e.status !== 'sealed') t.status = 'tainted'
    else if (t.status === 'unseen') t.status = 'sealed-observation'
  }
  return {runId,plan,head,states,study:tainted ? 'TAINTED_ANALYSIS_ONLY' : 'UNVERIFIED',
    independent:false, ...closed}
}
