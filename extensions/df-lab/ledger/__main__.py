"""Local synthetic fixture only. Imported API is for trusted coordinators."""
import argparse
import json
from pathlib import Path
import tempfile
import unittest

from . import Ledger, pin


def demo():
    header=dict(wall_cap_ms=480000,cpu_cap_ms=960000)
    work=dict(case=pin("toy"),stage="solver",context=pin("toy scope"),mode="sealed",
              request=pin("attempt"),wall_ms=180000,cpu_ms=360000)
    done=dict(status="checked",evidence=pin("synthetic evidence"),result=pin(55),
              controls_passed=True,wall_ms=12,cpu_ms=21)
    with tempfile.TemporaryDirectory() as directory:
        path=Path(directory)/"example.sqlite"
        with Ledger(path,**header) as db:
            claim=db.reserve(**work)
            receipt=db.finish(claim,**done)
        with Ledger(path,**header) as db:
            repeated=db.finish(claim,**done)
            closure=db.close_window()
            db.verify(closure)
            print(json.dumps(dict(synthetic=True,idempotent=repeated==receipt,**db.summary()),sort_keys=True))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("action",choices=("demo","test"))
    if parser.parse_args().action=="test":
        from . import test_store
        unittest.main(module=test_store,argv=["ledger"],verbosity=2)
    else:
        demo()
