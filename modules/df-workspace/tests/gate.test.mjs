import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import {
  chmodSync, linkSync, mkdirSync, mkdtempSync, realpathSync, rmSync,
  symlinkSync, unlinkSync, writeFileSync,
} from 'node:fs';
import { tmpdir } from 'node:os';
import { basename, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import { canonical } from '../../df-session/canonical.mjs';
import { manifestFixture } from '../engine/manifest.mjs';
import { checkSubmission, parseNative, syntheticSubmission } from '../engine/registry-validator.mjs';

const ledger = 'exchange.jsonl';
const meta = 'run-manifest.json';
const wire = row => Buffer.from(canonical(row) + '\n');
const row = JSON.parse(syntheticSubmission()[ledger]);
const digest = bytes => createHash('sha256').update(bytes).digest('hex');

function runFolder(t) {
  const parent = realpathSync(tmpdir());
  const tmp = mkdtempSync(join(parent, 'df-gate-'));
  t.after(() => {
    assert.equal(dirname(tmp), parent);
    assert.match(basename(tmp), /^df-gate-[A-Za-z0-9]+$/);
    rmSync(tmp, { recursive: true });
  });
  const dir = join(tmp, 'run');
  mkdirSync(dir);
  for (const [name, bytes] of Object.entries(syntheticSubmission())) {
    writeFileSync(join(dir, name), bytes, { flag: 'wx', mode: 0o600 });
  }
  return dir;
}

function cli(entry, ...args) {
  const script = fileURLToPath(new URL(entry, import.meta.url));
  const child = spawnSync(process.execPath, [script, ...args], {
    cwd: dirname(script), encoding: 'utf8', timeout: 15000,
  });
  assert.equal(child.stderr, '');
  return { status: child.status, output: JSON.parse(child.stdout) };
}

test('a fixed synthetic control checks format without release or comparison rights', t => {
  const dir = runFolder(t);
  const result = checkSubmission(dir);
  assert.deepEqual(result, { status: 'PASS', mode: 'prospective-strict', rows: 1,
    admission: false, activation: false, publication: false, comparable: false });
  assert.deepEqual(cli('../scripts/check-submission.mjs', dir), { status: 0, output: result });
  assert.deepEqual(cli('../engine/registry-validator.mjs', '--mode', 'prospective-strict', dir),
    { status: 0, output: result });
});

test('the command accepts one absolute directory, with no bypass mode or untrusted echo', t => {
  const dir = runFolder(t);
  for (const args of [[], ['relative'], [dir, 'another']]) {
    assert.equal(cli('../scripts/check-submission.mjs', ...args).status, 2);
  }
  assert.equal(cli('../engine/registry-validator.mjs', '--mode', 'historical-read-only', dir).status, 2);
  writeFileSync(join(dir, meta), 'NOT-TO-BE-LOGGED');
  const failure = cli('../scripts/check-submission.mjs', dir);
  assert.equal(failure.status, 2);
  assert.equal(failure.output.status, 'HOLD');
  assert.equal(JSON.stringify(failure.output).includes('NOT-TO-BE-LOGGED'), false);
});

test('a contributor recomputing a matching output and manifest cannot mint base trust', t => {
  const dir = runFolder(t);
  const raw = wire({ ...row, verdict: 'CONTINUE' });
  assert.equal(parseNative(raw).length, 1);
  writeFileSync(join(dir, ledger), raw);
  assert.throws(() => checkSubmission(dir), /submission-held/);
  const { manifest } = manifestFixture({ [ledger]: digest(raw) });
  writeFileSync(join(dir, meta), wire(manifest));
  assert.throws(() => checkSubmission(dir), /submission-held/);
});

test('mutated pinned context, membership, outputs or authority are held', t => {
  const dir = runFolder(t);
  const original = JSON.parse(syntheticSubmission()[meta]);
  const other = digest('different');
  for (const key of ['governance_sha256', 'registry_sha256', 'assumption_profile_sha256',
    'evaluator_sha256', 'controls_sha256', 'method_sha256', 'runtime_sha256', 'scope_sha256']) {
    writeFileSync(join(dir, meta), wire({ ...original, [key]: other }));
    assert.throws(() => checkSubmission(dir));
  }
  for (const change of [
    { cohort: { ...original.cohort, membership_sha256: other } },
    { outputs: { ['../' + ledger]: other } }, { locks_verified: false },
    { admission: true }, { isolation_tier: 'multi-instance-independent' }, { evidence_class: 'archive' },
  ]) {
    writeFileSync(join(dir, meta), wire({ ...original, ...change }));
    assert.throws(() => checkSubmission(dir));
  }
});

test('native shape is closed, with no optional tenth field, legacy rewrite or scoring coercion', () => {
  assert.deepEqual(parseNative(wire(row)), [row]);
  for (const q of [0, 0.25, 0.5, 0.8, 1]) assert.equal(parseNative(wire({ ...row, q }))[0].q, q);
  const { margin_threshold, ...missing } = row;
  assert.throws(() => parseNative(wire(missing)));
  for (const change of [
    { pool_id: 3 }, { pool_id: '' }, { verdict: 'KILL' }, { verdict: 'RESURRECTED' },
    { evaluator_family: 'unknown' }, { completeness_tag: 'other' }, { completeness_tag: 'n/a' },
    { evaluator_family: 'SIM' }, { evaluator_family: 'DESK' }, { q: null }, { q: false },
    { q: '0.5' }, { q: 0.1 }, { run_count: 1 }, { price: 0 }, { margin_threshold: 0 },
    { margin_statistic: '' }, { framework_version: 'other' },
  ]) assert.throws(() => parseNative(wire({ ...row, ...change })));
  const statistic = { ...row, evaluator_family: 'SIM', completeness_tag: 'sampled',
    margin_statistic: 0, margin_threshold: 0.25 };
  assert.equal(parseNative(wire(statistic)).length, 1);
  assert.throws(() => parseNative(Buffer.concat([wire(row), wire(row)])));
});

test('contact, credential, local, remote and traversal strings cannot be references', () => {
  for (const ref of ['artifacts/user' + '@' + 'example.invalid.md', 'artifacts/api_key.md',
    'artifacts/quarantine/data.json', 'artifacts/../other.md', 'artifacts/.hidden/x.json',
    'artifacts/path\\x.json', 'https://example.invalid/x', 'file:///sample.json', 'artifacts/x.mjs']) {
    assert.throws(() => parseNative(wire({ ...row, artefact_ref: ref })));
  }
});

test('canonical wire denies duplicate keys, malformed bytes, alternate numbers and framing', t => {
  const dir = runFolder(t);
  for (const [name, raw] of Object.entries(syntheticSubmission())) {
    const path = join(dir, name);
    const [firstKey] = Object.keys(JSON.parse(raw));
    const duplicate = Buffer.from('{"' + firstKey + '":null,' + raw.toString().slice(1));
    for (const data of [Buffer.alloc(0), duplicate, Buffer.from([0xff, 10]),
      Buffer.concat([Buffer.from([0xef, 0xbb, 0xbf]), raw]), Buffer.concat([raw, Buffer.from('\n')]),
      raw.subarray(0, raw.length - 1), Buffer.from(raw.toString().trimEnd() + '\r\n'),
      Buffer.alloc(name === meta ? 16385 : 262145, 32)]) {
      writeFileSync(path, data);
      assert.throws(() => checkSubmission(dir));
    }
    writeFileSync(path, raw);
  }
  assert.throws(() => parseNative(Buffer.from(wire(row).toString().replace('"q":0.5', '"q":0.50'))));
});

test('extra members block the submission before loading any payload', t => {
  const dir = runFolder(t);
  for (const name of ['.hidden', 'solver.mjs', 'submission-contexts.json']) {
    writeFileSync(join(dir, name), 'not a module');
    assert.throws(() => checkSubmission(dir));
    unlinkSync(join(dir, name));
  }
  mkdirSync(join(dir, 'extra'));
  assert.throws(() => checkSubmission(dir));
});

test('real directory aliases, traversals and non-regular leaves are refused', t => {
  const dir = runFolder(t);
  const alias = join(dirname(dir), 'alias');
  symlinkSync(dir, alias, process.platform === 'win32' ? 'junction' : 'dir');
  assert.throws(() => checkSubmission(alias));
  assert.throws(() => checkSubmission(dir + '/../run'));
  assert.throws(() => checkSubmission(dir + '\\..\\run'));
  assert.throws(() => checkSubmission(join(dir, ledger)));
  unlinkSync(join(dir, meta));
  mkdirSync(join(dir, meta));
  assert.throws(() => checkSubmission(dir));
});

test('a second hard link to the ledger and a missing ledger both fail', t => {
  const dir = runFolder(t);
  const target = join(dir, ledger);
  assert.equal(checkSubmission(dir).status, 'PASS');
  linkSync(target, join(dirname(dir), 'copy'));
  assert.throws(() => checkSubmission(dir));
  unlinkSync(target);
  assert.throws(() => checkSubmission(dir));
});

test('executable modes are held on POSIX',
  { skip: process.platform === 'win32' }, t => {
    const dir = runFolder(t);
    const target = join(dir, ledger);
    chmodSync(target, 0o700);
    assert.throws(() => checkSubmission(dir));
  });

test('a symbolic link to an otherwise valid ledger is held', t => {
  const dir = runFolder(t);
  const target = join(dir, ledger);
  const outside = join(dirname(dir), 'elsewhere');
  writeFileSync(outside, syntheticSubmission()[ledger]);
  unlinkSync(target);
  try {
    symlinkSync(outside, target, 'file');
  } catch (err) {
    if (process.platform === 'win32' && err.code === 'EPERM') {
      return t.skip('file symlink creation unavailable on this host');
    }
    throw err;
  }
  assert.throws(() => checkSubmission(dir));
});
