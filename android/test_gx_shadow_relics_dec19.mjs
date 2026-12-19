// The 7 GX shadow relics, one per Shadow Rider (user, 2026-12-19), run in the real duel engine with the Lua that
// passives.py writes: each one loads, plays several auto-played turns without script errors, and its stat changes land.
import fs from 'node:fs';import assert from 'node:assert/strict';import {execFileSync} from 'node:child_process';import {fileURLToPath} from 'node:url';
const {MobileDuel,M,R,I,B,L}=await import('./web/duel.js');
const root=fileURLToPath(new URL('../',import.meta.url)),json=p=>JSON.parse(fs.readFileSync(root+p,'utf8').replace(/^\uFEFF/,''));
const meta=json('android/web/content.json'),data=json('android/web/engine-data.json'),id=n=>{const c=meta.cards.find(c=>c.name===n);assert.ok(c,n);return c.id};
const python=fs.existsSync(root+'python/python.exe')?root+'python/python.exe':'python3';
const KEYS=['nightshrouds_darkness','tanias_challenge','zaloogs_plunder','camulas_kiss','abidos_escort','titans_shadow_game','amnaels_transmutation'].map(k=>'cursed_'+k);
const shadowPool=json('data/cursed-relics.json').approved;
for(const key of KEYS)assert.ok(shadowPool.includes(key),`${key} is in the shadow relic pool`);
const scripts=JSON.parse(execFileSync(python,['-B','-c',`import sys,json;sys.path.insert(0,'.');import passives
base={'curses':[],'challenge_level':0,'character':0}
print(json.dumps({k:passives.script(dict(base,artifacts=[k] if k else []),telemetry=False) for k in ${JSON.stringify(['',...KEYS])}}))`],{cwd:root,encoding:'utf8',maxBuffer:1<<26}));
const e=await new MobileDuel([...meta.cards,...meta.tokenCards]).init([data,json('android/web/scripts.json')]);
const LORD=id('Vampire Lord'),OX=id('Battle Ox'),QUEEN=id('Summoned Skull');
const fill=(...codes)=>Array.from({length:40},(_,i)=>codes[i%codes.length]);
// Puts a Vampire Lord (DARK Zombie), a Battle Ox (EARTH Beast-Warrior) and a Summoned Skull (DARK Fiend) on our field.
const SETUP=`local s=Effect.GlobalEffect() s:SetType(EFFECT_TYPE_FIELD|EFFECT_TYPE_CONTINUOUS) s:SetCode(EVENT_PHASE_START|PHASE_DRAW) s:SetOperation(function(e) e:Reset()
${[LORD,OX,QUEEN].map(code=>`Duel.MoveToField(Duel.CreateToken(0,${code}),0,0,LOCATION_MZONE,POS_FACEUP_ATTACK,true)`).join(' ')} end) Duel.RegisterEffect(s,0)`;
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
const firstTurn=key=>{const seen={};play(key,turn=>{if(turn===1)Object.assign(seen,{lord:atkOf(LORD),ox:atkOf(OX),queen:atkOf(QUEEN)})});return seen};
const base=firstTurn('');
assert.deepEqual(firstTurn('cursed_nightshrouds_darkness'),{lord:base.lord+500,ox:base.ox-300,queen:base.queen+500},"Nightshroud's Darkness");
assert.deepEqual(firstTurn('cursed_tanias_challenge'),{lord:base.lord+500,ox:base.ox+500,queen:base.queen+500},"Tania's Challenge on your turn");
assert.deepEqual(firstTurn('cursed_camulas_kiss'),{lord:base.lord+500,ox:base.ox,queen:base.queen},"Camula's Kiss");
assert.deepEqual(firstTurn('cursed_abidos_escort'),{lord:base.lord-300,ox:base.ox-300,queen:base.queen-300},"Abidos's Escort");
assert.deepEqual(firstTurn('cursed_titans_shadow_game'),{lord:base.lord,ox:base.ox,queen:base.queen+500},"Titan's Shadow Game");
for(const key of KEYS)play(key);
e.destroy();
console.log('PASS',KEYS.length,'GX shadow relics load, play out cleanly and change stats as written');
