// The 3 GX shadow relic fusions (relics_gx_dec19.py, user 2026-12-19) run in the real duel engine with the Lua that
// passives.py writes: each one loads, plays several auto-played turns without script errors, and its stat changes land.
import fs from 'node:fs';import assert from 'node:assert/strict';import {execFileSync} from 'node:child_process';import {fileURLToPath} from 'node:url';
const {MobileDuel,M,R,I,B,L}=await import('./web/duel.js');
const root=fileURLToPath(new URL('../',import.meta.url)),json=p=>JSON.parse(fs.readFileSync(root+p,'utf8').replace(/^\uFEFF/,''));
const meta=json('android/web/content.json'),data=json('android/web/engine-data.json'),id=n=>{const c=meta.cards.find(c=>c.name===n);assert.ok(c,n);return c.id};
const python=fs.existsSync(root+'python/python.exe')?root+'python/python.exe':'python3';
const KEYS=['camulas_night_court','titans_infernal_pact','tanias_arena'];
const scripts=JSON.parse(execFileSync(python,['-B','-c',`import sys,json;sys.path.insert(0,'.');import passives
base={'curses':[],'challenge_level':0,'character':0}
print(json.dumps({k:passives.script(dict(base,artifacts=[k] if k else []),telemetry=False) for k in ${JSON.stringify(['',...KEYS])}}))`],{cwd:root,encoding:'utf8',maxBuffer:1<<26}));
const e=await new MobileDuel([...meta.cards,...meta.tokenCards]).init([data,json('android/web/scripts.json')]);
const LORD=id('Vampire Lord'),OX=id('Battle Ox'),SKULL=id('Summoned Skull'),PALADIN=id('Amazoness Paladin');
const fill=(...codes)=>Array.from({length:40},(_,i)=>codes[i%codes.length]);
// Puts a Vampire Lord (Zombie), a Battle Ox (Beast-Warrior), a Summoned Skull (Fiend) and an Amazoness Paladin on our field.
const SETUP=`local s=Effect.GlobalEffect() s:SetType(EFFECT_TYPE_FIELD|EFFECT_TYPE_CONTINUOUS) s:SetCode(EVENT_PHASE_START|PHASE_DRAW) s:SetOperation(function(e) e:Reset()
${[LORD,OX,SKULL,PALADIN].map(code=>`Duel.MoveToField(Duel.CreateToken(0,${code}),0,0,LOCATION_MZONE,POS_FACEUP_ATTACK,true)`).join(' ')} end) Duel.RegisterEffect(s,0)`;
const atkOf=code=>e.query(0,L.MZONE).filter(Boolean).find(c=>c.code===code)?.attack;
function play(key,look=()=>{}){
 e.start(fill(OX),fill(LORD,OX),8000,8000,5,5,[],[],SETUP+'\n'+scripts[key]);
 const looked=new Set();
 for(let i=0;i<4000&&e.pending&&!e.finished&&e.turn<=5;i++){
  const m=e.pending;
  if(m.type===M.SELECT_IDLECMD&&m.player===0&&!looked.has(e.turn)){looked.add(e.turn);look(e.turn)}
  if(m.type===M.SELECT_IDLECMD){e.respond({type:R.SELECT_IDLECMD,action:m.to_ep?I.TO_EP:I.TO_BP,index:null});continue}
  if(m.type===M.SELECT_BATTLECMD){e.respond(m.to_m2||m.to_ep?{type:R.SELECT_BATTLECMD,action:m.to_m2?B.TO_M2:B.TO_EP,index:null}:{type:R.SELECT_BATTLECMD,action:B.SELECT_BATTLE,index:0});continue}
  e.respond(e.auto());
 }
 assert.deepEqual(e.errors.filter(x=>String(x).trim()),[],key+': no script errors');
}
const firstTurn=key=>{const seen={};play(key,turn=>{if(turn===1)Object.assign(seen,{lord:atkOf(LORD),ox:atkOf(OX),skull:atkOf(SKULL),paladin:atkOf(PALADIN)})});return seen};
const base=firstTurn('');
assert.deepEqual(firstTurn('camulas_night_court'),{...base,lord:base.lord+1000},"Camula's Night Court");
assert.deepEqual(firstTurn('titans_infernal_pact'),{...base,skull:base.skull+1000},"Titan's Infernal Pact");
assert.deepEqual(firstTurn('tanias_arena'),{lord:base.lord+500,ox:base.ox+500,skull:base.skull+500,paladin:base.paladin+1300},"Tania's Arena on your turn");
for(const key of KEYS)play(key);
e.destroy();
console.log('PASS',KEYS.length,'GX shadow relic fusions load, play out cleanly and change stats as written');
