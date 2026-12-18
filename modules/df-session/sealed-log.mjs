import {DatabaseSync} from 'node:sqlite'
import {openSync,closeSync,lstatSync} from 'node:fs'
import {resolve} from 'node:path'
import {randomBytes} from 'node:crypto'
import {canonical,sha,parse} from './canonical.mjs'
import {seal,unseal} from './vault.mjs'
import {digest,requireThat as check} from '../df-core/core.mjs'

const schema="CREATE TABLE records(seq INTEGER PRIMARY KEY, prev TEXT NOT NULL, ciphertext TEXT NOT NULL, checksum TEXT NOT NULL UNIQUE, active INTEGER NOT NULL DEFAULT 0 CHECK(active=0)) STRICT"
const updates="CREATE TRIGGER immutable BEFORE UPDATE ON records BEGIN SELECT RAISE(ABORT,'immutable'); END"
const deletes="CREATE TRIGGER durable BEFORE DELETE ON records BEGIN SELECT RAISE(ABORT,'immutable'); END"
const schemas=[schema,updates,deletes]
const binding='df.sealed-log/1'
const message=(seq,prev)=>sha({binding,seq,prev})

// Single trusted coordinator under a private, non-shared parent. No third-party databases.
export class SealedLog {
  #db
  #key
  #reduce
  constructor(path,key,reduce,genesis=null){
    check(Buffer.isBuffer(key)&&key.length===32 && typeof reduce==='function','host')
    check(typeof path==='string' && path.endsWith('.session.sqlite'),'file')
    const p=resolve(path)
    if(genesis!==null)closeSync(openSync(p,'wx',0o600))
    const info=lstatSync(p)
    check(info.isFile() && info.nlink===1 && !info.isSymbolicLink(),'file')
    this.#key=Buffer.from(key)
    this.#reduce=reduce
    try {
      const db=this.#db=new DatabaseSync(p,{allowExtension:false})
      db.exec('PRAGMA trusted_schema=OFF; PRAGMA synchronous=FULL; PRAGMA busy_timeout=4000;')
      if(genesis!==null){
        check(db.prepare('PRAGMA journal_mode=WAL').get().journal_mode==='wal','wal')
        db.exec('BEGIN IMMEDIATE')
        for(const statement of schemas)db.exec(statement)
        const seed=sha({binding,nonce:randomBytes(32).toString('hex')})
        const first={kind:'init',data:genesis}
        this.#reduce(null,first)
        this.#put(0,seed,first)
        db.exec('COMMIT')
      }
      this.read()
    }catch(e){this.close();throw e}
  }
  close(){try{this.#db?.close()}finally{this.#key.fill(0);this.#db=null}}
  #put(seq,prev,event){
    const ciphertext=seal(this.#key,event,message(seq,prev))
    const checksum=sha({seq,prev,ciphertext})
    this.#db.prepare('INSERT INTO records(seq,prev,ciphertext,checksum) VALUES(?,?,?,?)').run(seq,prev,ciphertext,checksum)
    return checksum
  }
  read(expected=null){
    const db=this.#db
    const actual=db.prepare("SELECT sql FROM sqlite_master WHERE sql IS NOT NULL ORDER BY rowid").all()
    check(canonical(actual.map(x=>x.sql))===canonical(schemas),'schema')
    check(db.prepare('PRAGMA journal_mode').get().journal_mode==='wal','wal')
    let head,state=null,n=0
    for(const row of db.prepare('SELECT * FROM records ORDER BY seq').iterate()){
      const {seq,prev,ciphertext,checksum,active}=row
      digest(prev)
      check(seq===n && (n===0||prev===head) && active===0 && checksum===sha({seq,prev,ciphertext}),'chain')
      const event=unseal(this.#key,ciphertext,message(seq,prev))
      state=this.#reduce(state,event)
      head=checksum
      n++
    }
    check(n>0 && (expected===null||expected===head),'checkpoint')
    return {state,head,events:n-1}
  }
  append(expected,event){
    digest(expected)
    this.#db.exec('BEGIN IMMEDIATE')
    try{
      const r=this.read(expected)
      const data=parse(canonical(event))
      const state=this.#reduce(r.state,data)
      const head=this.#put(r.events+1,expected,data)
      this.#db.exec('COMMIT')
      return {head,events:r.events+1,state}
    }catch(err){this.#db.exec('ROLLBACK');throw err}
  }
}
