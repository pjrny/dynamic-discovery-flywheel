import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { sha, requireThat as must } from '../../df-core/core.mjs';
import { canonical } from '../../df-session/canonical.mjs';
import { reference } from '../../df-domain/domain.mjs';
import { mathSpec, checkMath } from '../math-controls.mjs';
import { plainDirectory } from './files.mjs';

export const mathName = 'math-open-fw-2026-12-09-r2';
const line = value => canonical(value) + '\n';

export function mathFiles() {
  const parent = reference();
  const { families, controls, assumptions, backprop } = mathSpec();
  const data = {
    'pool.jsonl': parent['pool.jsonl'].toString('utf8'),
    'clusters.jsonl': parent['clusters.jsonl'].toString('utf8'),
    'assumptions.json': line(assumptions),
    'backprop_spec.json': line(backprop),
    'evaluators/index.json': line({ schema: 'df.fixture-index/1', fixtures: Object.keys(controls).sort(),
      sources: [], execute: false })
  };
  for (const [name, fixture] of Object.entries(controls)) data['controls/' + name + '.json'] = line(fixture);
  data['pack.json'] = line({
    schema: 'df.drop-in/1', id: mathName, version: '1.0.0', roster: 'dfv1-title',
    parent: sha(parent['pack.json']), families, mandatory_holds: ['K3'], count: 600,
    dispatch: false, admission: false,
    files: Object.fromEntries(Object.entries(data).map(([k,v]) => [k,sha(v)]))
  });
  return data;
}

// Materialize from the existing byte-verified pool without modifying its files.
export function createMath(path) {
  const root = resolve(path);
  plainDirectory(dirname(root));
  const data = mathFiles();
  mkdirSync(root, { mode: 0o700 });
  for (const d of ['controls','evaluators']) mkdirSync(join(root,d), { mode: 0o700 });
  for (const [k,v] of Object.entries(data)) writeFileSync(join(root,k), v, { flag: 'wx', mode: 0o600 });
}

export function checkOriginal(data) {
  const expected = mathFiles();
  must(canonical(data) === canonical(expected), 'original scope');
  const results = {};
  for (const key of Object.keys(mathSpec().controls)) {
    results[key] = checkMath(key, JSON.parse(data['controls/' + key + '.json']));
    must(results[key].status === 'PASS', 'CONTROL_FAIL');
  }
  return results;
}
