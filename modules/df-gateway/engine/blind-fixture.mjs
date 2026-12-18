// Deterministic toy graph. These handles and values are only for software checks.
import { sha } from '../../df-session/canonical.mjs';

export function blindFixture() {
  const [source, target, via, control, other] = Array.from({ length: 5 },
    (_, i) => 'OBJ_' + sha(['example', i]).slice(0, 12));
  const map = 'MAP_' + sha(['example', 'forward']).slice(0, 12);
  const defect = 'INV_' + sha(['example', 'gap']).slice(0, 12);
  const nodes = [source, target, via, control, other].map((id, i) => ({
    id, kind: ['method', 'method', 'assumption', 'control', 'control'][i], state: 'tested',
  }));
  const edges = [
    { from: source, to: via, type: 'requires' },
    { from: target, to: via, type: 'requires' },
    { from: control, to: target, type: 'tests' },
    { from: other, to: source, type: 'tests' },
  ];
  const surface = {
    nodes, edges, target,
    parameters: [1, 2].map(i => 'CONST_' + sha(['parameter', i]).slice(0, 12)),
    neighbors: [{ source, map, inverse: null, distance: '2/3' }],
  };

  const status = 'UNTRUSTED_PROPOSAL';
  const auditProposal = { status, target, test: 'survives', disposition: 'pass' };
  const suggestion = {
    source, target, map, state: 1, subtype: 'R3g', inverse: null,
    loss: '1/5', mas: '3/5', commutes: true,
  };
  const bridgeProposal = { status, suggestions: [suggestion] };
  const cProposal = {
    status, trades: [{ source, target, defect, control, depth: 1, swap: [via] }],
  };

  const policy = {
    surfaceHash: sha(surface), source, map, control, defect, independent: true,
    theorem: false, tautologyVeto: false, subtype: 'R3g', mas: '3/5', loss: '1/5',
    diagram: { sourceLeg: [1, 0, 0], targetLeg: [0, 1], forward: [1, 0, 0], backward: null },
    u: ['1/2', '1/3', '1/4', '0/1', '0/1', '0/1'],
    v: ['0/1', '0/1', '0/1', '2/3', '1/2', '1/3'],
    formula: {
      version: 'report-v2',
      matrix: Array.from({ length: 6 }, (_, i) =>
        Array.from({ length: 6 }, (_, j) => j === i + 3 ? '1/1' : '0/1')),
      alpha: '1/1', beta: '2/1', gamma: '3/1', delta: '4/1', provenanceCost: '1/7',
    },
  };
  const context = { surface, policyHash: sha(policy) };
  return { context, policy, auditProposal, bridgeProposal, cProposal };
}
