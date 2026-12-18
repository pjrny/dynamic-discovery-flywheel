// Read only fixed data files from an isolated, immutable extraction.
// The caller must run this module and its dependencies from the trusted base.
import { createHash } from 'node:crypto';
import {
  closeSync, constants, fstatSync, lstatSync, openSync, opendirSync,
  readFileSync, readSync, realpathSync,
} from 'node:fs';
import { dirname, isAbsolute, join, normalize, resolve } from 'node:path';
import { canonical, parse, sha } from '../../df-session/canonical.mjs';
import { manifestFixture, validateManifest } from './manifest.mjs';

const manifestFile = 'run-manifest.json';
const exchangeFile = 'exchange.jsonl';
const columns = [
  'pool_id', 'verdict', 'q', 'completeness_tag', 'margin_statistic',
  'margin_threshold', 'evaluator_family', 'framework_version', 'artefact_ref',
];
const families = 'ENUM SIEVE OPT ALG SIM SDP DP GRAPHON QEC TDA OTHER DESK'.split(' ');
const verdicts = ['CONTINUE', 'PARK', 'RETIRED', 'DESK', 'PRIOR'];
const tags = ['bound', 'sieve', 'sampled', 'n/a'];
const grades = [0, 0.25, 0.5, 0.8, 1];
const framework = 'fw-2026-12-09-r2';

function need(ok) {
  if (!ok) throw new Error('submission-held');
}

function base() {
  const data = JSON.parse(readFileSync(new URL('submission-contexts.json', import.meta.url), 'utf8'));
  need(data.schema === 'ddf-submission-contexts/v1' && Array.isArray(data.contexts));
  return data;
}

function directory(path) {
  need(typeof path === 'string' && isAbsolute(path) && !path.includes('\0'));
  need(!path.split(/[\\/]/).includes('..'));
  if (process.platform === 'win32') need(/^[A-Za-z]:[\\/]/.test(path));
  const dir = normalize(resolve(path));
  need(dirname(dir) !== dir);
  for (let part = dir;; part = dirname(part)) {
    const stat = lstatSync(part);
    need(!stat.isSymbolicLink() && stat.isDirectory());
    if (part === dirname(part)) break;
  }
  const real = realpathSync.native(dir);
  need(process.platform === 'win32' ? real.toLowerCase() === dir.toLowerCase() : real === dir);
  const remaining = new Set([manifestFile, exchangeFile]);
  const handle = opendirSync(dir);
  try {
    for (let entry; (entry = handle.readSync()) !== null;) {
      need(entry.isFile() && remaining.delete(entry.name));
    }
    need(remaining.size === 0);
  } finally {
    handle.closeSync();
  }
  return dir;
}

function readFixed(dir, name, cap) {
  const path = join(dir, name);
  const before = lstatSync(path, { bigint: true });
  need(before.isFile() && before.nlink === 1n && before.size > 0n && before.size <= cap);
  if (process.platform !== 'win32') need((before.mode & 0o111n) === 0n);
  const fd = openSync(path, constants.O_RDONLY | (constants.O_NOFOLLOW ?? 0) |
    (constants.O_NONBLOCK ?? 0));
  try {
    const same = s => s.isFile() && s.nlink === 1n && s.dev === before.dev &&
      s.ino === before.ino && s.size === before.size && s.ctimeNs === before.ctimeNs &&
      s.mtimeNs === before.mtimeNs;
    need(same(fstatSync(fd, { bigint: true })));
    const buf = Buffer.alloc(Number(before.size));
    let pos = 0;
    while (pos < buf.length) {
      const n = readSync(fd, buf, pos, buf.length - pos, null);
      need(n > 0);
      pos += n;
    }
    need(same(fstatSync(fd, { bigint: true })) && same(lstatSync(path, { bigint: true })));
    return buf;
  } finally {
    closeSync(fd);
  }
}

