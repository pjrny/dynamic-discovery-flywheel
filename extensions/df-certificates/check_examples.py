"""Fixed synthetic software controls. No caller-supplied inputs."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fixtures import suite,crosscheck,require
import graph_claim,graph_check,proposer,verifier

def run():
    require(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.dont_write_bytecode)
    examples=suite()
    require(examples==[('graph',{'operation':1,'dimension':6})]+
            [('profile',{'operation':0,'dimension':n}) for n in (1,2,3)])
    results=[]
    for kind,task in examples:
        n=task['dimension']
        require(type(n) is int and n in (1,2,3,6))
        generate,check=(graph_claim.solve,graph_check.verify) if kind=='graph' else (proposer.solve,verifier.verify)
        result=generate(n)
        require(check(n,result) is True)
        results.append(result)
    summary=crosscheck(results)
    return dict(kind='generated',checks=summary,admitted=False,scientific_q=None)

if __name__=='__main__':
    if len(sys.argv)!=1:raise SystemExit(2)
    sys.stdout.buffer.write(json.dumps(run(),sort_keys=True).encode())
