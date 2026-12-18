import { lstatSync, readFileSync, readdirSync } from 'node:fs';
import { join, resolve, dirname } from 'node:path';
import { requireThat as must } from '../../df-core/core.mjs';

export function plainDirectory(path) {
  const root = resolve(path);
  for (let p = root; ; p = dirname(p)) {
    const info = lstatSync(p);
    must(info.isDirectory() && !info.isSymbolicLink(), 'directory');
    if (p === dirname(p)) break;
  }
  return root;
}

// Coordinator input must be a quiescent copy. Do not use a shared writable inbox.
export function inventory(path) {
  const root = plainDirectory(path);
  const result = Object.create(null);
  let total = 0;
  function visit(dir) {
    const here = join(root, dir);
    const entries = readdirSync(here);
    must(entries.length > 0 && entries.length <= 128, 'directory size');
    for (const name of entries) {
      const key = dir + name;
      const file = join(root, key);
      const stat = lstatSync(file);
      must(!stat.isSymbolicLink(), 'link');
      if (stat.isDirectory()) {
        if (['.local', '__pycache__'].includes(name)) continue;
        must(!dir && ['controls', 'evaluators'].includes(name), 'folder');
        visit(key + '/');
        continue;
      }
      must(stat.isFile() && stat.nlink === 1 && stat.size > 0 &&
        stat.size <= 2 ** 21 && (total += stat.size) <= 2 ** 24, 'member');
      must(/^(?:pack\.json|(?:pool|clusters)\.jsonl|(?:assumptions|backprop_spec)\.json|controls\/[a-z][a-z0-9_-]{0,62}\.json|evaluators\/(?:index\.json|[a-z][a-z0-9_-]{0,62}\.py))$/.test(key), 'member name');
      const bytes = readFileSync(file);
      const text = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(bytes).replaceAll('\r\n','\n');
      must(bytes.length === stat.size && !/[\r\0\uFEFF]/.test(text) && text.endsWith('\n'), 'encoding');
      result[key] = text;
    }
  }
  visit('');
  return result;
}
