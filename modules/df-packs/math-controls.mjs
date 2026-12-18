// Closed, synthetic known-answer controls. No dispatch, input expansion or solver.
import { isDeepStrictEqual } from 'node:util';

const families = {
  ENUM: 'exact_match', SIEVE: 'exact_match', ALG: 'exact_match', DP: 'exact_match',
  OPT: 'hybrid_bound_exact',
  GRAPHON: 'statistic_bearing', SIM: 'statistic_bearing', SDP: 'statistic_bearing',
  QEC: 'statistic_bearing', TDA: 'statistic_bearing',
  DESK: 'desk_only', OTHER: 'desk_only',
};

const assumptions = {
  schema: 'finite-controls/1', historical: 'unresolved', defaultPremise: null,
  profiles: {
    'finite-v1': { parent: null, requires: ['finite-scope', 'coverage', 'controls'] },
    'sieve-v1': { parent: 'finite-v1', requires: ['exact-exclusion', 'coverage-certificate'] },
    'exact-dual-v1': { parent: 'finite-v1', requires: ['exact-feasibility', 'matching-objectives'] },
  },
  automatic: false,
};

const controls = {
  sieve: {
    positive: { range: [1, 16], primes: [2, 3, 5, 7, 11, 13] },
    negative: { range: [1, 16], primes: [2, 3, 5, 7, 9, 11, 13] },
  },
  enum: {
    positive: { bits: 4, noAdjacentOnes: 8 },
    negative: { bits: 4, noAdjacentOnes: 9 },
  },
  alg: {
    positive: { left: [2, 3], right: [1, 6], total: [5, 6] },
    negative: { left: [2, 3], right: [1, 6], total: [4, 6] },
  },
  graphon: {
    floor: 1.0014,
    positive: { blocksPercent: [[24, 16], [16, 24]] },
    negative: { blocksPercent: [[23, 17], [17, 23]] },
  },
  sdp: {
    positive: { matrix: [[1, 2], [2, 4]] },
    negative: { matrix: [[1, 2], [2, 3]] },
  },
};

const reference = (path, sha256, guard) => ({ path, sha256, guard, executable: false });
const backprop = {
  schema: 'math-references/1', mandatory_holds: ['K3'], automatic: false, updateLedger: false,
  references: {
    K4: reference('artifacts/nb4-k4-dsl-transcription.md',
      '528292a93ca1af0b7ed74198cfaad7f3a92671ac0d795969b1c10927caac9eea', 'typed-transcription-only'),
    K3: reference('artifacts/nb3-witness-first-k3k5.md',
      '9c8db6f878c7c7c96eff37f5ae90da0cf038ca848cd036e17a4fe6405ba4eb71', 'mandatory-fidelity-hold'),
    'RT-2': reference('artifacts/reconstruction-track-design.md',
      'daa0773349c59e4dee837ed823032cdb462b88b7fd657ef1700430ddce810b59', 'calibration-controls-only'),
    M7: reference('methods/M7.md',
      'd54f65885a87b56f301a8c7b013adaf7e40207f6ed2fba11935dd6e2507f4739', 'exact-rational-grammar-only'),
  },
};

export function mathSpec() {
  return structuredClone({ families, assumptions, controls, backprop });
}

// Only called with the module's own bounded constants after full fixture equality.
const check = {
  sieve({ primes }) {
    const expected = [];
    for (let x = 2; x <= 16; x++) {
      if (x === 2 || x === 3 || (x % 2 && x % 3)) expected.push(x);
    }
    return isDeepStrictEqual(primes, expected);
  },
  enum({ noAdjacentOnes }) {
    let valid = 0;
    for (let x = 0; x < 16; x++) if ((x & (x >> 1)) === 0) valid++;
    return valid === noAdjacentOnes;
  },
  alg({ left: [a, b], right: [c, d], total: [e, f] }) {
    return b > 0 && d > 0 && f > 0 && (a * d + b * c) * f === e * b * d;
  },
  graphon({ blocksPercent: w }) {
    // Four independent equal-block vertex choices. Percentage factors cancel.
    let cycleSum = 0;
    for (const i of [0, 1]) for (const j of [0, 1])
      for (const k of [0, 1]) for (const l of [0, 1])
        cycleSum += w[i][j] * w[j][k] * w[k][l] * w[l][i];
    const edgeSum = w[0][0] + w[0][1] + w[1][0] + w[1][1];
    return 16 * cycleSum * 10000 >= 10014 * edgeSum ** 4;
  },
  sdp({ matrix: [[a, b], [c, d]] }) {
    return b === c && a >= 0 && d >= 0 && a * d - b * c >= 0;
  },
};

export function checkMath(name, fixture) {
  const failed = { positive: false, negative: false, status: 'CONTROL_FAIL' };
  try {
    if (typeof name !== 'string' || !Object.hasOwn(controls, name)) return failed;
    const spec = controls[name];
    if (!isDeepStrictEqual(fixture, spec)) return failed;
    const positive = check[name](spec.positive) === true;
    const negative = check[name](spec.negative) === false;
    return { positive, negative, status: positive && negative ? 'PASS' : 'CONTROL_FAIL' };
  } catch {
    return failed;
  }
}
