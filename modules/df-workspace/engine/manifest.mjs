// Static, offline provenance validation. Trust anchors must arrive out of band.
import { canonical, parse, sha } from '../../df-session/canonical.mjs';

const schema = 'ddf-run-manifest/v1';
const native = Object.freeze({
  commit_sha: 'ea91f118396c79199bc4e954ff6f593dbc3d37f8',
  framework_version: 'fw-2026-12-09-r2',
  authority_sha256: '67a90094a77c03b683c57927536efb4e84c77c0b868985f3e16ee98199150654',
  pool_sha256: '51f51a88a1cd0ee707d80843b4cc8467e28c0c0170aabb24a5b21b93a12debf0',
  clusters_sha256: 'bc3667c6f70e57c1363843f7fa5019c7d2e59e57d573a59996d0447a7d0a0106',
  governance_sha256: '66a9b87e96540764f25c4d5e3bd238c6be50a6431691c7f2604061f40a91f052',
  rubric_sha256: '370a7a9ea19991ae03629ae653ee2ef7bec7fb4cad3335a840c3418ea8061f3d',
  domain_pack_sha256: 'e4b674eb5039c172e7956b70c5a28fb9615113ba51668a10a6b1f5e5e1959c21',
});
const pins = ['registry_sha256', 'taxonomy_sha256', 'assumption_profile_sha256', 'axioms_sha256',
  'stamina_profile', 'implementation_sha256', 'runtime_sha256', 'method_sha256', 'evaluator_sha256',
  'controls_sha256', 'scope_sha256', 'run_sha256'];
const roles = ['blinder', 'solver', 'forensic_auditor', 'blind_matcher', 'paper_forensics', 'analytic_reviewer'];
const fields = [...Object.keys(native), ...pins, 'variant_id', 'models_by_role', 'cohort',
  'sandbox_mode', 'locks_verified', 'evidence_class'];
const contracts = new Map([['PILOT-100-v1', 100], ['H2H-100-128-v1', 128],
  ['DFv1-native-191', 191], ['DFv1-original-600', 600]]);

function need(ok) {
  if (!ok) throw new Error('manifest-held');
}

function exact(value, keys) {
  need(value && Object.getPrototypeOf(value) === Object.prototype &&
    Object.keys(value).length === keys.length && keys.every(k => Object.hasOwn(value, k)));
}

function pin(value) {
  need(typeof value === 'string' && /^[a-f0-9]{64}$/.test(value) && new Set(value).size > 1);
}

function copy(value) {
  try {
    const text = canonical(value);
    need(text.length <= 16384);
    return parse(text);
  } catch {
    throw new Error('manifest-held');
  }
}

function isolation(models, proof, subject) {
  exact(models, roles);
  const used = Object.values(models).filter(v => v !== null);
  const checkpoints = new Map();
  for (const item of used) {
    exact(item, ['checkpoint_sha256', 'family_sha256', 'provider_sha256']);
    Object.values(item).forEach(pin);
    const key = item.checkpoint_sha256;
    need(!checkpoints.has(key) || checkpoints.get(key) === item.family_sha256);
    checkpoints.set(key, item.family_sha256);
  }
  if (proof !== null) {
    exact(proof, ['subject_sha256', 'hosts', 'operators', 'receipt_sha256']);
    need(used.length > 0 && proof.subject_sha256 === subject);
    pin(proof.receipt_sha256);
    for (const pair of [proof.hosts, proof.operators]) {
      need(Array.isArray(pair) && pair.length === 2);
      pair.forEach(pin);
    }
    need(new Set([...proof.hosts, ...proof.operators]).size === 4);
    return 'multi-instance-independent';
  }
  if (new Set(checkpoints.values()).size <= 1) return 'single-model-stateless';
  need(used.some(x => used.some(y => x.family_sha256 !== y.family_sha256 &&
    x.provider_sha256 !== y.provider_sha256 && x.checkpoint_sha256 !== y.checkpoint_sha256)));
  return 'multi-model-heterogeneous';
}

export function buildManifest(input, trusted) {
  const { outputs, ...context } = copy(input);
  const review = copy(trusted);
  exact(context, fields);
  exact(review, ['schema', 'context_sha256', 'outputs', 'evidence_class', 'independence']);
  need(review.schema === 'ddf-public-review/v1' && review.context_sha256 === sha(context));
  need(review.evidence_class === context.evidence_class && context.locks_verified === true);
  for (const [name, value] of Object.entries(native)) need(context[name] === value);
  pins.forEach(k => pin(context[k]));
  need(['dfv1-fixed', 'fdf-adaptive'].includes(context.variant_id));
  exact(outputs, ['exchange.jsonl']);
  pin(outputs['exchange.jsonl']);
  need(canonical(outputs) === canonical(review.outputs));
  const cohort = context.cohort;
  exact(cohort, ['contract', 'size', 'membership_sha256']);
  pin(cohort.membership_sha256);
  if (context.evidence_class === 'control') {
    need(context.sandbox_mode === 'synthetic-offline' && cohort.contract === 'synthetic' &&
      cohort.size === 1 && cohort.membership_sha256 === sha(['SYN-001']) && review.independence === null);
  } else {
    need(context.evidence_class === 'archive' && contracts.has(cohort.contract) &&
      contracts.get(cohort.contract) === cohort.size &&
      ['bwrap-net-off', 'unshare-net-off', 'container-net-off'].includes(context.sandbox_mode));
  }
  const subject = sha([schema, review.context_sha256, outputs]);
  const tier = isolation(context.models_by_role, review.independence, subject);
  return { schema, ...context, outputs, isolation_tier: tier,
    independence_sha256: review.independence === null ? null : sha(review.independence) };
}

export function validateManifest(value, trusted) {
  const record = copy(value);
  exact(record, ['schema', ...fields, 'outputs', 'isolation_tier', 'independence_sha256']);
  const { schema: _, isolation_tier, independence_sha256, ...input } = record;
  const expected = buildManifest(input, trusted);
  need(canonical(record) === canonical(expected));
  return { valid: true, manifest_sha256: sha(record), activation: false, admission: false };
}

// Test factory only. Never take the fixture's output pins from an untrusted submission.
export function manifestFixture(outputs = { 'exchange.jsonl': sha('synthetic-test-only') }) {
  const context = {
    ...native, ...Object.fromEntries(pins.map(k => [k, sha(['synthetic', k])])),
    variant_id: 'dfv1-fixed', evidence_class: 'control', sandbox_mode: 'synthetic-offline',
    locks_verified: true, models_by_role: Object.fromEntries(roles.map(r => [r, null])),
    cohort: { contract: 'synthetic', size: 1, membership_sha256: sha(['SYN-001']) },
  };
  const input = { ...context, outputs: copy(outputs) };
  const trusted = { schema: 'ddf-public-review/v1', context_sha256: sha(context),
    outputs: copy(outputs), evidence_class: 'control', independence: null };
  return { input, trusted, manifest: buildManifest(input, trusted) };
}
