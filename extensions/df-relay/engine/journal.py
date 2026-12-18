"""Recoverable interval coordinator for finite controls. All authority stays with the local writer."""
from .contract import *
from contextlib import contextmanager
from copy import deepcopy
import sqlite3, time

def now():
    return time.time_ns()//1_000_000

def allowed_ids(mode):
    need(mode in ('cooperative','sealed'),'profile')
    return ['first','second'] if mode=='cooperative' else ['solo']

def budget_settings(p,resource):
    b=p['limits']
    # The stress fixture models three funded claims, including two outstanding ones.
    need(resource in ('standard','cap'),'resource policy')
    cap=resource=='cap'
    return record._settings(b['window_wall'],b['window_cpu'],b['max_attempts'],b['cooldown_ms'],
                            (p['stress_limits'] if cap else b)['problem_wall'],(p['stress_limits'] if cap else b)['problem_cpu'])

class State:
    def __init__(self,plan,mode,resource):
        self.plan=plan
        self.mode=mode
        self.resource=resource
        self.book=record._Index(budget_settings(plan,resource))
        self.seq=0
        self.head=record.ZERO
        self.domain=corpus()
        self.runs={}
        self.last=0
        self.queues={(i,j):dict(cursor=0,values=[],width=2,source=None,active=None,stopped=None,replies=[],
                       intervals=[],attempts={},cooldown=0,fence=0,recovery=False)
                     for i in range(len(self.domain)) for j in allowed_ids(mode)}
        self.claims={}
        self.dispatched={}
        self.settled={}
        self.cleared={}
        self.conflicts={}
        self.history=[]
        self.frozen=False
        self.closed=None
        self.stops={}

    def work(self,i):
        return pin(['effective-context/2',self.plan['classes'][i][self.mode],self.book.settings])

    def stop(self,i):
        return 'capacity' if i in self.stops or 'window' in self.stops else None

    def pressure(self,i):
        # A persistent stop only follows an unfundable next reservation.
        key=self.plan['classes'][i]['case']
        b=self.book
        for entity,prefix in [(None,''),(key,'case_')]:
            for axis in ('wall','cpu'):
                charged=b.costs[entity,'charged',axis]
                reserved=b.costs[entity,'reserved',axis]
                ask=self.plan['limits']['lease_'+axis]
                cap=b.settings[prefix+axis+'_cap_ms']
                if charged+reserved+ask>cap:
                    return dict(i=i,scope='window' if entity is None else i,axis=axis,charged=charged,
                        reserved=reserved,limit=cap,ask=ask,context=self.work(i),
                        in_flight=sum((entity is None or b.claims[t]['case']==entity) and
                           b.claims[t]['request'] in self.dispatched for t in b.live))
        return None

    def original(self,g):
        need(valid(g) and g in self.claims,'unissued')
        c=self.claims[g]
        body=card_body(self.domain[c['i']],*c['bounds'])
        need(c['input_pin']==pin(body),'input drift')
        return dict(grant=g,**body)


    def lane(self,i,role):
        need(type(i) is int and type(role) is str and (i,role) in self.queues,'unknown lane')
        return self.queues[i,role]

    def charge(self,kind,body,at):
        b=self.book
        digest=pin([record.VERSION,b.seq+1,b.head,kind,at,body])
        b.apply(b.seq+1,b.head,kind,at,body,digest)
        return digest

    def apply(self,kind,x,at,seq,head):
        need(not self.closed and self.seq+1==seq and type(at) is int and at>=self.last,'closure, order or clock')
        need(pin([seq,self.head,kind,x,at])==head,'broken journal')
        if seq==1:
            need(kind=='open' and x['mode']==self.mode and x['plan']==pin(self.plan) and x['resource']==self.resource,'configuration')
            need(set(x['runs'])==set(allowed_ids(self.mode)) and all(valid(r) for r in x['runs'].values())
                 and len(x['runs'])==len(set(x['runs'].values())),'arm identities')
            self.runs=x['runs']
            self.charge('open',dict(window=x['window'],settings=self.book.settings),at)
        elif kind=='capacity':
            i=x['i']
            need(type(i) is int and 0<=i<len(self.domain) and not self.stop(i) and not self.frozen
                and pin(x)==pin(self.pressure(i)),'invalid capacity stop')
            self.stops[x['scope']]=dict(x,receipt=head)
        elif kind=='reserve':self.start(x,at,seq)
        elif kind=='dispatch':
            g=x['grant']
            need(not self.frozen and set(x)=={'grant','card_pin'} and valid(g) and g not in self.dispatched,'dispatch denied')
            need(pin(self.original(g))==x['card_pin'],'changed card')
            c=self.claims[g]
            q=self.lane(c['i'],c['role'])
            need(q['active']==g and not q['stopped'] and not self.stop(c['i']),'not executable')
            self.dispatched[g]=head
        elif kind=='return':self.finish(x,at,head)
        elif kind=='hint':self.change(x)
        elif kind=='conflict':
            g=x.get('grant')
            need(set(x)=={'grant','original','alternate'} and valid(g) and g in self.settled
                 and g not in self.conflicts and valid(x['alternate']),'unknown conflict')
            prior=self.settled[g]
            need(prior['delivery'] and prior['receipt']==x['original'] and prior['delivery']!=x['alternate'],'invalid conflict')
            self.conflicts[g]=dict(x,receipt=head)
            c=self.claims[g]
            q=self.lane(c['i'],c['role'])
            if q['active']:self.cancel(q,'interrupted',at,head)
            q['stopped']=q['stopped'] or 'conflicting_delivery'
            self.stop_links(q,'conflict',at,head)
        elif kind=='withdraw':
            q=self.lane(x['i'],x['role'])
            need(not q['stopped'] and q['cursor']<16,'inactive')
            q['stopped']='withdrawn'
            if q['active']:self.cancel(q,'withdrawn',at,head)
            self.stop_links(q,'withdrawn',at,head)
        elif kind=='unknown':
            q=self.lane(x['i'],x['role'])
            need(q['active']==x['grant'] and valid(x['grant']) and type(x['fence']) is int
                 and x['fence']==q['fence'] and self.head==x['expected_head'] and x['worker_terminal'] is True,'fence')
            self.cancel(q,'interrupted',at,head)
            q['stopped']='unknown_delivery'
            self.stop_links(q,'unknown_delivery',at,head)
        elif kind=='close':
            need(not self.book.live and x=={},'unsettled')
            self.charge('close',{},at)
            self.closed=head
        else:raise Hold('unknown event')
        self.seq,self.head,self.last=seq,head,at
        self.history.append((kind,head))

    def start(self,x,at,seq):
        i,role=x['i'],x['role']
        q=self.lane(i,role);pins=self.plan['classes'][i]
        need(not self.stop(i) and not self.frozen and not q['active'] and not q['stopped'] and q['cursor']<16,'inactive or duplicate')
        need(at>=q['cooldown'] and x['fence']==q['fence']+1 and x['sequence']==seq,'cooldown or fence')
        lo=q['cursor'];hi=min(16,lo+q['width'])
        need([lo,hi]==x['bounds'] and x['context']==self.work(i) and pin(card_body(self.domain[i],lo,hi))==x['input_pin'] and x['run']==self.runs[role],'stale work')
        need(valid(x['nonce']) and valid(x['grant']) and x['grant']==pin({k:v for k,v in x.items() if k!='grant'})
             and x['grant'] not in self.claims,'grant')
        b=self.plan['limits']
        claim=record._request(pins['case'],'block_'+str(lo),x['context'],self.mode,x['grant'],
            b['lease_wall'],b['lease_cpu'],self.runs[role],
            self.cleared[q['source']]['budget'] if q['source'] and lo==0 else None,0)
        # Parent lineage is scoped to the recipient lane. The ledger accounts each interval separately.
        need(x['dependency']==q['source'],'dependency')
        credit=self.charge('reserve',claim,at)
        q['fence']=x['fence'];q['active']=x['grant']
        q['attempts'][lo]=q['attempts'].get(lo,0)+1
        self.claims[x['grant']]=dict(**x,credit=credit,started=at)

    def cancel(self,q,status,at,head):
        g=q['active'];claim=self.claims[g]
        self.charge(status,dict(token=claim['credit']),at)
        self.settled[g]=dict(receipt=head,outcome=status,delivery=None)
        q['active']=None

    def validate_delivery(self,x):
        raw=x['raw']
        need(type(raw) is dict and raw.keys()=={'grant','card_pin','values','controls','state'} and valid(raw['grant']),'envelope')
        grant=raw['grant'];need(grant in self.claims,'unissued')
        claim=self.claims[grant]
        need(grant in self.dispatched and pin(self.original(grant))==raw['card_pin'],'unstarted or changed card')
        i,role=claim['i'],claim['role'];q=self.lane(i,role)
        lo,hi=claim['bounds'];v=raw['values'];state=raw['state']
        need(type(state) is str and state in {'returned','timeout','model_throttle','ssd_throttle','error'},'status')
        need(type(v) is list and len(v)<=hi-lo and type(raw['controls']) is list and len(record._canonical(raw))<=4096,'shape')
        need((state=='returned' and len(v)==hi-lo) or (state!='returned' and len(v)<hi-lo),'coverage')
        need((state!='error' or not v) and len(raw['controls'])<=4,'partial error')
        record._integer(x['wall_ms'],1)
        record._integer(x['cpu_ms'])
        budget=self.plan['limits']
        need(x['wall_ms']>=budget['minimum_overhead_ms']+budget['per_index_ms']*len(v) and
             x['cpu_ms']>=len(v),'underreported synthetic cost')
        return raw,grant,claim,i,role,q,lo,hi,v,state,budget

    def finish(self,x,at,head):
        raw,grant,claim,i,role,q,lo,hi,v,state,budget=self.validate_delivery(x)
        need(q['active']==grant and q['fence']==claim['fence'] and not q['stopped'],'stale or withdrawn')
        if state!='returned' and not v and not raw['controls']:
            status=state
        else:
            assessment=check_vector(self.domain[i],lo,v,raw['controls'])
            status=state if state!='returned' and assessment=='checked' else assessment
        payload=record._return(claim['credit'],status,pin(raw),pin(v) if status=='checked' else None,
                     True if status=='checked' else False if status=='control_failed' else None,
                     x['wall_ms'],x['cpu_ms'],0)
        credit=self.charge('finish',payload,at)
        status=self.book.terminal[claim['credit']]['status']
        self.settled[grant]=dict(receipt=head,outcome=status,delivery=pin(x),budget=credit)
        q['active']=None;q['replies'].append(head)
        if status in ('checked','timeout','model_throttle','ssd_throttle'):
            if v:
                need(len(q['values'])==q['cursor']==lo,'prefix')
                q['cursor']+=len(v);q['values'].extend(v);q['intervals'].append([lo,q['cursor']])
                cover(q['intervals'],0,q['cursor'])
            if status=='checked':
                self.cleared[head]=dict(i=i,role=role,context=claim['context'],bounds=[lo,hi],at=at,
                   grant=grant,run=claim['run'],artifact=pin(v),wall=x['wall_ms'],budget=credit,
                   initial=lo==0 and hi==2 and claim['fence']==1 and not q['recovery'],linked=claim['dependency'])
            else:
                q['cooldown']=at+budget['cooldown_ms']
                q['recovery']=True
                if not v and q['attempts'][lo]>=budget['max_attempts']:q['stopped']='attempt_limit'
        else:
            q['stopped']=status
            if status in ('overrun','control_failed','disagreement'):self.frozen=True

        if status!='checked':self.stop_links(q,status,at,head)

    def stop_links(self,q,reason,at,head):
        # Preserve the checked prefix and every original dependency. Outstanding
        # reservations cost their full lease when the result is no longer usable.
        for d in self.queues.values():
            if d['source'] in q['replies']:
                if d['active']:self.cancel(d,'withdrawn' if reason=='withdrawn' else 'interrupted',at,head)
                d['stopped']=d['stopped'] or 'source_'+reason

    def proposal(self,source,i,role):
        need(self.mode=='cooperative' and not self.closed and not self.frozen,'sealed or stopped')
        need(valid(source) and source in self.cleared,'no writer-verified result')
        q=self.lane(i,role)
        o=self.cleared[source]
        need([o['role'],role]==self.plan['policy']['direction'] and o['i']==i and
             o['context']==self.work(i) and o['run']==self.runs['first'],'mismatched evidence')
        origin=self.lane(i,'first')
        need(not self.stop(i) and self.pressure(i) is None and not origin['stopped'] and not origin['active']
             and not origin['source'] and not origin['recovery'] and origin['cursor']==2 and origin['fence']==1
             and origin['replies']==[source] and o['artifact']==pin(origin['values']) and o['bounds']==[0,2]
             and o['initial'] and not o['linked'] and o['wall']<=self.plan['policy']['threshold_ms'],'ineligible origin')
        need(not q['active'] and not q['stopped'] and not q['source'] and q['cursor']==0 and q['fence']==0,'recipient not pending')
        return dict(source=source,i=i,role=role,context=o['context'],width=4,challenge=pin([self.runs[role],o,4]))

    def change(self,x):
        need(type(x) is dict and set(x)=={'source','i','role','context','width','challenge'},'hint shape')
        expected=self.proposal(x['source'],x['i'],x['role'])
        need(pin(x)==pin(expected),'unbound hint')
        q=self.lane(x['i'],x['role'])
        q['width']=4;q['source']=x['source']

