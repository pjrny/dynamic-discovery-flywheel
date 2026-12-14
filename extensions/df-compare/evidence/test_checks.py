"""Portable controls. No archived inputs, network, worker or write APIs."""
import sys
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0, str(Path(__file__).resolve().parent))
import checks as c

def exercise():
    counts = {}
    def case(f, want, args, *bad):
        c.require(f(*args) == want, f.__name__+" positive")
        for row in bad:
            try:
                f(*row)
            except ValueError:
                continue
            raise ValueError(f.__name__+" accepted altered input")
        counts[f.__name__] = dict(positive=1, negative=len(bad))
    case(c.endpoint, 2, ([2, 6], 6, True), ([2, 6], 6, False), ([3], 4, True),
         ([2, 2], 5, False), ([2], 4, 1))
    case(c.good_reduction, 11, (11, 2, 2), (5, 2, 2), (9, 1, 0), (3, 1, 1), (False, 1, 1))
    x = {"1":0, "2":2, "3":6}
    case(c.offsets, {2:1, 3:1}, (x,3,6), ({"1":0, "3":6},3,6), (x,3,8),
         ({"1":0,"2":1},2,1), ({"1":0,"2":0},2,0), ({"1":0,"2":2,"3":4},3,4))
    case(c.prefix_error, (F(8,5),5), ([0,1],2,2,2), ([1],2,1,1), ([0,2],2,2,2),
         ([0,0],2,2,2), ([0,True],2,2,2), ([0,1],2,1,1))
    case(c.sign_pair, (4,1,-3), (5,5,3,F(4,5),2), (5,6,3,F(4,5),2),
         (5,5,2,F(7,10),2), (5,5,-3,F(4,5),2), (5,5,7,F(6,5),2), (5,5,3,0.8,2))
    y = {"1":1,"2":3}
    case(c.first_positions, 6, (4,4,y,F(3,2),2),
         *((4,4,{"1":1,"2":n},F(3,2),2) for n in [0,-1,1,5,True]),
         (4,4,{"1":2},F(1),2), (4,4,y,F(2),2), (4,4,y,F(5,4),0), (4,4,y,F(7,5),2))
    case(c.finite_word, 6, ("000000",6), ("0000000",7), ("1010101",7), ("020",3), ("01",1))
    case(c.connected, 4, (4, [[0,1],[1,2],[2,3]]),
         (4, [[0,1],[2,3]]), (3, [[0,2]]), (3, [[0,1],[0,1]]), (2, [[0,2]]))
    case(c.cyclic_maps, 8, (1,[2,4],2), (1,[2,3],2), (2,[1],2), (False,[],2), (1,[],0))
    case(c.equicorrelation, (F(1,2),F(3,2),F(3,4)), (2,F(1,2)),
         (3,F(-2,3)), (3,F(3,2)), (3,0.5), (1,F(0)))
    case(c.axis, 2, ([1,16],[8,8],"growth","growth"), ([1,16],[8,8],"growth","roughness"),
         ([3,3],[8,16],"transient","roughness"), ([3,3],[8,16],"growth","growth"),
         ([3,3],[8,8],"saturated","roughness"), ([3,6],[8,16],"growth","growth"))
    case(c.split, 2, ([[1,2],[3,4]],[5,6],2),
         ([[1,2],[3,4]],[1,6],2), ([[1,2],[3,4]],[3,6],2), ([[1,2]], [5],2),
         ([],[1],1), ([[2]],None,1), ([[1,2]],[3,3],1))
    c.require(c.equicorrelation(3,F(1,2))[0]==F(1,2) and c.equicorrelation(3,F(-1,2))[0]==0, "phase loss")
    c.require(c.axis([5,5],[4,16],"saturated","roughness")==2, "size axis")
    c.require(c.cyclic_maps(1,[],2) != c.cyclic_maps(1,[2],2), "different factors")
    return dict(rules=counts, negative=sum(x['negative'] for x in counts.values()), positive=len(counts), paired_checks=3)

if __name__ == "__main__":
    print(exercise())
