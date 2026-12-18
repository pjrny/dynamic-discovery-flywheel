// Generated software fixture, in memory. No case selection.
import {original,originalHash,canonical,pin,plan,split,delta,preflight} from './core.mjs'
import {Journal} from './journal.mjs'
import {routeView} from './ports.mjs'
import {closure} from './review.mjs'

const baseline=original()
const j=new Journal(':memory:')
try {
  const profile={variant:'fdf-adaptive',placement:'local',transport:'portable',cadence:'manual'}
  const context=pin('demonstration only')
  const targets=split(0,16,2).map(({start,end})=>({start,end,context,depth:0,method:'M1',family:'ENUM',width:4}))
  const [left,right]=targets.map(x=>plan(profile,x))
  const req={lane:'3A',history:0,control:'pass',state:'open',intent:'review',relation:'tests',
    evidence:pin('artificial example'),policy:originalHash,revoked:false,deadline:50}
  const {address}=j.issue(req,1)
  const {packet,lease}=j.lease(address,req,2,10)
  const projection=JSON.parse(routeView(packet))
  j.ack(address,lease,req,3)
  const hint={source:left.id,target:right.id,witness:pin('fixture control'),width:2,sequence:1,
    status:'checked',lane:'cooperative'}
  const out=j.adjust(left,right,hint,4)
  const branch=delta({method:pin('method'),depth:0,authority:'fixed',scope:pin('scope'),axiom:pin('a')},
    {field:'axiom',from:pin('a'),to:pin('b')})
  const readiness=closure({context,authority:pin('custodian'),contract:pin('example'),
    arms:[pin('one'),pin('two')]},[])
  const stop=preflight({provider:'none',cost:0,model:null,controls:'pass',scope:'cleared',funds:0,
    frozen:false,fidelity:'pass',remaining:0,flatCycles:0})
  console.log(canonical({baseline,projection,cooperation:{before:right.target.width,after:out.next.target.width,
    independent:out.independent},branch:branch.study,readiness,stop,summary:j.summary(),synthetic:true}))
} finally { j.close() }
