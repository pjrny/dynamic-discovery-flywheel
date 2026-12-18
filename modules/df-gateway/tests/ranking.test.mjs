import assert from 'node:assert/strict'
import { test } from 'node:test'
import { sha } from '../../df-session/canonical.mjs'
import { blindFixture } from '../engine/blind-fixture.mjs'
import { rankBridges,scoreBridge,scoreReceipt } from '../engine/blind.mjs'

function pair(cost,vector='2/3',weight='1/1') {
  const f=blindFixture(),s=f.context.surface
  const source='OBJ_'+sha('other-source').slice(0,12), map='MAP_'+sha('other-map').slice(0,12)
  s.nodes.push({...s.nodes[0],id:source})
  s.edges.push({...s.edges[0],from:source},{...s.edges[3],to:source})
  s.neighbors.push({source,map,inverse:null,distance:s.neighbors[0].distance})
  f.policy.surfaceHash=sha(s)
  const issue=()=>{
    f.context.policyHash=sha(f.policy)
    return scoreBridge(f.context,f.auditProposal,f.bridgeProposal,f.policy)
  }
  const first=issue()
  Object.assign(f.bridgeProposal.suggestions[0],{source,map})
  Object.assign(f.policy,{source,map})
  f.policy.formula.provenanceCost=cost
  f.policy.formula.alpha=weight
  f.policy.v[3]=vector
  return [first,issue()]
}
test('same-demand directional scores order exactly and preserve ties',()=>{
  for (const [cost,v] of [['1/8','1/8'],['1/7','3/4']]) {
    const [a,b]=pair(cost,v)
    assert.equal(rankBridges([a,b])[0][0],b)
    assert.equal(rankBridges([b,a])[1][0],a)
  }
  const [a,b]=pair('1/7')
  assert.equal(rankBridges([a,b])[0].length,2)
})
test('substituted calibration, duplicate pair and reconstructed receipts cannot be ranked',()=>{
  const [a,b]=pair('1/7','2/3','2/1')
  for (const input of [[a,b],[a,a],[a,scoreReceipt(a)],[],[null],[a,...Array(20).fill(b)]])
    assert.throws(()=>rankBridges(input))
})
