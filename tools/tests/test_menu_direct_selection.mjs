import assert from 'node:assert/strict';
import {activateMenuItem, quickContinueMarkup, selectMenuCards} from '../../android/web/menu-grid.js';

for (const destination of ['characters', 'online', 'settings', 'main-menu']) {
 const calls = [];
 const element = {};
 await activateMenuItem(['', 0, '', '', destination], element, {
  playSettingsSound: () => calls.push('settings sound'),
  playSelectionSound: () => calls.push('selection sound'),
  open: (selected, selectedElement) => { calls.push(selected); assert.equal(selectedElement, element); },
 });
 assert.deepEqual(calls, [destination === 'settings' ? 'settings sound' : 'selection sound', destination]);
}
console.log('PASS menu destinations open on first selection');

assert.deepEqual(selectMenuCards([{id: 1}, {id: 2}, {id: 1}, {id: 3}], 5, () => 0), [1, 2, 3]);
assert.deepEqual(selectMenuCards([{id: 1}, {id: 2}, {id: 3}], 2, () => 0.9), [3, 2]);
assert.deepEqual(selectMenuCards([], 5), []);
console.log('PASS backdrop selects unique cards and handles small collections');

const quickSlots = quickContinueMarkup([
 {slot: 1, run: {character: 0}},
 {slot: 2, run: null},
 {slot: 3, run: {character: 20}},
], [{name: 'Joey & friends', sprite: 'dm03.png'}], value => value.replaceAll('&', '&amp;'));
assert.deepEqual(
 [...quickSlots.matchAll(/data-do="load-slot" data-slot="(\d)"\s*(disabled)?/g)]
  .map(([, slot, disabled]) => [slot, Boolean(disabled)]),
 [['1', false], ['2', true], ['3', false]],
);
assert.match(quickSlots, /Joey &amp; friends/);
assert.match(quickSlots, /Saved run/);
assert.deepEqual(
 [...quickSlots.matchAll(/<img[^>]+src="([^"]+)" alt="">/g)].map(([, src]) => src),
 ['assets/dm03.png'],
);
console.log('PASS quick continue links occupied slots and disables empty slots');
