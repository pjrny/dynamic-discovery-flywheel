"""Check an intact, trusted release. Run tests on public and synthetic fixtures only."""
from hashlib import sha256
from pathlib import Path
import json, sys, unittest
from io import StringIO

ROOT=Path(__file__).resolve().parent
MODULES=['test_kit','agents.test_engine','ledger.test_store','models.test_team',
         'methods.test_methods','redesign.test_redesign','controls.test_controls']

def verify():
    data=json.loads((ROOT/'MANIFEST.json').read_bytes())
    content={}
    for file in ROOT.rglob('*'):
        if file.is_symlink():
            raise SystemExit('Symlinks are outside the release scope')
        if file.is_file() and file!=ROOT/'MANIFEST.json' and '__pycache__' not in file.parts:
            content[file.relative_to(ROOT).as_posix()]=sha256(file.read_bytes()).hexdigest()
    if content!=data['files'] or data['scope']!='public baseline and synthetic checks':
        raise SystemExit('Package differs from the reviewed manifest')
    return sha256((ROOT/'MANIFEST.json').read_bytes()).hexdigest()

if __name__=='__main__':
    digest=verify()
    sys.path.insert(0,str(ROOT))
    result={}
    for name in MODULES:
        out=StringIO()
        v=unittest.TextTestRunner(stream=out,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName(name))
        ok=v.wasSuccessful() and not v.skipped and v.testsRun>0
        if not ok:
            print(out.getvalue(),file=sys.stderr)
        result[name]=dict(tests=v.testsRun,passed=ok)
    if verify()!=digest:
        raise SystemExit('Manifest changed during tests')
    print(json.dumps(dict(manifest=digest,suites=result,total=sum(x['tests'] for x in result.values())),indent=2))
    sys.exit(0 if all(x['passed'] for x in result.values()) else 1)