function records(raw, maxRows, maxLine) {
  // This profile needs only printable ASCII, compact canonical JSON, and one LF per record.
  // Reject escapes, local paths and contact/credential markers before interpreting fields.
  need(Buffer.isBuffer(raw) && raw.length > 1 && raw.length <= 262144 && raw.at(-1) === 10);
  const text = raw.toString('latin1');
  need(!/[^\x20-\x7e\n]|[\\@%]|:\/\/|[A-Za-z]:\/|"(?:\/|~)|\.\.|\/\//.test(text));
  need(!/(?:api[-_]?key|bearer |private.key|access.token|github_pat_|gh[pousr]_|sk[-_]|quarantine|\.local|handoff\.md|the user|(?:^|["/])(?:workspace|users|home)\/)/i.test(text));
  const lines = text.slice(0, -1).split('\n');
  need(lines.length <= maxRows);
  return lines.map(line => {
    need(line.length > 0 && line.length <= maxLine);
    return parse(line);
  });
}

// A syntax check, never a run identity or evidence decision.
export function parseNative(raw) {
  const rows = records(raw, 600, 1024);
  const ids = new Set();
  for (const r of rows) {
    need(r !== null && typeof r === 'object' && !Array.isArray(r) &&
      Object.keys(r).length === columns.length && columns.every(k => Object.hasOwn(r, k)));
    need(typeof r.pool_id === 'string' && /^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$/.test(r.pool_id));
    need(!ids.has(r.pool_id) && r.framework_version === framework);
    ids.add(r.pool_id);
    need(families.includes(r.evaluator_family) && verdicts.includes(r.verdict) &&
      tags.includes(r.completeness_tag) && grades.includes(r.q));
    const empty = r.margin_statistic === null && r.margin_threshold === null;
    need(empty || (Number.isFinite(r.margin_statistic) && Number.isFinite(r.margin_threshold)));
    need(typeof r.artefact_ref === 'string' && r.artefact_ref.length <= 192 &&
      /^(?:modules|artifacts)\/[A-Za-z0-9_.-]+(?:\/[A-Za-z0-9_.-]+)*\.(?:json|jsonl|csv|md)$/.test(r.artefact_ref) &&
      !r.artefact_ref.split('/').some(segment => segment.startsWith('.')));
    if (['PARK', 'RETIRED'].includes(r.verdict)) need(r.completeness_tag !== 'n/a');
    if (r.evaluator_family === 'SIM') need(['sampled', 'n/a'].includes(r.completeness_tag));
    if (r.evaluator_family === 'DESK' || r.verdict === 'DESK') need(r.completeness_tag === 'n/a');
  }
  return rows;
}

function verify(dir) {
  const ledger = readFixed(dir, exchangeFile, 262144);
  const [manifest] = records(readFixed(dir, manifestFile, 16384), 1, 16383);
  const rows = parseNative(ledger);
  const digest = createHash('sha256').update(ledger).digest('hex');
  const manifestDigest = sha(manifest);
  const matches = base().contexts.filter(c => c.manifest_sha256 === manifestDigest);
  need(matches.length === 1);
  const { trust, members } = matches[0];
  need(trust.outputs[exchangeFile] === digest);
  const result = validateManifest(manifest, trust);
  need(result.valid === true && result.admission === false && result.activation === false &&
    result.manifest_sha256 === manifestDigest && manifest.outputs[exchangeFile] === digest);
  const ids = rows.map(r => r.pool_id);
  need(manifest.framework_version === framework && manifest.cohort.size === rows.length &&
    manifest.cohort.membership_sha256 === sha(ids) && members.length === rows.length);
  rows.forEach((row, i) => {
    const [id, family, measurement] = members[i];
    need(row.pool_id === id && row.evaluator_family === family);
    // A desk-only event has no scientific grade. Never turn it into a numeric zero.
    need(family !== 'DESK' && row.verdict !== 'DESK');
    need(measurement === 'exact' ? row.margin_statistic === null :
      measurement === 'statistic' && Number.isFinite(row.margin_statistic));
  });
  return { status: 'PASS', mode: 'prospective-strict', rows: rows.length,
    admission: false, activation: false, publication: false, comparable: false };
}

export function checkSubmission(path) {
  try {
    return verify(directory(path));
  } catch {
    throw new Error('submission-held');
  }
}

// This factory only produces a public format example. The gate never derives trust from it.
export function syntheticSubmission() {
  const { example, contexts } = base();
  const fixture = contexts.find(c => c.trust.evidence_class === 'control');
  const { manifest } = manifestFixture(fixture.trust.outputs);
  return {
    [manifestFile]: Buffer.from(canonical(manifest) + '\n'),
    [exchangeFile]: Buffer.from(canonical(example) + '\n'),
  };
}

export function gateCLI(args) {
  try {
    need(args.length === 3 && args[0] === '--mode' && args[1] === 'prospective-strict');
    process.stdout.write(JSON.stringify(checkSubmission(args[2])) + '\n');
  } catch {
    process.stdout.write('{"status":"HOLD","admission":false,"activation":false,"publication":false,"comparable":false}\n');
    process.exitCode = 2;
  }
}

if (import.meta.main) gateCLI(process.argv.slice(2));
