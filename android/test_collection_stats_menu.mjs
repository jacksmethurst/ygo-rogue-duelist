import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

const mobile=readFileSync(new URL('./web/mobile.js',import.meta.url),'utf8');
const {ok,deepEqual:eq}=assert;

// The main menu enters Collection, and both views expose the same section switch.
const menuSource=mobile.match(/^const baseMenu=(.*);$/m)?.[1];
assert.ok(menuSource);
const mainMenu=Function(`return ${menuSource}`)();
eq(mainMenu.filter(([, , , , action])=>['collection','stats'].includes(action)).map(([label, , , , action])=>[label,action]),
 [['Profile','collection']]);

const navSource=mobile.slice(mobile.indexOf('const COLLECTION_TABS='),mobile.indexOf('// Achievements sort'));
const {collectionNavigation,statsNavigation}=Function('btn',`${navSource};return {collectionNavigation,statsNavigation}`)(
 (label,action,attributes)=>`<button data-do="${action}" ${attributes}>${label}</button>`);
for(const [current,markup] of [['collection',collectionNavigation('cards')],['stats',statsNavigation('personal')]]){
 ok(markup.includes('aria-label="Profile"'),'the navigation has the same title as the menu item');
 ok(markup.includes('data-do="collection"')&&markup.includes('data-do="stats"'),'both sections are reachable');
 ok(markup.includes(`data-do="${current}" aria-current="true"`),'the active section is announced');
 eq((markup.match(/aria-current/g)||[]).length,1);
}
ok(collectionNavigation('cards','<input>').includes('<input>'),'collection search controls remain in the navigation');
eq((statsNavigation('personal').match(/data-do="stats-kind"/g)||[]).length,4,'all stats views remain available');

console.log('PASS Profile main-menu entry and section navigation');
