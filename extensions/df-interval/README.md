# Offline interval scheduler

This extension pairs a historical inventory with synthetic tests of scheduler revision 3. It uses the adjacent `df-lab` package at commit `fc18d12d7f2981af8aee13af464065bb820f3dd8`. The scheduler uses generated finite graphs. It has no connection to a provider, a live queue or a publication service.

## Verify a clean copy

Keep both directories under `extensions`. Use Python 3.11 or later with the standard library and SQLite. From the directory containing `extensions`, run

```text
python -I -B extensions/df-lab/verify.py
python -I -B extensions/df-interval/verify.py
```

Check the package and manifest against a trusted source before running code. A bundled manifest checks local consistency. It cannot authenticate its own publisher. Preserve LF line endings and use `-B` to prevent bytecode caches.

The first command runs 121 parent tests. The second checks both inventories, copies the approved files to a temporary directory, compares the [historical report](history/HISTORY.md) with the pinned archive, freezes a synthetic protocol there and runs 25 scheduler tests, 12 forecast tests and 15 historical accounting tests. It replays the generated controls and removes the temporary directory on exit. No generated protocol, SQLite database or result file is required in the package.

## Interpret the checks

- Each of three groups has 16 ordered graph inputs. A sealed schedule uses width two. In the cooperative replay, one checked partial result lets a peer increase width from two to four for one group. The recipient records the dependency. The check compares all 48 outputs with the sealed schedule.
- The recipient makes 20 claims compared with 24 in the sealed run. Its modeled cost moves from 192 to 184 injected milliseconds. Both cooperating peers together use 376. These values describe a synthetic accounting rule. They cannot establish real speed, scientific quality or independent agreement.
- The capacity test reserves work before charging it. At a shared limit it blocks new claims, retains partial coverage, and accounts for two outstanding deliveries after restart. Other groups can still advance. An incomplete interval carries no mathematical conclusion.
- The separate forecast exercise uses scripted predictions. It records exclusions and two losses on confirmation data. No prompt or method changes follow.

## Scope and local state

Only the historical report uses the archived readings for accounting. Original labels and missing fields remain visible. The schedule has no permission to score archive cases. Its checks cover interrupted work, controls, tampering, prior exposure and duplicate delivery on generated fixtures.

For the normal check, run the verifier above. Running `exercise.py freeze` or `exercise.py exercise` directly creates local files beside the source. The verifier excludes the known generated files from its temporary copy. Keep any such files out of redistribution. The local simulation assumes a trusted writer and provides no security boundary for untrusted code.
