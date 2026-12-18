"""GX shop boosts (user, 2026-12-18): five archetype categories wired like Ojama and Blue-Eyes, plus GX staples in the
hand-written lists."""
import json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import campaign as g,shop_rewards as s,relic_affinity as ra
N=g.BY_NAME;M=lambda n,k:s.matches(N[n],k)
GX={'elementalhero':'Elemental HERO cards','destinyhero':'Destiny HERO cards','cyberdragon':'Cyber Dragon cards',
 'crystalbeast':'Crystal Beast cards','gladiatorbeast':'Gladiator Beast cards'}
keys=s.reward_keys()
for k,label in GX.items():
 assert k in keys and s.LABELS[k]==label and k in ra.ARCHETYPE_CATEGORIES and k in s.CATEGORY_RELICS,k
 assert all(r in g.ARTIFACTS for r in s.CATEGORY_RELICS[k]),k
 assert sum(s.matches(c,k) for c in g.CARDS)>=sum(s.matches(c,'ninja') for c in g.CARDS),k
# One member and one outsider per shelf.
assert M('Elemental HERO Neos','elementalhero') and M('Neo-Spacian Grand Mole','elementalhero') and M('Miracle Fusion','elementalhero')
assert not M('Destiny HERO - Diamond Dude','elementalhero') and not M('Evil HERO Inferno Wing','elementalhero')
assert M('Destiny HERO - Dasher','destinyhero') and M('Destiny Signal','destinyhero') and not M('Elemental HERO Avian','destinyhero')
assert M('Cyber Dragon','cyberdragon') and M('Proto-Cyber Dragon','cyberdragon') and M('Power Bond','cyberdragon') and M('Cyberdark Horn','cyberdragon')
assert not M('Cyber Harpie Lady','cyberdragon') and not M('Cyber Jar','cyberdragon')
assert M('Crystal Beast Ruby Carbuncle','crystalbeast') and M('Rainbow Dragon','crystalbeast') and not M('Crystal Seer','crystalbeast')
assert M('Gladiator Beast Bestiari','gladiatorbeast') and M('Gladiator Proving Ground','gladiatorbeast') and not M('Gladiator Beast Bestiari','crystalbeast')
# The old 'cyber' word bucket still means Machine.
assert s.RETIRED_THEMES['cyber']=='Machine' and 'cyberdragon' not in s.RETIRED_THEMES
# A randomized card never joins an archetype shelf.
assert all(k in s._R_NAMED for k in GX)
# Ceilings, icons and labels in every built-in language.
ceilings=json.loads((ROOT/'data/category-ceilings.json').read_text(encoding='utf8'))
assert all(ceilings.get(k)==ra.ARCHETYPE_CEILING for k in GX)
icons=(ROOT/'android/web/reward-icons.js').read_text(encoding='utf8')
assert all(re.search(r'\b'+k+r':type\(',icons) for k in GX)
for lang in ('de','es','fr','it','ja','ko','pt','zh','zh-tw','ar','tr'):
 ui=json.loads((ROOT/f'data/i18n/ui/{lang}.json').read_text(encoding='utf-8-sig'))
 assert all(ui.get(label) for label in GX.values()),lang
# GX staples added to the hand-written lists.
for name,key in [('Cyber Dragon','staple_monster'),('Dark Armed Dragon','staple_monster'),('Pot of Avarice','staple_spell'),
 ('Pot of Avarice','draw'),('Allure of Darkness','draw'),('Radiant Mirror Force','monster_removal'),('Twister','spelltrap_removal'),
 ('Icarus Attack','monster_removal'),('Icarus Attack','spelltrap_removal'),('Royal Decree','staple_trap')]:
 assert M(name,key),(name,key)
# Archetype-only draw stays on its own shelf, not in the general lists.
assert not M('Fifth Hope','draw') and not M('Space Gift','staple_spell')
print('PASS GX shop categories: five archetype shelves, members and outsiders, relics, ceilings, icons, labels, GX staples')
