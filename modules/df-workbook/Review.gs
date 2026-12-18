/**
 * Recheck one complete df.counters/1 report. No persistent state or data writes.
 * @param {string[][]} range Two columns of literal text, idempotency key then body.
 * @param {string} expectedReport Report digest retained by the trusted coordinator.
 * @return {Array<Array<*>>} Operational counts with native exchange and admission closed.
 * @customfunction
 */
function DDF_REVIEW_PAGES(range, expectedReport) {
  const schema = 'df.counters/1'
  const families = ['ALG','DESK','DP','ENUM','GRAPHON','OPT','OTHER','QEC','SDP','SIEVE','SIM','TDA']
  const fields = ['checked','held','deferred','withdrawn','controlsFailed','total']
  const need = ok => { if (!ok) throw Error('held') }
  const pin = x => typeof x === 'string' && x.length === 64 && /^[0-9a-f]+$/.test(x)
  function sha256(text) {
    const bytes = Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, text, Utilities.Charset.UTF_8)
    need(bytes.length === 32)
    let hex = ''
    for (let i = 0; i < 32; i++) {
      const b = bytes[i]
      need(Number.isInteger(b) && b >= -128 && b <= 255)
      hex += (b & 255).toString(16).padStart(2,'0')
    }
    return hex
  }

  // Read cell values only. Refuse sparse or accessor-backed ranges.
  function cell(a, i) {
    const field = Object.getOwnPropertyDescriptor(a,String(i))
    need(field && field.enumerable && Object.prototype.hasOwnProperty.call(field,'value'))
    return field.value
  }
  function checkRow(row) {
    const {batch, family, checked, held, deferred, withdrawn, controlsFailed, total} = row
    need(families.includes(family) && Number.isSafeInteger(batch) && batch > 0 && batch <= 1000000)
    need(fields.every(k => Number.isSafeInteger(row[k]) && row[k] >= 0 && row[k] <= 1000000))
    need(total > 0 && checked + held + deferred + withdrawn + controlsFailed === total)
    // Fixed lexical key order for the public writer's closed, ASCII-only vocabulary.
    return {batch,checked,controlsFailed,deferred,family,held,total,withdrawn}
  }
  try {
    need(arguments.length === 2 && pin(expectedReport))
    need(Array.isArray(range) && range.length > 0 && range.length <= 4096 &&
      Reflect.ownKeys(range).length === range.length + 1)
    const unique = new Map()
    let runId, count = 0
    for (let i = 0; i < range.length; i++) {
      const pair = cell(range,i)
      need(Array.isArray(pair) && pair.length === 2 && Reflect.ownKeys(pair).length === 3)
      const key = cell(pair,0), body = cell(pair,1)
      need(pin(key) && typeof body === 'string' && body.length <= 4096 && body.startsWith('{') &&
        body.endsWith('}') && !/[^\x20-\x7e]/.test(body))
      const pageData = JSON.parse(body)
      const {page,report,rows} = pageData
      need(pageData.schema === schema && report === expectedReport && pin(pageData.runId))
      if (i === 0) runId = pageData.runId
      need(runId === pageData.runId && Number.isSafeInteger(page) && page >= 0 && page < 2048)
      const prior = unique.get(page)
      if (prior) {
        need(prior.key === key && prior.body === body)
        continue
      }
      need(Array.isArray(rows) && rows.length > 0 && rows.length <= 32)
      count += rows.length
      need(count <= 2048)
      const typed = rows.map(checkRow)
      // Re-encoding also rejects extra keys, repeated JSON members and rounded literals.
      need(body === JSON.stringify({page,report,rows:typed,runId,schema}))
      unique.set(page,{key,body,rows:typed})
    }

    const all = []
    let previous
    for (let i = 0; i < unique.size; i++) {
      const current = unique.get(i)
      need(current)
      // The native writer starts a page only when another row no longer fits.
      if (previous && previous.rows.length < 32)
        need(previous.body.length + 1 + JSON.stringify(current.rows[0]).length > 4096)
      for (const row of current.rows) {
        const last = all[all.length-1]
        need(!last || row.batch > last.batch || (row.batch === last.batch && row.family > last.family))
        all.push(row)
      }
      previous = current
    }
    need(sha256(JSON.stringify([schema,runId,all])) === expectedReport)
    for (const entry of unique.values()) need(sha256(entry.body) === entry.key)

    const empty = () => Array(fields.length).fill(0)
    const totals = empty(), groups = new Map()
    for (const row of all) {
      if (!groups.has(row.family)) groups.set(row.family,{batches:0,values:empty()})
      const group = groups.get(row.family)
      group.batches++
      fields.forEach((k,i) => { totals[i] += row[k]; group.values[i] += row[k] })
    }
    const output = [
      ['scope','family','batches',...fields,'pages','retries','nativeExchangeOpen','admission'],
      ['OPERATIONAL_ONLY','ALL',all.length,...totals,unique.size,range.length-unique.size,false,false]
    ]
    for (const family of [...groups.keys()].sort()) {
      const group = groups.get(family)
      output.push(['OPERATIONAL_ONLY',family,group.batches,...group.values,'','',false,false])
    }
    return output
  } catch (_) {
    throw Error('DDF_REVIEW_HELD')
  }
}
