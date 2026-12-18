// Review snapshots only. Never execute an evaluator specified by a pack.
import { randomBytes } from 'node:crypto';
import { pathToFileURL } from 'node:url';
import { requireThat as must, digest, sha, shape } from '../../df-core/core.mjs';
import { canonical, parse } from '../../df-session/canonical.mjs';
import { reference } from '../../df-domain/domain.mjs';
import { inventory } from './files.mjs';
import { createMath, mathName, checkOriginal } from './math.mjs';

const id = x => typeof x === 'string' && /^[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}$/.test(x);
const list = a => Array.isArray(a) && a.every(id) && new Set(a).size === a.length;
const same = (a,b) => must(canonical(a) === canonical(b), 'scope mismatch');
const object = x => must(x !== null && typeof x === 'object' && !Array.isArray(x), 'object');
const nonempty = x => typeof x === 'string' && x.trim() && x.length <= 4096 && !/[\0-\x1f]/.test(x);
const rows = text => text.slice(0,-1).split('\n');

function verifySpec(data, meta) {
  const doc = k => parse(data[k].slice(0,-1));
  const a = doc('assumptions.json');
  shape(a,['schema','historical','defaultPremise','profiles','automatic']);
  must(id(a.schema.split('/')[0]) && a.schema.endsWith('/1') && a.historical === 'unresolved' &&
    a.defaultPremise === null && a.automatic === false, 'premises');
  object(a.profiles);
  const keys = Object.keys(a.profiles);
  must(keys.length > 0 && keys.length <= 64 && list(keys), 'profiles');
  for (const name of keys) {
    const seen = new Set();
    for (let at = name; at !== null;) {
      must(!seen.has(at) && id(at) && Object.hasOwn(a.profiles,at), 'parent');
      seen.add(at);
      const p = a.profiles[at];
      shape(p,['parent','requires']);
      must(list(p.requires) && p.requires.length > 0, 'requirements');
      at = p.parent;
    }
  }
  const back = doc('backprop_spec.json');
  shape(back,['schema','mandatory_holds','automatic','updateLedger','references']);
  must(nonempty(back.schema) && back.automatic === false && back.updateLedger === false, 'automatic');
  same(back.mandatory_holds,meta.mandatory_holds);
  object(back.references);
  must(Object.keys(back.references).length > 0, 'references');
  for (const [key,r] of Object.entries(back.references)) {
    shape(r,['path','sha256','guard','executable']);
    must(id(key) && nonempty(r.path) && id(r.guard) && r.executable === false, 'reference');
    digest(r.sha256);
  }
  const index = doc('evaluators/index.json');
  shape(index,['schema','fixtures','sources','execute']);
  must(index.schema === 'df.fixture-index/1' && index.execute === false &&
    list(index.fixtures) && index.fixtures.length > 0 && list(index.sources), 'fixtures');
  const expected = ['pool.jsonl','clusters.jsonl','assumptions.json','backprop_spec.json','evaluators/index.json'];
  for (const name of index.fixtures) {
    const key = 'controls/' + name + '.json';
    expected.push(key);
    const text = data[key].slice(0,-1);
    const x = JSON.parse(text);
    object(x);
    must(Object.keys(x).length > 0 && (canonical(x) === text || JSON.stringify(x,null,2) === text), 'control format');
  }
  for (const name of index.sources) expected.push('evaluators/' + name + '.py');
  same(expected.sort(),Object.keys(meta.files).sort());
}

export function loadDomain(path, expected = null) {
  const data = inventory(path);
  const meta = parse(data['pack.json'].slice(0,-1));
  shape(meta,['schema','id','version','roster','parent','families','mandatory_holds','count','dispatch','admission','files']);
  must(meta.schema === 'df.drop-in/1' && id(meta.id) && typeof meta.version === 'string' &&
    /^\d+\.\d+\.\d+$/.test(meta.version) && Number.isSafeInteger(meta.count) && meta.count > 0 &&
    meta.count <= 10000 && meta.dispatch === false && meta.admission === false, 'pack');
  must(meta.parent === sha(reference()['pack.json']), 'parent');
  const hashes = Object.fromEntries(Object.entries(data).map(([k,v]) => [k,sha(v)]));
  const domain_pack_sha256 = sha(canonical(hashes));
  if (expected !== null) { digest(expected); must(expected === domain_pack_sha256, 'release pin'); }
  const { 'pack.json': manifest, ...members } = hashes;
  same(members,meta.files);
  const original = meta.id === mathName;
  const checks = original ? checkOriginal(data) : null;
  must(meta.roster === (original ? 'dfv1-title' : 'review-statement'), 'roster');
  object(meta.families);
  const names = Object.keys(meta.families);
  must(names.length > 0 && list(names) && list(meta.mandatory_holds) &&
    Object.values(meta.families).every(m => ['exact_match','hybrid_bound_exact','statistic_bearing','desk_only'].includes(m)), 'family policy');
  verifySpec(data,meta);
  const byId = new Map();
  for (const line of rows(data['clusters.jsonl'])) {
    const row = original ? JSON.parse(line) : parse(line);
    if (!original) shape(row,['id','family']);
    must(id(row.id) && id(row.family) && Object.hasOwn(meta.families,row.family) && !byId.has(row.id), 'cluster');
    byId.set(row.id,row.family);
  }
  const seen = new Set();
  const records = rows(data['pool.jsonl']).map(line => {
    const row = original ? JSON.parse(line) : parse(line);
    if (!original) {
      shape(row,['id','statement','note']);
      must(nonempty(row.note), 'note');
    }
    const title = original ? row.name : row.statement;
    must(nonempty(title) && byId.has(row.id) && !seen.has(row.id), 'row');
    seen.add(row.id);
    const family = byId.get(row.id);
    return { id:row.id, family, mode:meta.families[family], mandatory:meta.mandatory_holds.includes(row.id),
      statementKind:original ? 'title-only' : 'review-question', statementHash:sha(title), rowHash:sha(line) };
  });
  must(seen.size === byId.size && seen.size === meta.count && meta.mandatory_holds.every(k=>seen.has(k)), 'coverage');
  const receipt = { schema:'df.drop-in-receipt/1', domain:meta.id, version:meta.version,
    parent:meta.parent, manifest, domain_pack_sha256, count:meta.count, holds:meta.mandatory_holds.length,
    original, pinned:expected !== null, controls:checks, dispatch:false, admission:false, jobs:0, scored:0 };
  // Issue fresh unlinked handles for a shape rehearsal. No stable hashes, family or hold flags cross.
  const opaque = () => records.map(() => ({ kind:'review', token:randomBytes(16).toString('hex') }));
  return { receipt, records, opaque };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try {
    const [cmd,path,pin,...extra] = process.argv.slice(2);
    must(path && !extra.length && ((cmd === 'create-math' && pin === undefined) || cmd === 'inspect'), 'usage');
    if (cmd === 'create-math') createMath(path);
    console.log(canonical(loadDomain(path,pin).receipt));
  } catch {
    console.error('{"state":"hold","dispatch":false}');
    process.exitCode = 2;
  }
}
