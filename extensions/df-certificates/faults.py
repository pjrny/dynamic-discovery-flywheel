"""Deterministic negative controls on copies of supplied development results."""
from copy import deepcopy

from verifier import verify
from graph_check import verify as graph_verify


class _Int(int):
    pass


class _Str(str):
    pass


def _reject(checker, n, value, label):
    try:
        checker(n, value)
    except ValueError:
        return 1
    raise AssertionError(f"accepted mutation at size {n}: {label}")


def _profiles(n, result):
    rows = result["rows"]
    first = rows[0]
    ties = result["maximizers"]
    size = 1 << n
    width = (size + 3) // 4

    def replace_first(**changes):
        return dict(result, rows=[dict(first, **changes), *rows[1:]])

    yield "extra field", dict(result, score=0)
    yield "missing field", {k: v for k, v in result.items() if k != "tail_peak"}
    yield "dimension mismatch", dict(result, dimension=0)
    yield "typed dimension", dict(result, dimension=_Int(n))
    yield "wrong denominator", dict(result, denominator=4 ** n + 1)
    yield "float denominator", dict(result, denominator=float(4 ** n))
    yield "tuple rows", dict(result, rows=tuple(rows))
    yield "row omitted", dict(result, rows=rows[:1] + rows[2:])
    yield "extra duplicate", dict(result, rows=rows + rows[-1:])
    yield "reordered rows", dict(result, rows=[rows[1], rows[0], *rows[2:]])
    yield "replaced row", dict(result, rows=[rows[0], *rows[:1], *rows[2:]])
    yield "extra row key", replace_first(tag="extra")
    yield "padded table", replace_first(table="0" + first["table"])
    yield "subclass table", replace_first(table=_Str(first["table"]))
    # Word 1 marks only the bottom point. The row remains in numeric order.
    bad_word = dict(rows[1], table=format(1, f"0{width}x"))
    yield "nonmonotone table", dict(result, rows=[first, bad_word, *rows[2:]])
    # Retain all labels and exchange the complete spectra of the two constants.
    # Every mass, tie and global normalization remains correct.
    changed = rows.copy()
    changed[0] = dict(first, coefficients=rows[-1]["coefficients"])
    changed[-1] = dict(rows[-1], coefficients=first["coefficients"])
    yield "wrong table binding", dict(result, rows=changed)

    c = first["coefficients"]
    m = first["mass"]
    yield "coefficient sign", replace_first(coefficients=[-c[0], *c[1:]])
    yield "nonzero in zero slot", replace_first(coefficients=[c[0], 1, *c[2:]])
    yield "boolean zero", replace_first(coefficients=[c[0], False, *c[2:]])
    yield "integer subclass", replace_first(coefficients=[_Int(c[0]), *c[1:]])
    yield "missing mask", replace_first(coefficients=c[:-1])
    yield "extra mask", replace_first(coefficients=c + [0])
    yield "missing level", replace_first(mass=m[:-1])
    yield "float mass", replace_first(mass=[float(m[0]), *m[1:]])
    yield "wrong total mass", replace_first(mass=[m[0] + 1, *m[1:]])
    yield "conserved but wrong levels", replace_first(mass=[m[0] - 1, 1, *m[2:]])
    # An index permutation within level one evades mass and Parseval checks.
    if n >= 2:
        for index, row in enumerate(rows):
            vector = row["coefficients"]
            if vector[1] != vector[2]:
                altered = vector.copy()
                altered[1], altered[2] = altered[2], altered[1]
                changed = rows.copy()
                changed[index] = dict(row, coefficients=altered)
                yield "within-level permutation", dict(result, rows=changed)
                break
        else:
            raise AssertionError("missing asymmetric coordinate function")
    yield "wrong peak", dict(result, tail_peak=result["tail_peak"] + 1)
    yield "typed peak", dict(result, tail_peak=float(result["tail_peak"]))
    yield "missing maximizer", dict(result, maximizers=ties[:-1])
    yield "duplicate maximizer", dict(result, maximizers=ties + ties[-1:])
    yield "invalid maximizer", dict(result, maximizers=[bad_word["table"], *ties[1:]])
    yield "tuple maximizers", dict(result, maximizers=tuple(ties))
    if len(ties) > 1:
        yield "tie order", dict(result, maximizers=ties[::-1])


def _graphs(result):
    matching, degree = "matching_le_two", "degree_le_two"
    all_true = "f" * 8192
    yield "extra key", dict(result, admitted=True)
    yield "wrong order", dict(result, vertices=5)
    yield "float order", dict(result, vertices=6.0)
    yield "both predicates always true", dict(result, matching_le_two=all_true,
                                               degree_le_two=all_true)
    yield "swapped predicates", dict(result, matching_le_two=result[degree],
                                     degree_le_two=result[matching])
    for key in (matching, degree):
        word = result[key]
        yield "missing " + key, {k: v for k, v in result.items() if k != key}
        yield "always true " + key, dict(result, **{key: all_true})
        yield "short " + key, dict(result, **{key: word[1:]})
        yield "invalid alphabet " + key, dict(result, **{key: "g" + word[1:]})
        for pos in (0, 4096, 8191):
            digit = format(int(word[pos], 16) ^ 1, "x")
            mutated = word[:pos] + digit + word[pos + 1:]
            yield f"{key} changed at {pos}", dict(result, **{key: mutated})


def check(results):
    """Require valid graph6 and Walsh 1, 2, 3 controls before counting rejections."""
    if type(results) is not list or len(results) != 4:
        raise ValueError("expected four saved development results")
    graph, *profiles = deepcopy(results)
    if graph_verify(6, graph) is not True:
        raise AssertionError("baseline graph control failed")
    for n, profile in enumerate(profiles, 1):
        if verify(n, profile) is not True:
            raise AssertionError("baseline profile control failed")
    profile_rejected = 0
    for n, profile in enumerate(profiles, 1):
        for label, mutant in _profiles(n, profile):
            profile_rejected += _reject(verify, n, mutant, label)
    profile_rejected += _reject(verify, True, profiles[0], "boolean dimension")
    profile_rejected += _reject(verify, 1.0, profiles[0], "float dimension")
    graph_rejected = sum(_reject(graph_verify, 6, mutant, label)
                         for label, mutant in _graphs(graph))
    return {"profile_rejected": profile_rejected, "graph_rejected": graph_rejected}
