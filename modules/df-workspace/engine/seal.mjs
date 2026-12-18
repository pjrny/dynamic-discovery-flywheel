// Optional host-side archive of fixed public reference bytes. Never project this module.
import { createCipheriv, createDecipheriv, createHash, randomBytes } from 'node:crypto';
import { closeSync, constants, fchmodSync, fstatSync, fsyncSync, lstatSync, mkdirSync,
  openSync, readSync, readdirSync, realpathSync, writeFileSync } from 'node:fs';
import { dirname, isAbsolute, join, relative, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const win = process.platform === 'win32';
const anchor = 'eb1e1a47b07199fbc47802290b0529456cac85183d536546fed8ffb923754090';
const original = 'ea91f118396c79199bc4e954ff6f593dbc3d37f8';
const prefix = Buffer.concat([Buffer.from('DFSEAL1\0'), Buffer.from(anchor, 'hex')]);
const archiveName = 'archive.gcm', total = 3836207;
const hash = b => createHash('sha256').update(b).digest('hex');
const readFlags = constants.O_RDONLY | (constants.O_NOFOLLOW ?? 0) | (constants.O_NONBLOCK ?? 0);
const need = ok => { if (!ok) throw new Error('archive-held'); };
const eq = (a,b) => win ? a.toLowerCase() === b.toLowerCase() : a === b;
const same = (a,b) => a.dev === b.dev && a.ino === b.ino;

function absolute(path) {
  need(typeof path === 'string' && isAbsolute(path) && !path.includes('\0'));
  need(!path.split(/[\\/]/).some(x => x === '.' || x === '..'));
  if (win) {
    need(/^[a-z]:[\\/]/i.test(path) && !path.slice(2).includes(':'));
    need(path.split(/[\\/]/).every(x => !/[. ]$/.test(x)));
  }
  const p = resolve(path);
  need(dirname(p) !== p);
  return p;
}

function directory(p) {
  const info = lstatSync(p);
  for (let part = p;; part = dirname(part)) {
    const s = lstatSync(part);
    need(s.isDirectory() && !s.isSymbolicLink());
    if (part === dirname(part)) break;
  }
  need(eq(realpathSync.native(p), p) && same(info, lstatSync(p)));
  return info;
}

function readRegular(path, cap, sealed = false) {
  const parent = directory(dirname(path)), info = lstatSync(path);
  need(info.isFile() && !info.isSymbolicLink() && info.nlink === 1 && info.size <= cap);
  need(eq(realpathSync.native(path), path));
  if (sealed && !win) need((info.mode & 0o7777) === 0o400);
  const fd = openSync(path, readFlags);
  let bytes;
  try {
    const start = fstatSync(fd);
    need(start.isFile() && start.nlink === 1 && same(start, info) && start.size === info.size);
    bytes = Buffer.alloc(start.size);
    for (let offset = 0; offset < bytes.length;) {
      const n = readSync(fd, bytes, offset, bytes.length - offset, offset);
      need(n > 0);
      offset += n;
    }
    const end = fstatSync(fd);
    need(end.size === start.size && end.mtimeMs === start.mtimeMs && end.nlink === 1);
    need(same(end, lstatSync(path)) && same(parent, directory(dirname(path))));
    return bytes;
  } catch (error) {
    bytes?.fill(0);
    throw error;
  } finally { closeSync(fd); }
}

function pinned(path, size, sha256) {
  const bytes = readRegular(path, size * 2);
  if (bytes.length === size && hash(bytes) === sha256) return bytes;
  // Permit only exact CRLF checkout expansion of the pinned LF original.
  let n = 0;
  for (let i = 0; i < bytes.length; i++) {
    if (bytes[i] === 13 && bytes[i + 1] === 10) continue;
    bytes[n++] = bytes[i];
  }
  bytes.fill(0, n);
  const normalized = bytes.subarray(0, n);
  if (n === size && hash(normalized) === sha256) return normalized;
  bytes.fill(0);
  throw new Error('archive-held');
}

function members() {
  const indexFile = fileURLToPath(new URL('../registry/native-index.json', import.meta.url));
  const index = JSON.parse(pinned(indexFile, 56466, anchor).toString('utf8'));
  need(index.schema === 'df.partition/1' && index.original === original);
  const selected = Object.keys(index.files).filter(k => index.files[k].bucket.startsWith('deny-')).sort();
  need(selected.length === 211 && new Set(selected.map(k => k.toLowerCase())).size === selected.length);
  let offset = 0;
  const rows = selected.map(name => {
    need(name.split('/').every(k => /^[a-zA-Z0-9_][a-zA-Z0-9_.-]*$/.test(k) && !k.endsWith('.')));
    const {size, sha256} = index.files[name];
    need(Number.isSafeInteger(size) && size >= 0 && /^[a-f0-9]{64}$/.test(sha256));
    const row = {name, size, sha256, offset};
    offset += size;
    return row;
  });
  need(offset === total);
  return rows;
}

function encrypt(key, source, rows) {
  const plain = Buffer.alloc(total);
  try {
    for (const {name, size, sha256, offset} of rows) {
      const bytes = pinned(join(source, name), size, sha256);
      try { bytes.copy(plain, offset); } finally { bytes.fill(0); }
    }
    const nonce = randomBytes(12);
    const cipher = createCipheriv('aes-256-gcm', key, nonce, { authTagLength: 16 });
    cipher.setAAD(prefix);
    return Buffer.concat([prefix, nonce, cipher.update(plain), cipher.final(), cipher.getAuthTag()]);
  } finally { plain.fill(0); }
}

function writeNew(out, blob) {
  const parent = directory(dirname(out));
  mkdirSync(out, {mode: 0o700});
  const info = directory(out);
  need(same(parent, directory(dirname(out))));
  const path = join(out, archiveName);
  const fd = openSync(path, 'wx', 0o600);
  try {
    need(same(info, directory(out)) && fstatSync(fd).nlink === 1);
    writeFileSync(fd, blob);
    if (!win) fchmodSync(fd, 0o400);
    fsyncSync(fd);
  } finally { closeSync(fd); }
  if (!win) {
    const dir = openSync(out, readFlags | constants.O_DIRECTORY);
    try {
      need(same(info, fstatSync(dir)));
      fchmodSync(dir, 0o500);
    } finally { closeSync(dir); }
  }
}

function verify(key, dir, rows) {
  const info = directory(dir);
  if (!win) need((info.mode & 0o7777) === 0o500);
  const names = readdirSync(dir);
  need(names.length === 1 && names[0] === archiveName);
  const length = prefix.length + 12 + total + 16;
  const blob = readRegular(join(dir, archiveName), length, true);
  need(blob.length === length && blob.subarray(0, prefix.length).equals(prefix));
  const nonce = blob.subarray(prefix.length, prefix.length + 12);
  const cipher = createDecipheriv('aes-256-gcm', key, nonce, { authTagLength: 16 });
  cipher.setAAD(prefix);
  cipher.setAuthTag(blob.subarray(-16));
  const plain = cipher.update(blob.subarray(prefix.length + 12, -16));
  try {
    need(cipher.final().length === 0 && plain.length === total);
    for (const {offset, size, sha256} of rows) need(hash(plain.subarray(offset, offset + size)) === sha256);
    need(same(info, directory(dir)));
    return { schema: 'df.archive/1', original, index_sha256: anchor, files: rows.length, bytes: total,
      content_sha256: createHash('sha256').update(prefix).update(plain).digest('hex'),
      archive_sha256: hash(blob), protection: win ? 'host-acl-unverified' : 'posix-0500',
      activation: false };
  } finally { plain.fill(0); }
}

function withKey(key, operation) {
  let copy;
  try {
    need(Buffer.isBuffer(key) && key.length === 32);
    copy = Buffer.from(key);
    return operation(copy, members());
  } catch { throw new Error('archive-held'); }
  finally { copy?.fill(0); }
}

export function sealArchive(key, sourceRoot, outNewDirectory) {
  return withKey(key, (local, rows) => {
    const source = absolute(sourceRoot), out = absolute(outNewDirectory);
    const before = directory(source);
    const rel = relative(source, out);
    need(isAbsolute(rel) || rel === '..' || rel.startsWith('..' + sep));
    directory(dirname(out));
    const blob = encrypt(local, source, rows);
    need(same(before, directory(source)));
    writeNew(out, blob);
    const receipt = verify(local, out, rows);
    need(receipt.archive_sha256 === hash(blob));
    return receipt;
  });
}

export function verifyArchive(key, directoryPath) {
  return withKey(key, (local, rows) => verify(local, absolute(directoryPath), rows));
}
