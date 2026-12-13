"""Local line-oriented operator bridge. No weights or remote transport."""
import argparse, sys, json
from agents.worker import Hold, LIMIT
from . import consult

def prompt(raw):
    sys.stdout.buffer.write(raw+b'\n')
    sys.stdout.buffer.flush()
    return sys.stdin.buffer.readline(LIMIT+1)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('lineage',help='64 hexadecimal characters identifying one approved local model and configuration')
    try:
        print(json.dumps(consult(prompt,p.parse_args().lineage),sort_keys=True))
    except Hold as err:
        print(json.dumps({'state':'held','reason':str(err)}),file=sys.stderr)
        sys.exit(2)
