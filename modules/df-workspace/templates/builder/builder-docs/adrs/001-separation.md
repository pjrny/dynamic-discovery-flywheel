# Keep preparation separate from blind work

The same native sources serve two purposes. The coordinator needs case descriptions and general policy. Builders also need inspectable failure examples. Raw history belongs in neither workspace.

The builder tree adds generated controls and test code to the runner selection. Its fixtures are simulated, have no benchmark eligibility and cannot become labels. Results from these fixtures test software behavior only. Never infer a scientific grade, a release decision or a comparison win from passing a test.

Run `node --test modules/df-variants/adapters/test-*.mjs tests/replay.test.mjs` from the builder root with Node 24. The offline replay in the examples uses invented IDs and an invented sequence of hits. Keep the original source and the trusted inventory outside this tree.
