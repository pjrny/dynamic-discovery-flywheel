# Exact Walsh profiles for monotone Boolean functions

This extension computes the squared Walsh coefficients of a Boolean function, grouped by level. It gives an exact answer for a bounded family or a supplied set of tables. All calculations use integers. The extension works offline with the Python 3.12 standard library.

## Run the software checks

From `extensions/df-profiles`, run

```sh
python -I -B test_profiles.py
```

The command prints a JSON summary. The generated examples exercise dimensions 1, 2, 3, 5 and 6. The suite covers 29 rows from complete families, nine hand-computed profiles and 53 paired tables across 14 batches. It checks transformations, truncated tails, malformed inputs and altered results. These counts overlap. They describe software tests and do not measure learning performance.

## Try a small example

Run this Python snippet from the same folder. AND and OR on two inputs give different tables with the same profile.

```python
from runpy import run_path

task = {"dimension": 2, "mode": "specified", "tables": ["e", "8"]}
result = run_path("solver.py")["solve"](task)
assert run_path("oracle.py")["verify"](task, result) is True
assert result["denominator"] == 16
assert result["rows"][0] == {"table": "8", "mass": [4, 8, 4]}
assert result["tail_peak"] == 4
assert result["maximizers"] == ["8", "e"]

block = {"blocks": [2], "tables": ["001", "011"]}
compressed = run_path("block_solve.py")["solve"](block)
assert run_path("block_check.py")["verify"](block, compressed) is True
assert compressed["tail_peak"] == result["tail_peak"]
```

Each solver accepts exactly the declared task fields. Each verifier takes the original task and the complete result, returns `True` on success and raises `ValueError` on mismatch. Preserve the task separately from the proposed answer. The programs assume trusted local source files.

## Choose the representation

| Input | Domain | Computation |
|---|---|---|
| `{"dimension": 3, "mode": "all"}` | All monotone functions on 1–4 variables, including constants | Recursive ordered halves, checked by filtering every possible table |
| `{"dimension": 2, "mode": "specified", "tables": ["8"]}` | 1–16 distinct tables on 1–9 variables | Fast Walsh transform, checked by direct signed sums |
| `{"blocks": [2, 1], "tables": ["000001"]}` | 1–4 distinct count tables, 1–3 positive block sizes totaling at most 20 variables | Integer coefficient transforms along each axis, checked by adjacent sums and differences |

In the first two modes, bit x of the integer truth table gives f(x) for x from 0 through 2ⁿ−1. Encode the integer in lowercase hexadecimal with exactly ceil(2ⁿ/4) digits and zero padding. A monotone function never changes from one to zero when an input bit changes from zero to one. Result rows and all ties use increasing integer order.

A block table represents a function invariant under permutations within each block. Use one binary digit for every tuple of block counts from zero through the corresponding block size. The last count varies fastest. For blocks [2, 1] the six positions are (0,0), (0,1), (1,0), (1,1), (2,0), (2,1). Rows and ties use lexicographic order of the binary strings. Pin the bit-to-block assignment before comparing individual tables. The optional fixture expander places the first block in the low bits, while the test expander places the last block there. A coordinate permutation preserves level masses but can change an explicit table's identity.

## Interpret the result

For each subset S of coordinates, sum (−1) raised to f(x) plus the number of set bits of x in S over all x. Square that integer coefficient and add it into `mass[len(S)]`. There are n+1 levels, including the constant level. The masses sum to the common `denominator` of 4ⁿ.

The sum of levels 2 through n divided by 4ⁿ equals the uniform mean squared error of the best affine approximation to the sign function. The Walsh characters at levels zero and one span all affine functions, so orthogonal projection leaves exactly the higher levels. The raw `tail_peak` is the largest such numerator over the requested set. The `maximizers` list includes every tie. For supplied tables the maximum only applies to those inputs. Explicit truth tables can grow exponentially. These calculations establish no general learning algorithm, sample bound or asymptotic guarantee.

[Edge checks](edges.py) provide additional identities for an already validated table. [Generated controls](fixtures.py) are restricted to their own suite. They are optional and separate from the command above. The [manifest](MANIFEST.json) lists the extension's other files and their SHA-256 digests. Check it against an independently trusted copy before use.
