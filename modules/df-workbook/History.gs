/**
 * Family counts from one published historical snapshot. Supply one literal JSON cell.
 * @customfunction
 */
function DDF_HISTORY(text) {
  const fail=()=>{throw Error('DDF_HISTORY_HELD')}
  if (typeof text!=='string' || text.length>4096 || !/^[ -~]+\n?$/.test(text)) fail()
  const body=text.endsWith('\n') ? text.slice(0,-1) : text
  const bytes=Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256,body,Utilities.Charset.UTF_8)
  const hash=bytes.map(b=>(b&255).toString(16).padStart(2,'0')).join('')
  if (hash!=='2b16738eab3671d2ac776c5a525c29e1a788820cb2e39e577e7af21d36f34685') fail()
  const labels=['CONTINUE','PARK','KILL','DESK','PRIOR','INCUMBENT-SKIP','DESK-REASSIGN?']
  const kind=['linked_output','reported_only','unexecuted','scoping','wrong_statement']
  const rows=JSON.parse(body).rows
  return [['family','roster',...labels,...kind.map(x=>'G0_'+x),'G1_linked','no_G0_row'],
    ...rows.map(r=>[r.family,r.roster,...labels.map(k=>r.verdicts[k]),...kind.map(k=>r.G0[k]),
      r.G1_linked,r.roster-kind.reduce((s,k)=>s+r.G0[k],0)])]
}
