import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { sha, parse } from '../modules/df-session/canonical.mjs';
import { replay } from '../modules/df-variants/engine/replay.mjs';

const fixture = parse(readFileSync(new URL('../benchmarks/simulated/replay.json',import.meta.url),'utf8').trimEnd());
const packet = fixture.packet;
test('generated sequence verifies both policies without authorizing anything',()=>{
  assert.equal(fixture.evidence,'simulated');
  const output = replay(packet,fixture.anchor);
  assert.equal(output.match,true);
  assert.equal(output.dispatch || output.admit || output.independent,false);
  assert.equal(output.q,null);
});
test('holes, wrong order, bad controls, altered output and stale pins fail',()=>{
  for (const edit of [
    run=>run.segments.pop(), run=>run.segments.reverse(),
    run=>run.segments[1].lo--, run=>run.segments[0].health.controls=false,
    run=>run.segments[1].hits=[]
  ]) {
    const x=structuredClone(packet);
    edit(x.fixed[0]);
    assert.throws(()=>replay(x,sha(x)));
  }
  assert.throws(()=>replay(packet,sha('stale')));
});