class Scheduler:
    """One local append-only control database with strict, replayable claims. No solver launch."""
    def __init__(self,path,plan,mode,resource='standard',*,clock=now,expected=None):
        verify_plan(plan)
        path=Path(path)
        need(path.is_absolute() and not str(path).startswith(('\\\\','//')) and not path.is_symlink()
             and path.parent.is_dir() and path.suffix=='.sqlite' and not path.resolve().is_relative_to(KIT),'private path')
        need(expected is None or path.is_file(),'missing existing database')
        self.spec=deepcopy(plan);self.mode=mode;self.resource=resource;self.clock=clock
        self.db=sqlite3.connect(path,isolation_level=None,timeout=5)
        self.db.execute('PRAGMA trusted_schema=OFF')
        self.db.execute('PRAGMA synchronous=FULL')
        self.st=State(self.spec,mode,resource)
        self.anchor=None
        try:
            with self.tx(setup=True):
                if self.st.seq==0:
                    need(expected is None,'missing journal')
                    self.append('open',dict(plan=pin(plan),mode=mode,resource=resource,
                        window=token(),runs={role:token() for role in allowed_ids(mode)}))
                if expected is not None:need(self.st.head==expected,'checkpoint changed')
        except Exception:
            self.db.close()
            raise
    def __enter__(self):return self
    def __exit__(self,*exc):self.db.close()
    @contextmanager
    def tx(self,setup=False,full=False):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            if setup:
                objects={r[0] for r in self.db.execute("select name from sqlite_master where name not like 'sqlite_%'")}
                if not objects:
                    self.db.execute('CREATE TABLE events(seq INTEGER PRIMARY KEY, kind TEXT, body TEXT, tick INTEGER, head TEXT UNIQUE)')
                    for action in ('DELETE','UPDATE'):
                        self.db.execute("CREATE TRIGGER guard_"+action+" BEFORE "+action+" ON events BEGIN SELECT RAISE(ABORT,'immutable'); END")
                else:need(objects=={'events','guard_DELETE','guard_UPDATE'},'other database')
            # The last durable sequence and head outlive both cache resets and failed transactions.
            if self.anchor is not None:
                seq0,head0=self.anchor
                need(self.db.execute('SELECT head FROM events WHERE seq=?',(seq0,)).fetchone()==(head0,),'committed prefix disappeared')
            if full:self.st=State(self.spec,self.mode,self.resource)
            s=self.st
            if s.seq:need(self.db.execute('SELECT head FROM events WHERE seq=?',(s.seq,)).fetchone()==(s.head,),'rollback')
            for seq,kind,b,t,h in self.db.execute('SELECT * FROM events WHERE seq>? ORDER BY seq',(s.seq,)):
                x=json.loads(b);need(record._canonical(x)==b,'noncanonical')
                s.apply(kind,x,t,seq,h)
            if s.seq:self.anchor=(s.seq,s.head)
            yield s
            self.db.commit()
            self.anchor=(s.seq,s.head)
        except BaseException:
            self.db.rollback()
            self.st=State(self.spec,self.mode,self.resource)
            raise
    def append(self,kind,data):
        s=self.st;seq=s.seq+1;tick=self.clock()
        b=record._canonical(data)
        head=pin([seq,s.head,kind,data,tick])
        s.apply(kind,json.loads(b),tick,seq,head)
        self.db.execute('INSERT INTO events VALUES (?,?,?,?,?)',(seq,kind,b,tick,head))
        return head
    def reserve(self,i,role):
        with self.tx() as s:
            q=s.lane(i,role)
            need(not s.stop(i),'capacity hold')
            need(not s.frozen and not s.closed and not q['active'] and not q['stopped'] and q['cursor']<16,'inactive or duplicate')
            need(self.clock()>=q['cooldown'],'cooldown')
            refusal=s.pressure(i)
            if refusal:
                self.append('capacity',refusal)
            else:
                body=card_body(s.domain[i],q['cursor'],min(q['cursor']+q['width'],16))
                x=dict(i=i,role=role,fence=q['fence']+1,bounds=body['bounds'],input_pin=pin(body),
                       context=s.work(i),run=s.runs[role],sequence=s.seq+1,dependency=q['source'],nonce=token())
                x['grant']=pin(x)
                self.append('reserve',x)
                return deepcopy(s.original(x['grant']))
        raise Hold('insufficient capacity')
    def check_capacity(self,i):
        # Explicit next-slot preflight when both cooperating lanes still have pending claims.
        with self.tx() as s:
            s.lane(i,allowed_ids(self.mode)[0])
            need(not s.closed and not s.frozen,'closed or frozen')
            if s.stop(i):return False
            need(any(j==i and not q['stopped'] and q['cursor']<16 for (j,r),q in s.queues.items()),'inactive')
            refusal=s.pressure(i)
            if refusal:self.append('capacity',refusal)
            return not refusal
    def _start_once(self,card):
        # Trusted local adapter checks canonical bytes before handing off a private copy.
        frame=deepcopy(card)
        with self.tx() as s:
            need(type(frame) is dict and pin(frame)==pin(s.original(frame.get('grant'))),'unbound frame')
            c=s.claims[frame['grant']]
            need(s.lane(c['i'],c['role'])['active']==frame['grant'],'inactive')
            self.append('dispatch',dict(grant=frame['grant'],card_pin=pin(frame)))
        return frame
    def execute(self,card):
        # No arithmetic runs before the successful commit of the execution start.
        return audit_result(self._start_once(card))
    def settle(self,raw,wall_ms,cpu_ms):
        return self._receive(raw,wall_ms,cpu_ms,False)['receipt']

    def accept(self,raw,wall_ms,cpu_ms):
        return self._receive(raw,wall_ms,cpu_ms,True)

    def _receive(self,raw,wall_ms,cpu_ms,automatic):
        # Return and optional runtime change are a single durable transaction.
        with self.tx() as s:
            need(type(raw) is dict and valid(raw.get('grant')),'unknown')
            x=dict(raw=deepcopy(raw),wall_ms=wall_ms,cpu_ms=cpu_ms)
            g=x['raw']['grant']
            prior=s.settled.get(g)
            if prior is None:
                h=self.append('return',x)
                applied=False
                if automatic and h in s.cleared:
                    try:hint=s.proposal(h,s.cleared[h]['i'],'second')
                    except Hold:pass
                    else:
                        self.append('hint',hint)
                        applied=True
                return dict(receipt=h,applied=applied,duplicate=False)
            s.validate_delivery(x)
            if prior['delivery']==pin(x):
                return dict(receipt=prior['receipt'],applied=False,duplicate=True)
            need(prior['delivery'] and not s.closed,'canceled or sealed')
            if g not in s.conflicts:
                self.append('conflict',dict(grant=g,original=prior['receipt'],alternate=pin(x)))
        # Reject *after* committing the quarantine. Never store a competing raw return.
        raise Hold('conflicting return')

    def withdraw(self,i,role):
        with self.tx():return self.append('withdraw',dict(i=i,role=role))
    def reconcile_unknown(self,i,role,*,expected_head,fence,worker_terminal):
        # Operator-only attestation. Never infer termination merely from elapsed time.
        with self.tx() as s:
            q=s.lane(i,role)
            return self.append('unknown',dict(i=i,role=role,grant=q['active'],expected_head=expected_head,
                           fence=fence,worker_terminal=worker_terminal))
    def screen(self,notices):
        """Read-only triage of opaque references. No evidence creation or enqueue."""
        with self.tx(full=True) as s:
            decisions=[]
            for item in notices:
                need(type(item) is dict and set(item)=={'kind','receipt'} and
                     type(item['kind']) is str and valid(item['receipt']),'notice shape')
                k,h=item['kind'],item['receipt']
                if k=='archival':reason='prior_exposure'
                elif k=='projection':reason='derived_view'
                elif k!='checked':reason='unknown_type'
                elif s.mode=='sealed':reason='ineligible'
                elif h not in s.cleared:reason='unknown_receipt'
                else:
                    try:s.proposal(h,s.cleared[h]['i'],'second')
                    except Hold:reason='ineligible'
                    else:reason='eligible'
                decisions.append(reason)
            return dict(head=s.head,decisions=decisions)

    def issue_hint(self,source,i,role):
        with self.tx() as s:return s.proposal(source,i,role)
    def use_hint(self,hint):
        with self.tx():return self.append('hint',hint)
    def close(self):
        with self.tx() as s:return s.closed or self.append('close',{})
    def progress(self,i,role):
        with self.tx() as s:
            q=s.lane(i,role)
            return dict(head=s.head,processed=q['cursor'],remaining=16-q['cursor'],scheduled_width=q['width'],
                        dependency=q['source'],pending=q['active'] is not None,dispatched=q['active'] in s.dispatched,stop=q['stopped'] or s.stop(i),fence=q['fence'],
                        recovery=q['recovery'],closed=s.closed is not None,frozen=s.frozen)
    def verify(self,head):
        with self.tx(full=True) as s:
            need(s.head==head,'changed journal')
            return s.seq
    def report(self,seal):
        with self.tx(full=True) as s:
            need(valid(seal) and seal==s.closed,'protected before closure')
            result=[]
            for (i,role),q in s.queues.items():
                whole=q['cursor']==16 and not q['stopped'] and cover(q['intervals'],0,16)
                cs=[c for c in s.claims.values() if (c['i'],c['role'])==(i,role)]
                paid=[]
                for c in cs:
                    t=s.book.terminal[c['credit']]
                    paid.append(t['body'] if t['kind']=='finish' else s.book.claims[c['credit']])
                result.append(dict(group=i,role=role,context=s.work(i),complete=whole,claims=len(cs),
                      charged_ms=sum(p['wall_ms'] for p in paid),charged_cpu=sum(p['cpu_ms'] for p in paid),
                      dispatches=sum(c['grant'] in s.dispatched for c in cs),
                      linked_claims=sum(c['dependency'] is not None for c in cs),output=pin(q['values']) if whole else None,
                      prefix=pin(q['values']),dependency=q['source'],coverage=q['cursor'],stop=q['stopped'] or (None if whole else s.stop(i)),
                      intervals=q['intervals'],recovery=q['recovery'],receipts=q['replies'],width=q['width']))
            b=s.book
            need(all(sum(row[k] for row in result)==b.costs[None,'charged',axis] for k,axis in
                     [('charged_ms','wall'),('charged_cpu','cpu')]),'inconsistent bills')
            links={(c['dependency'],c['run'],c['i']) for c in s.claims.values() if c['dependency']}
            return deepcopy(dict(lanes=result,unique_links=len(links),
                         linked_attempts=sum(row['linked_claims'] for row in result),dispatches=len(s.dispatched),capacity_stops=list(s.stops.values()),head=s.head,ledger=b.head,charged_ms=b.costs[None,'charged','wall'],
                 charged_cpu=b.costs[None,'charged','cpu'],counts=dict(b.counts),anchors=s.cleared,conflicts=s.conflicts,scientific_q=None,
                 admissions=0,spend_usd=0,frozen=s.frozen))
