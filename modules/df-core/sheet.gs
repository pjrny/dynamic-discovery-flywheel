// Pure V8 custom function. Input is a single JSON string from a trusted local export.
// Returns cells only. No service, trigger, callback or spreadsheet mutation.
function REVIEW_TOTALS(text) {
  if (typeof text!=='string' || text.length>1024) throw Error('input')
  const s=JSON.parse(text)
  const keys=['issue','lease','ack','withdraw','feedback']
  if (Object.keys(s).sort().join(',')!=='admissions,dispatches,events,schema,totals' ||
      s.schema!=='review-counts/1' || s.admissions!==0 || s.dispatches!==0 ||
      Object.keys(s.totals).sort().join(',')!=='ack,feedback,issue,lease,withdraw') throw Error('schema')
  const values=[s.events,...keys.map(k=>s.totals[k])]
  if (values.some(x=>!Number.isSafeInteger(x)||x<0)) throw Error('counts')
  const [n,i,l,a,w,f]=values
  const min=i+2*l+3*a+2*w+f
  if (!Number.isSafeInteger(min+2*w)||n<min||n>min+2*w) throw Error('sum')
  if (JSON.stringify({admissions:0,dispatches:0,events:n,schema:s.schema,
       totals:{ack:a,feedback:f,issue:i,lease:l,withdraw:w}})!==text) throw Error('canonical')
  return [['events',...keys],values]
}
