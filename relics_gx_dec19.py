"""GX shadow relic fusions (user, 2026-12-19): three Shadow Riders' shadow relics each fuse with a matching normal relic.
The fused relic keeps the shadow relic's drawback and grows the boost (user's choice). Recipes are secret: never in patch
notes or in-game.

Each fused relic runs both pieces' own effects unchanged, plus one extra ATK boost on top, so the rules stay identical to
the pieces the player already knows.
"""
# key, name, rules text, illustration (card name), pieces (relic_fusions.FUSED rows; the price is the sum of the pieces)
FUSED=[
 ('camulas_night_court',"Camula's Night Court",'Zombie monsters you control gain 1,000 ATK and 500 DEF. Each time a Zombie monster you control destroys a monster by battle: gain 500 LP. Each time a Zombie monster you control is destroyed, take 500 damage.',
  'Vampire Lord',('cursed_camulas_kiss','vampires_bite')),
 ('titans_infernal_pact',"Titan's Infernal Pact",'Fiend monsters you control gain 1,000 ATK. Each time a Fiend monster you control is destroyed: inflict 400 damage to your opponent. At the start of each Standby Phase, the turn player takes 300 damage.',
  'Archfiend of Gilfer',('cursed_titans_shadow_game','twisted_love')),
 ('tanias_arena',"Tania's Arena",'During your turn, monsters you control gain 500 ATK. During your opponent\'s turn, monsters you control lose 500 DEF. "Amazoness" monsters you control gain 800 ATK. Once per turn, an "Amazoness" monster you control is not destroyed by battle.',
  'Amazoness Paladin',('cursed_tanias_challenge','amazon_pride')),
]
FUSED_KEYS=frozenset(k for k,*_ in FUSED)

# The extra boost each fused relic adds on top of its two pieces: (ATK, which monsters).
# Camula: 500 (Kiss) + 200 (Bite) + 300 = 1,000. Titan: 500 (Shadow Game) + 200 (Twisted Love) + 300 = 1,000.
# Tania: 300 (Amazon Pride) + 500 = 800 for "Amazoness" monsters.
ZOMBIE='c:IsRace(RACE_ZOMBIE)'
FIEND='c:IsRace(RACE_FIEND)'
AMAZONESS='c:IsSetCard(0x4)'
BONUS={'camulas_night_court':(300,ZOMBIE),'titans_infernal_pact':(300,FIEND),'tanias_arena':(500,AMAZONESS)}
PIECES={k:pieces for k,_,_,_,pieces in FUSED}


def fused(key:str)->str|None:
 if key not in FUSED_KEYS:return None
 from approved_relic_effects import effect,stat
 parts=[effect('approved_'+piece.removeprefix('cursed_')) for piece in PIECES[key]]
 value,target=BONUS[key]
 return '\n'.join((*parts,stat('EFFECT_UPDATE_ATTACK',value,target)))
