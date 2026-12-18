# Check the exact witnesses

Run `python -I -B -S extensions/flywheel.py witnesses` in the unpacked kit with CPython 3.12. The launcher verifies the whole toolkit, then passes only this module to a fresh process. To try the module by itself, keep its files together and run `python -I -B -S test_vectors.py` in this directory. The standalone test assumes a trusted copy.

For a four-element palette with colours 1, 0, 1 and 1, ask for same-colour triples satisfying x + y = z². The correct triple is (2,2,2). Looking up the colour of the sum instead of the colour of z gives (1,3,2). Counting hits gives one either way. Compare the witnesses themselves.

| Profile | Required witnesses |
|---|---|
| mono.all.v1 | All triples with x ≤ y, x + y = z² and the same colour at x, y and z |
| mono.except_diagonal.v1 | Same relation with the all-equal triple removed |
| mono.distinct.v1 | Same relation with every repeated index excluded |
| grid.corner.v1 | Occupied anchor, one point to its right and one below, both the same positive distance away |
| grid.square.v1 | The same three points plus the opposite vertex |

Vectors hold 1 through 16 integer bits with one-based indices. An index must fit the vector even when its square exceeds the vector length. Square grids hold 1 through 6 rows of bits. A grid witness gives zero-based row, column and step. All outputs list witnesses once in lexical order.

The checks use 35 generated examples plus colour inversion or grid transposition. Exact duplicates collapse to 58 inputs. The fast procedure and direct reference must reproduce each expected list. Malformed values are rejected. The controls accept fixed assignments only. They do not select a research profile, solve an optimization problem, send data or assign grades.
