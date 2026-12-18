import test from 'node:test';
import assert from 'node:assert/strict';
import { parse, canonical, sha } from '../../df-session/canonical.mjs';
import { buildManifest, validateManifest, manifestFixture } from '../engine/manifest.mjs';

// Generated contracts only. No historical observations or actual model identities.
function reviewForTest(input) {
  const { outputs, ...context } = input;
  return { schema: 'ddf-public-review/v1', context_sha256: sha(context),
    outputs: structuredClone(outputs), evidence_class: context.evidence_class, independence: null };
}

const model = value => ({
  checkpoint_sha256: sha(['checkpoint', value]),
  family_sha256: sha(['family', value]),
  provider_sha256: sha(['provider', value]),
});

function archiveShape() {
  const { input } = manifestFixture();
  input.evidence_class = 'archive';
  input.sandbox_mode = 'container-net-off';
  input.cohort = { contract: 'PILOT-100-v1', size: 100, membership_sha256: sha('generated-membership') };
  input.models_by_role.solver = model(1);
  return input;
}

test('canonical document and digest reproduce without mutating trusted pins', () => {
  const { input, trusted, manifest } = manifestFixture();
  const snapshot = structuredClone(trusted);
  assert.equal(manifest.cohort.membership_sha256, sha(['SYN-001']));
  assert.equal(manifest.isolation_tier, 'single-model-stateless');
  assert.deepEqual(validateManifest(parse(canonical(manifest)), trusted),
    { valid: true, manifest_sha256: sha(manifest), activation: false, admission: false });
  assert.deepEqual(buildManifest(input, trusted), manifest);
  assert.deepEqual(snapshot, trusted);
  assert.throws(() => parse('{"schema":"x","schema":"x"}'));
});

test('every top-level coordinate is required and pinned', () => {
  const { manifest, trusted } = manifestFixture();
  for (const k of Object.keys(manifest)) {
    const altered = structuredClone(manifest);
    delete altered[k];
    assert.throws(() => validateManifest(altered, trusted), k);
    altered[k] = sha('unapproved');
    assert.throws(() => validateManifest(altered, trusted), k);
  }
  assert.throws(() => validateManifest(manifest));
  assert.throws(() => validateManifest(manifest, { ...trusted, extra: true }));
  assert.throws(() => validateManifest(manifest, { ...trusted, context_sha256: sha('different') }));
  assert.throws(() => validateManifest({ ...manifest, admission: true }, trusted));
});

test('re-hashing unsupported native authority, roles or sandbox still fails', () => {
  const { input } = manifestFixture();
  for (const key of ['commit_sha', 'framework_version', 'authority_sha256', 'governance_sha256',
    'rubric_sha256', 'pool_sha256', 'clusters_sha256', 'domain_pack_sha256']) {
    const x = { ...input, [key]: sha('different') };
    assert.throws(() => buildManifest(x, reviewForTest(x)), key);
  }
  for (const edit of [
    { variant_id: 'custom-plugin' }, { evidence_class: 'claim' }, { locks_verified: 1 },
    { sandbox_mode: 'degraded' }, { scope_sha256: 'arbitrary text' }, { registry_sha256: '0'.repeat(64) },
    { models_by_role: { ...input.models_by_role, unknown: null } },
    { models_by_role: { ...input.models_by_role, solver: 'free text' } },
    { cohort: { ...input.cohort, size: 2 } }, { cohort: { ...input.cohort, membership_sha256: sha(2) } },
  ]) {
    const x = { ...input, ...edit };
    assert.throws(() => buildManifest(x, reviewForTest(x)));
  }
});

test('artifact digests come from a separate trusted source and only one fixed name is accepted', () => {
  const { input, trusted, manifest } = manifestFixture();
  manifest.outputs['exchange.jsonl'] = sha('unexpected');
  assert.throws(() => validateManifest(manifest, trusted));
  for (const outputs of [{}, { 'unexpected.txt': sha('other') }, { 'exchange.jsonl': 'not a digest' },
    { ...input.outputs, extra: sha('extra') }]) {
    const x = { ...input, outputs };
    assert.throws(() => buildManifest(x, reviewForTest(x)));
  }
});

test('heterogeneity requires distinct model families and providers', () => {
  const x = archiveShape();
  const tier = () => buildManifest(x, reviewForTest(x)).isolation_tier;
  assert.equal(tier(), 'single-model-stateless');
  x.models_by_role.blinder = model(2);
  assert.equal(tier(), 'multi-model-heterogeneous');
  x.models_by_role.blinder.provider_sha256 = model(1).provider_sha256;
  assert.throws(tier);
  x.models_by_role.blinder = { ...model(2), checkpoint_sha256: model(1).checkpoint_sha256 };
  assert.throws(tier);
});

test('external custody must be distinct and bind exactly this context and output', () => {
  const x = archiveShape(), trusted = reviewForTest(x);
  const proof = { hosts: [sha(1), sha(2)], operators: [sha(3), sha(4)], receipt_sha256: sha('receipt'),
    subject_sha256: sha(['ddf-run-manifest/v1', trusted.context_sha256, trusted.outputs]) };
  const checked = { ...trusted, independence: proof };
  const m = buildManifest(x, checked);
  assert.equal(m.isolation_tier, 'multi-instance-independent');
  assert.equal(m.independence_sha256, sha(proof));
  assert.ok(!canonical(m).includes(proof.hosts[0]));
  assert.throws(() => validateManifest(m, trusted));
  for (const change of [{ hosts: [sha(1), sha(1)] }, { operators: proof.hosts },
    { subject_sha256: sha(0) }, { receipt_sha256: null }]) {
    assert.throws(() => buildManifest(x, { ...trusted, independence: { ...proof, ...change } }));
  }
  const stale = structuredClone(x);
  stale.outputs['exchange.jsonl'] = sha('another');
  assert.throws(() => buildManifest(stale, { ...checked, outputs: stale.outputs }));
});
