// Settings -> Effects "Boss Duel Music" (user, 2026-12-01): on (default) boss duels (every third duel) play the boss's own
// theme; off they play the player's chosen character/opponent music, else the normal duel playlist.
import fs from 'node:fs';import assert from 'node:assert/strict';import {fileURLToPath} from 'node:url';
const root=fileURLToPath(new URL('../',import.meta.url)),read=p=>fs.readFileSync(root+p,'utf8').replace(/^﻿/,'');
globalThis.document??={documentElement:{classList:{toggle(){},add(){},remove(){}},dataset:{}}};
const opts=await import('./web/effect-options.js');
assert(opts.VISUAL_EFFECTS.some(([k,l])=>k==='bossMusic'&&l==='Boss Duel Music'),'listed under Effects');
assert.equal(opts.effectOn('bossMusic'),true,'on by default');
const mobile=read('android/web/mobile.js');
const screenMusicSource=mobile.match(/^function screenMusic\(\).*$/m)?.[0];
assert.ok(screenMusicSource);
const pick=new Function('options',`
 const {round,on,yours,mine,theme,alternate,picked=null,modded=null}=options;
 const screen='duel',snapshot=null,musicPreview=null;
 const state={run:{round,character:0,opponent:1},settings:{characterMusic:{0:yours},opponentMusic:{Opponent:mine}}};
 const content={characters:[{}, {name:'Opponent'}],soundtrack:[{id:'a'},{id:'b'}]};
 const activeSummonMusic=()=>null,musicKey=opponent=>opponent.name;
 const effectOn=()=>on,duelTheme=()=>theme,alternatePlaylist=()=>alternate;
 const isBossRound=run=>(run.round+1)%3===0,screenPicks=()=>picked,modDuelMusic=()=>modded;
 ${screenMusicSource}
 return screenMusic();
`);
assert.equal(pick({round:2,on:true,yours:'a',theme:'boss-theme'}),'boss-theme');
assert.equal(pick({round:2,on:false,yours:'a',theme:'boss-theme'}),'a');
assert.equal(pick({round:2,on:false,mine:'b',theme:'boss-theme'}),'b');
assert.equal(pick({round:2,on:false,theme:'boss-theme'}),'duel');
assert.equal(pick({round:1,on:false,theme:'opp'}),'opp');
assert.equal(pick({round:2,on:true,yours:'a',theme:'boss-theme',alternate:['alternate-boss']}),'boss');
assert.equal(pick({round:1,on:true,theme:'opp',alternate:['alternate-duel']}),'duel');
assert.equal(pick({round:1,on:true,yours:'a',theme:'opp',alternate:['alternate-duel']}),'a');
// A track picked for the duel screen, or a mod's duel music, still wins over the alternate soundtrack.
assert.equal(pick({round:1,on:true,theme:'opp',alternate:['alternate-duel'],picked:['mine']}),'duel');
assert.equal(pick({round:1,on:true,theme:'opp',alternate:['alternate-duel'],modded:'mod-track'}),'mod-track');
for(const l of ['de','es','fr','it','ja','ko','pt','zh']){const ui=JSON.parse(read(`android/web/i18n/${l}.json`)).ui;for(const s of ['Boss Duel Music',"Boss duels play the boss's own theme."])assert(ui[s],l+' '+s)}
console.log('PASS boss duel music toggle: Effects switch, on by default, off plays chosen or normal duel music in boss duels, 8 languages');
