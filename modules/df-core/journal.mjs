import {DatabaseSync} from 'node:sqlite'
import {canonical,parse,pin,originalHash,integer,requireThat,minimize,hint} from './core.mjs'
import {randomBytes} from 'node:crypto'

const start=pin({journal:'review/1',originalHash})
const ZERO='0'.repeat(64)
// The caller is the single trusted coordinator. Database rows carry references, never source text.
export class Journal {
  #db
  #anchor
  constructor(file,expected=null,readonly=false) {
    this.#anchor=expected
    const db=this.#db=new DatabaseSync(file,{allowExtension:false,readOnly:readonly})
    try {
      db.exec('PRAGMA trusted_schema=OFF; PRAGMA busy_timeout=3000; PRAGMA synchronous=FULL;')
      const tables=db.prepare("SELECT name FROM sqlite_master WHERE type='table'").all()
      requireThat(!tables.length || (tables.length===1 && tables[0].name==='review_v1'),'foreign-db')
      if (readonly) requireThat(tables.length===1)
      else db.exec("PRAGMA journal_mode=WAL")
      if (!tables.length) db.exec(`
        CREATE TABLE review_v1(
          seq INTEGER PRIMARY KEY, prev TEXT NOT NULL, address TEXT NOT NULL,
          kind TEXT NOT NULL CHECK(kind IN ('issue','lease','ack','withdraw','feedback')),
          at INTEGER NOT NULL, data TEXT NOT NULL, hash TEXT NOT NULL UNIQUE,
          activation INTEGER NOT NULL DEFAULT 0 CHECK(activation=0),
          UNIQUE(address,kind)) STRICT;
        CREATE TRIGGER no_change BEFORE UPDATE ON review_v1 BEGIN SELECT RAISE(ABORT,'append only'); END;
        CREATE TRIGGER no_delete BEFORE DELETE ON review_v1 BEGIN SELECT RAISE(ABORT,'append only'); END;
      `)
      const snap=this.audit()
      if (expected!==null) requireThat(snap.head===expected,'anchor')
    } catch(e) {db.close();throw e}
  }
  close(){ this.#db.close() }
  audit() {
    const rows=this.#db.prepare('SELECT * FROM review_v1 ORDER BY seq').all()
    let head=start,count=0,last=0
    const seen=new Map(),states=new Map()
    for(const {hash,activation,...r} of rows) {
      requireThat(r.seq===++count && r.prev===head && r.at>=last && activation===0 &&
        hash===pin(r),'chain')
      const before=states.get(r.address)
      const allowed=({issue:[undefined],lease:['issue'],ack:['lease'],withdraw:['issue','lease','ack'],
        feedback:[undefined]})[r.kind]
      requireThat(allowed?.includes(before),'transition')
      const data=parse(r.data)
      if (r.kind==='issue') {
        requireThat(data.actor!==ZERO && !seen.has(data.token) && r.at<data.deadline,'reuse')
        seen.set(data.token,r.address)
      }
      states.set(r.address,r.kind)
      last=r.at
      head=hash
    }
    return {head,count,last,states,rows}
  }
  #atomic(fn) {
    this.#db.exec('BEGIN IMMEDIATE')
    try {
      const snap=this.audit()
      if(this.#anchor!==null) requireThat(snap.head===this.#anchor,"stale-anchor")
      const result=fn(snap)
      this.#db.exec('COMMIT')
      return result
    } catch (e) {this.#db.exec('ROLLBACK');throw e}
  }
  #append(snap,address,kind,at,value) {
    integer(at);requireThat(at>=snap.last,'clock')
    const record={seq:snap.count+1,prev:snap.head,address,kind,at,data:canonical(value)}
    const hash=pin(record)
    this.#db.prepare('INSERT INTO review_v1(seq,prev,address,kind,at,data,hash) VALUES(?,?,?,?,?,?,?)')
      .run(record.seq,record.prev,address,kind,at,record.data,hash)
    return hash
  }
  issue(request,now) {
    const packet=minimize(request)
    const address=pin([request.evidence,request.intent,request.relation])
    return this.#atomic(s=>{
      requireThat(!s.states.has(address) && request.deadline>now,'duplicate-or-expired')
      const hash=this.#append(s,address,'issue',now,{actor:pin(request),token:packet.token,deadline:request.deadline})
      return {address,hash}
    })
  }
  // Only the returned packet, never the journal address or lease, is for a blind broker.
  lease(address,request,now,ttl) {
    integer(ttl,1)
    return this.#atomic(s=>{
      const row=s.rows.find(r=>r.address===address && r.kind==='issue')
      requireThat(row && s.states.get(address)==='issue','inactive')
      const {actor,token,deadline}=parse(row.data)
      requireThat(actor===pin(request) && now<deadline && ttl<=deadline-now,'stale')
      const packet=minimize(request,token)
      const lease=randomBytes(16).toString('hex')
      this.#append(s,address,'lease',now,{lease,expires:now+ttl})
      return {lease,packet}
    })
  }
  ack(address,lease,request,now) {
    return this.#atomic(s=>{
      requireThat(s.states.get(address)==='lease','inactive')
      const issued=parse(s.rows.find(r=>r.address===address && r.kind==='issue').data)
      const claim=parse(s.rows.find(r=>r.address===address && r.kind==='lease').data)
      requireThat(issued.actor===pin(request) && claim.lease===lease && now<claim.expires,'stale')
      return this.#append(s,address,'ack',now,{received:true})
    })
  }
  withdraw(address,now) {
    return this.#atomic(s=>{
      requireThat(['issue','lease','ack'].includes(s.states.get(address)),'inactive')
      return this.#append(s,address,'withdraw',now,{cancelled:true})
    })
  }
  adjust(source,pending,receipt,now) {
    const result=hint(source,pending,receipt)
    return this.#atomic(s=>{
      const address=pin(['adjust',pending.id])
      requireThat(!s.states.has(address),'duplicate')
      this.#append(s,address,'feedback',now,{receipt:result.receipt,dependency:result.dependency,
        previous:pending.id,next:result.next.id,width:result.next.target.width})
      return result
    })
  }
  summary() {
    const {count,states}=this.audit()
    const totals={issue:0,lease:0,ack:0,withdraw:0,feedback:0}
    for(const state of states.values()) totals[state]++
    return {schema:'review-counts/1',events:count,totals,admissions:0,dispatches:0}
  }
}
