// Keep permissive input framing separate from the strict controller wire contract.
import { binary64 } from '../../df-session/canonical.mjs'
export const { canonical, sha, parse:parseCanonical } = binary64

export function parse(text) {
  if (typeof text !== 'string' || Buffer.byteLength(text) > 1048576) throw new SyntaxError('invalid-json')
  let decoded
  try { decoded = JSON.parse(text) } catch { throw new SyntaxError('invalid-json') }
  // JSON.parse validates delimiters and escapes but merges duplicate object keys.
  // Rescan the original tokens at each depth before exposing the decoded value.
  const stack = []
  for (let i = 0; i < text.length; i++) {
    const c = text[i]
    if (c === '{' || c === '[') {
      if (stack.length >= 128) throw new SyntaxError('json-depth')
      stack.push(c === '{' ? new Set() : null)
    } else if (c === '}' || c === ']') stack.pop()
    else if (c === '"') {
      const start = i++
      while (text[i] !== '"') i += text[i] === '\\' ? 2 : 1
      let end = i+1
      while (end < text.length && /\s/.test(text[end])) end++
      if (text[end] === ':') {
        const key = JSON.parse(text.slice(start,i+1)), keys = stack.at(-1)
        if (keys.has(key)) throw new SyntaxError('duplicate-key')
        keys.add(key)
      }
    }
  }
  canonical(decoded)
  return decoded
}

export function canonicalFile(bytes) {
  if (!(bytes instanceof Uint8Array) || bytes.length > 1048576) throw new SyntaxError('invalid-file')
  const text = new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(bytes)
  return Buffer.from(canonical(parse(text))+'\n')
}
