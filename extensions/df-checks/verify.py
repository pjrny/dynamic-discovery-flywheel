"""Read-only portable regression checks. No network or data files required."""
import sys,subprocess,json
from pathlib import Path
from copy import deepcopy
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from measure import inventory,require,encode,pin,read,sha,create,check,KINDS
def main():
    require(sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize)
    m=inventory()
    for kind in KINDS:
        cmd=[sys.executable,'-I','-B',str(D/'tests'/('test_'+kind+'.py'))]
        p=subprocess.run(cmd,stdin=subprocess.DEVNULL,capture_output=True,cwd=D,timeout=30)
        require(p.returncode==0)
    from fixtures import suite
    from oracle import reference
    tests=0;rejected=0;seen=set()
    for kind,args in suite():
        expected=reference(kind,args)
        digest=pin([kind,args])
        require(digest not in seen);seen.add(digest)
        r=create(kind,args,m); require(encode(r['result'])==encode(expected))
        require(check(kind,args,r,m)['receipt']==r['receipt'])
        tests+=1
        # Rehashing a wrong output or a wrong scope must never make it valid.
        for fault in ['measurement','governance','admission']:
            bad=deepcopy(r)
            if fault=='measurement': bad['result']={};bad['result_id']=pin({})
            if fault=='governance': bad['context']['governance']='a'*64;bad['context_id']=pin(bad['context'])
            if fault=='admission':bad['admitted']=True
            bad['receipt']=pin({k:v for k,v in bad.items() if k!='receipt'})
            try:check(kind,args,bad,m)
            except ValueError:rejected+=1
            else:raise ValueError('unsafe receipt')
    cmd=[sys.executable,'-I','-B',str(D/'measure.py')]
    sample=dict(kind='rectangle',args=dict(a=7,b=11,k=8))
    p=subprocess.run(cmd+['propose'],input=encode(sample),capture_output=True,cwd=D,timeout=10)
    require(p.returncode==0)
    obj=dict(sample,receipt=read(p.stdout))
    v=subprocess.run(cmd+['verify'],input=encode(obj),capture_output=True,cwd=D,timeout=10)
    require(v.returncode==0 and read(v.stdout)['status']=='verified_development_receipt')
    for raw in [b'{"kind":"orders","kind":"censor","args":{}}',b'{"kind":"other","args":{}}',
                encode(dict(sample,score=0)),b'NaN',b'{"kind":"greedy","args":{"cap":-1}}']:
        p=subprocess.run(cmd+['propose'],input=raw,capture_output=True,cwd=D,timeout=10)
        require(p.returncode==2 and read(p.stdout)=={'status':'held'})
    require(tests==100 and rejected==300 and inventory()==m)
    print(json.dumps(dict(manifest=sha((D/'MANIFEST.json').read_bytes()),exact=tests,mutations=rejected,
                          tests_by_component=4,cli_successes=2,cli_rejections=5)))
if __name__=='__main__':main()
