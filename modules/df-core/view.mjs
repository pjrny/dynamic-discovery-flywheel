// Fixed synthetic example. No private input or external resources.
import {originalHash,pin,minimize} from './core.mjs'
import {routeView} from './ports.mjs'
const packet=minimize({lane:'3A',control:'pass',revoked:false,relation:'requires',intent:'check',
  evidence:pin('illustrative only'),policy:originalHash,history:0,state:'open',deadline:30})
const graph=JSON.parse(routeView(packet))
console.log(`<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Blind handoff · Discovery Flywheel</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f6f5ee;color:#152b32;font:17px/1.6 system-ui,sans-serif}
main{margin:auto;padding:clamp(24px,6vw,80px) 24px;max-width:850px}
header,footer{display:flex;flex-wrap:wrap;gap:12px;justify-content:space-between;border-top:1px solid #bac2b9;padding-top:12px;font:600 .78rem/1.7 monospace;letter-spacing:.08em;text-transform:uppercase}
header span{color:#076950}h1{font:normal clamp(2.3rem,7vw,4.5rem)/1.06 Georgia,serif;letter-spacing:-.045em;margin:.8em 0 .35em}
p{max-width:60ch;margin-top:0}figure{margin:34px 0;border-radius:14px;background:#102e36;color:#faf9ed;padding:clamp(16px,4vw,40px)}
.flow{display:grid;grid-template-columns:auto 1fr auto;align-items:center;gap:12px;padding:30px 0 44px}
b{display:grid;place-items:center;border:2px solid #a3e6bc;border-radius:50%;aspect-ratio:1;width:clamp(56px,12vw,110px);font:500 clamp(1.3rem,5vw,2.3rem) monospace}
em{text-align:center;border-bottom:2px solid #a3e6bc;font:normal 15px/2 monospace;padding-bottom:5px;position:relative}
em:after{content:'';position:absolute;right:0;bottom:-6px;width:8px;height:8px;border-top:2px solid #a3e6bc;border-right:2px solid #a3e6bc;transform:rotate(45deg)}
figcaption{border-top:1px solid #477077;padding-top:14px;font-size:.94rem}h2{margin-bottom:6px;font-size:1.15rem}footer{margin-top:36px}
</style></head><body><main>
<header>Discovery Flywheel <span>Offline example / 01</span></header>
<h1>What reaches the broker?</h1>
<p>The matching step requests a dependency check. The broker sees two temporary nodes and the relationship between them.</p>
<figure><div class="flow" role="img" aria-label="Node 0 requires node 1"><b>00</b><em>`+graph.edges[0][2]+`</em><b>01</b></div>
<figcaption>Requested action · `+graph.intent+` &nbsp; / &nbsp; No prior conversation</figcaption></figure>
<h2>What stays with the coordinator</h2>
<p>Source material, identities, evidence references and scores stay out of this view. The boundary check rejects unexpected fields.</p>
<footer><span>Synthetic fixture</span><span>0 jobs &nbsp; · &nbsp; 0 admissions</span></footer></main></body></html>`)
