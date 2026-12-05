export async function activateMenuItem(item, element, {playSettingsSound, playSelectionSound, open}) {
 if (item[4] === 'settings') playSettingsSound();
 else playSelectionSound();
 await open(item[4], element);
}

export function quickContinueMarkup(slots, characters, escape) {
 return `<section class="quick-continue" aria-labelledby="quick-continue-title">
  <h2 id="quick-continue-title">Quick continue</h2>
  <div class="quick-continue-slots">${slots.map(({slot, run}) => {
   const character = run ? characters[run.character] : null;
   const label = run ? character?.name || 'Saved run' : 'Empty';
   return `<button type="button" data-do="load-slot" data-slot="${slot}" ${run ? '' : 'disabled'}>
    <span class="quick-continue-label"><span>Slot ${slot}</span><strong>${escape(label)}</strong></span>
    ${character?.sprite ? `<img class="quick-continue-portrait" src="assets/${escape(character.sprite)}" alt="">` : ''}
   </button>`;
  }).join('')}</div>
 </section>`;
}

export function selectMenuCards(cards, count, random = Math.random) {
 const ids = [...new Set(cards.map(card => Number(card.id)).filter(id => Number.isSafeInteger(id) && id > 0))];
 const selected = [];
 while (selected.length < count && ids.length) {
  const index = Math.floor(random() * ids.length);
  selected.push(ids[index]);
  ids.splice(index, 1);
 }
 return selected;
}
