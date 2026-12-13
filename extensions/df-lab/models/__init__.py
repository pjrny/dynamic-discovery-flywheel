"""Use one operator for several advisory roles or one local adapter per role."""
from agents.engine import Session, GRAPH, AXES
from agents.worker import ROLES, role_spec, encode, parse, validate, pin, need, Hold
from taxonomy import valid
from secrets import token_hex

ADVISORY=('paper_forensics','discovery','taxonomy','blind_audit','blind_match','methods','predictor')

def consult(local, lineage, overrides=None):
    """Trusted adapters receive one JSON byte frame at a time and return JSON bytes."""
    overrides=overrides or {}
    need(valid(lineage) and callable(local) and type(overrides) is dict and
         all(k in ADVISORY for k in overrides),'adapter')
    session=Session()
    records=[]
    def ask(role,data):
        # Issue once. The adapter receives neither the reference answer nor previous cards.
        agent,model=overrides.get(role,(local,lineage))
        need(valid(model) and callable(agent),'lineage')
        grant=session.issue(role,role,data)
        spec=role_spec(role)
        ticket=token_hex(16)
        raw=encode({'request':ticket,'brief':spec['brief'],'rules':spec['rules'],'input':data})
        response=agent(raw)
        need(type(response) is bytes,'byte response required')
        reply=parse(response)
        need(type(reply) is dict and set(reply)=={'request','answer'} and reply['request']==ticket,'stale reply')
        answer=reply['answer']
        validate(ROLES[role][2],answer)
        expected=session.execute(grant)
        record=dict(model=model,role=role,prompt=spec['brief_pin'],rules=spec['rules_pin'],
                    card=pin(parse(raw)),answer=pin(answer),agreement=expected==answer)
        records.append(record)
        return expected
    src=ask('paper_forensics',{'revision':1,'anchor':1})
    lead=ask('discovery',{**src,'witness':False})
    coords=ask('taxonomy',{'axes':AXES})
    view=session.run('projector',{'graph':GRAPH})
    audit=ask('blind_audit',view)
    proposal=ask('blind_match',view)
    broker=session.run('blind_broker',{**audit,**proposal})
    ready=ask('methods',{**lead,**coords,**broker})
    ask('predictor',ready)
    return dict(kind='synthetic',state='review' if all(x['agreement'] for x in records) and ready['ready'] else 'held',
                model_lineages=len({r['model'] for r in records}),records=records,independent=False,
                admits=0,grade=None,method_changed=False)
