"""Adds the twelve GX era duelists (user, 2026-12-18) and builds their starter packs.

Each duelist gets a themed starter pack made from cards already in the pool:
their own named cards first, then same-Type monsters to round the pack out,
then the staple Spells and Traps most other starter packs already share.

Safe to re-run: it rebuilds the twelve packs and the roster file from scratch
and never touches the other duelists.

Usage: python tools/add_gx_characters.py
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'tools'))

FIRST_ID = 250
PACK_SIZE = 9
MIN_COMMONS = 58
FILLER_LEVEL_CAP = 4
BOSS_LEVEL = 7
# Yugi's knights only make sense alongside Arcana Knight Joker, so they never pad out another duelist's pack.
FILLER_EXCLUSIONS = ("Queen's Knight", "King's Knight", "Jack's Knight")
HIGH_RARITIES = ('Super Rare', 'Ultra Rare', 'Secret Rare', 'Ultimate Rare')
SUPPORT_PACK_COUNT = 2
VARIANTS_INDENT = 2
GX_PACK_PREFIX = 'EN-'
GX_ERA_START = '2005-05'
TYPE_FUSION, TYPE_RITUAL, TYPE_MONSTER = 0x40, 0x80, 0x1
BONUS = 'Shared rewards: summons, damage, powerful monsters and more.'
COLOR = '#e5c58a'
PORTRAIT_SIZE, PACK_ART_SIZE = (1080, 1080), (720, 1440)

STAPLES = ['Pot of Greed', 'Book of Moon', 'Graceful Charity', 'Swords of Revealing Light', 'Sangan',
           'Mirror Force', 'Monster Reborn', 'Mystical Space Typhoon', 'Call of the Haunted',
           'Premature Burial', 'Waboku', 'Fissure', 'Dust Tornado', 'Magic Cylinder', 'Heavy Storm',
           'Trap Hole', 'Tribute to the Doomed', 'Magic Jammer', 'Dark Hole', 'Soul Exchange',
           'Card Destruction', 'The Shallow Grave']
FUSION_STAPLES = ['Polymerization', 'Fusion Sage', 'King of the Swamp', 'Fusion Recovery', 'De-Fusion']

# key, name, Type, Attribute, theme line, signature cards, starting relic, unlock rule,
# name pattern for their own cards, extra named cards, Types used to round the pack out.
DUELISTS = [
    dict(key='JADEN-YUKI', name='Jaden Yuki', race='Warrior', attribute='LIGHT', theme='Warrior / Fusion',
         cards=['Elemental HERO Flame Wingman', 'Winged Kuriboh', 'Polymerization'], relic='fusion_lab',
         unlock=None, fusion=True, fill=['Warrior'],
         own=r'^Elemental HERO|^Neo-Spacian|Winged Kuriboh|^Skyscraper|^Hero |^A Hero Emerges|Miracle Fusion|'
             r'Bubble (Blaster|Shuffle|Illusion)|Spark Blaster|Wroughtweiler|Dark Catapulter|Card Trooper|'
             r'^Neo Space|Common Soul|Contact Out|Feather Shot|Burst Return|Clay Charge|Elemental Recharge|'
             r'^[RHEO] - |Fake Hero|Reverse of Neos|Convert Contact|Cocoon|^NEX$|Instant Neo Space|Neos Force',
         drop=r'Necroid Shaman', extra=[]),
    dict(key='SYRUS-TRUESDALE', name='Syrus Truesdale', race='Machine', attribute='EARTH', theme='Machine / Vehicroid',
         cards=['Super Vehicroid Jumbo Drill', 'Steamroid', 'Power Bond'], relic='machine_foundry',
         unlock=('won_as:24', 'Win a run with Mokuba Kaiba'), fusion=True, fill=['Machine'],
         own=r'roid\b|Vehicroid|Power Bond|Limiter Removal|Wonder Garage|Mega Fortress|No Entry!!|'
             r'Cyber Summon Blaster|Supercharge|Life Equalizer|Heavy Mech Support Platform',
         drop=r'Dark Jeroid|Necroid Shaman', extra=[]),
    dict(key='CHAZZ-PRINCETON', name='Chazz Princeton', race='Dragon', attribute='WIND', theme='Dragon / Level-Up',
         cards=['Armed Dragon LV7', 'Ojama Yellow', 'Ojama King'], relic='stubborn_trio',
         unlock=('won_as:19', 'Win a run with Duke Devlin'), fusion=True, fill=['Dragon', 'Beast'],
         own=r'^Ojama|^Armed Dragon|^X-Head Cannon|^Y-Dragon Head|^Z-Metal Tank|^XY|^YZ|^XZ|^V-Tiger|^W-Wing|^VW|'
             r'^Chthonian|Masked Dragon|^Level Up!|Level Modulation|Frontline Base|Helpoemer|Infernal Incinerator|'
             r'White Knight|Dragonic Knight|Ojam',
         drop=r'^$', extra=['The Dark - Hex-Sealed Fusion']),
    dict(key='ALEXIS-RHODES', name='Alexis Rhodes', race='Fairy', attribute='LIGHT', theme='Fairy / Ritual',
         cards=['Cyber Blader', 'Etoile Cyber', 'Cyber Prima'], relic='ritual_stage',
         unlock=('won_as:22', 'Win a run with Tea Gardner'), fusion=True, fill=['Fairy', 'Warrior'],
         own=r'^Cyber (Blader|Tutu|Prima|Gymnast|Petit Angel|Angel)|Etoile Cyber|Blade Skater|Machine Angel|'
             r'Doble Passe|Pure Pupil|Allegro Toile|Ritual Weapon|Ritual Sanctuary|Advanced Ritual Art|'
             r'Ritual Foregone|Ritual Raven|Prima Light|Hallowed Life Barrier',
         drop=r'^$', extra=['Senju of the Thousand Hands', 'Manju of the Ten Thousand Hands', 'Sonic Bird',
                           'Shining Angel', 'Warrior Lady of the Wasteland', 'Command Knight',
                           'Reinforcement of the Army', 'The Warrior Returning Alive']),
    dict(key='ZANE-TRUESDALE', name='Zane Truesdale', race='Machine', attribute='LIGHT', theme='Machine / Cyber',
         cards=['Cyber End Dragon', 'Cyber Dragon', 'Power Bond'], relic='scrap_yard_engine',
         unlock=('won_as:20', 'Win a run with Noah Kaiba'), fusion=True, fill=['Machine', 'Dragon'],
         own=r'^Cyber Dragon|^Cyber (Twin|End|Barrier|Laser|Phoenix|Kirin|Esper|Ogre)|^Proto-Cyber|^Cyberdark|'
             r'Power Bond|Cyber Shadow Gardna|Future Fusion|Overload Fusion|^Chimeratech|Limiter Removal|'
             r'Photon Generator Unit|Attack Reflector Unit|Different Dimension Capsule|Trap Booster|'
             r'Fusion Guard|Hunter Dragon|Infernal Dragon|Exploder Dragon|Rare Metal Dragon|Armored Cybern',
         drop=r'^$', extra=['Masked Dragon', 'Twin-Headed Behemoth']),
    dict(key='BASTION-MISAWA', name='Bastion Misawa', race='Dinosaur', attribute='WATER', theme='Science / WATER',
         cards=['Water Dragon', 'Hydrogeddon', 'Bonding - H2O'], relic='graduation_exam',
         unlock=('won_as:28', 'Win a run with Rebecca Hawkins'), fusion=False, fill=['Dinosaur', 'Aqua', 'Rock'],
         own=r'Hydrogeddon|Oxygeddon|^Water Dragon|^Bonding|Carboneddon|Duoterion|Magnet Warrior|Litmus|'
             r'Vorse Raider|Mathematician|A Legendary Ocean|Ring of Magnetism|^Spiritual \w+ Art|'
             r'^Element (Dragon|Magician|Saurus|Soldier|Valkyrie|Doom)|Mad Sword Beast|Gilasaurus|Black Tyranno|'
             r'Blast with Chain|Rising Energy|Shield Crush|Curse of Anubis|Spirit Barrier|Last Will',
         drop=r'^$', extra=[]),
    dict(key='DR-CROWLER', name='Dr. Crowler', race='Machine', attribute='EARTH', theme='Machine / Ancient Gear',
         cards=['Ancient Gear Golem', 'Ancient Gear Soldier', 'Ancient Gear Castle'], relic='tribute',
         unlock=('won_as:251', 'Win a run with Syrus Truesdale'), fusion=False, fill=['Machine'],
         own=r'^Ancient Gear|Ultimate Ancient Gear Golem|^(Green|Red|Yellow) Gadget|Heavy Mech Support Platform|'
             r'Limiter Removal|Magnet Circle|^Machine King|Damage Condenser|Statue of the Wicked|Geartown|'
             r'Spell Gear|Pot of Avarice|Mechanicalchaser|Cannon Soldier|Robotic Knight|Weapon Change|'
             r'Trojan Blast|Stronghold the Moving Fortress',
         drop=r'^$', extra=[]),
    dict(key='CAMULA', name='Camula', race='Zombie', attribute='DARK', theme='Zombie / DARK',
         cards=['Vampire Genesis', 'Vampire Lord', 'Vampire Lady'], relic='vampires_bite',
         unlock=('won_as:254', 'Win a run with Zane Truesdale'), fusion=False, fill=['Zombie'],
         own=r'^Vampire|Zombie Werewolf|Illusion Gate|Genesis Crisis|Red Ghost Moon|Pyramid Turtle|Spirit Reaper|'
             r'Book of Life|Call of the Mummy|Ryu Kokki|Regenerating Mummy|Soul-Absorbing Bone Tower|'
             r'Despair from the Dark|Dark Dust Spirit|Zombie Master|Il Blud|Master Kyonshee|Double Coston|'
             r'Giant Rat|Red-Eyes Zombie Dragon|Zombie World|Bat\b',
         drop=r'^$', extra=[]),
    dict(key='KAGEMARU', name='Kagemaru', race='Fiend', attribute='DARK', theme='Fiend / Sacred Beasts',
         cards=['Raviel, Lord of Phantasms', 'Uria, Lord of Searing Flames', 'Hamon, Lord of Striking Thunder'],
         relic='quiet_library', unlock=('won_as:252', 'Win a run with Chazz Princeton'), fusion=False, fill=['Fiend'],
         own=r'^Uria, Lord|^Hamon, Lord|^Raviel, Lord|Phantasmal Martyrs|Fallen Paradise|Phantom Skyblaster|'
             r'Fires of Doomsday|Giant Germ|Nimble Momonga|Stray Lambs|Scapegoat|Embodiment of Apophis|'
             r'Metal Reflect Slime|Zoma the Spirit|Messenger of Peace|Level Limit - Area B|Gravity Bind|'
             r'Spirit Barrier|Wave-Motion Cannon|Card of Safe Return|Ultimate Offering|Solemn Wishes|'
             r'The Dark Door|Nightmare\'s Steelcage|Mirror Wall|Ojama Trio|Robbin\' Goblin|'
             r'Wall of Revealing Light|Ordeal of a Traveler|A Feather of the Phoenix|Stumbling|Toll\b|'
             r'Spell Absorption|Skull Lair|Bottomless Shifting Sand|Rivalry of Warlords|Pole Position',
         drop=r'^$', extra=[]),
    dict(key='ASTER-PHOENIX', name='Aster Phoenix', race='Warrior', attribute='DARK', theme='Warrior / Destiny',
         cards=['Destiny HERO - Dogma', 'Destiny HERO - Diamond Dude', 'Clock Tower Prison'], relic='comeback_spirit',
         unlock=('won_as:253', 'Win a run with Alexis Rhodes'), fusion=True, fill=['Warrior'],
         own=r'^Destiny HERO|^D - |Clock Tower Prison|Eternal Dread|Destiny Signal|Dark City|Destiny Draw|'
             r'Destiny Mirage|Cyclone Blade|Misfortune|Ring of Magnetism|Guard Penalty|Elemental Recharge|'
             r'Elemental HERO (Phoenix Enforcer|Shining Phoenix Enforcer|Avian|Burstinatrix|Sparkman|Clayman)',
         drop=r'^$', extra=['Reinforcement of the Army', 'The Warrior Returning Alive', 'Marauding Captain']),
    dict(key='SARTORIUS', name='Sartorius', race='Fairy', attribute='LIGHT', theme='Fairy / Fortune',
         cards=['Arcana Force XXI - The World', 'Arcana Force EX - The Dark Ruler', 'Cup of Ace'],
         relic='fortunes_toss', unlock=('won_as:255', 'Win a run with Bastion Misawa'), fusion=False, fill=['Fairy'],
         own=r'^Arcana Force|Light Barrier|Cup of Ace|Reversal of Fate|Second Coin Toss|Selection of Fate|'
             r'Ace of (Sword|Wand)|Tour of Doom|The (Material|Sky|Spiritual) Lord',
         drop=r'^$', extra=[], coin=True),
    dict(key='JESSE-ANDERSON', name='Jesse Anderson', race='Beast', attribute='LIGHT', theme='Crystal / Rainbow',
         cards=['Rainbow Dragon', 'Crystal Beast Sapphire Pegasus', 'Crystal Beast Ruby Carbuncle'],
         relic='crystal_shelf', unlock=('won_as:250', 'Win a run with Jaden Yuki'), fusion=False, fill=['Beast'],
         own=r'^Crystal Beast|^Rainbow Dragon|^Crystal (Beacon|Blessing|Abundance|Promise|Tree|Raigeki|Release|'
             r'Counter|Pair)|Rare Value|Ancient City - Rainbow Ruins|Gem Flash Energy|Triggered Summon|'
             r'Field Barrier|Terraforming|Magna-Slash Dragon|Grave Squirmer|Last Resort|^Rainbow (Path|Gravity|Life)',
         drop=r'^$', extra=[]),
    # Six more GX duelists (user, 2026-12-18), slots 262-267. Each unlocks by winning with an earlier GX duelist.
    dict(key='AMNAEL', name='Amnael', race='Spellcaster', attribute='DARK', theme='Spellcaster / Alchemy',
         cards=['Homunculus the Alchemic Being', 'Card of Sanctity', 'Alchemy Cycle'], relic='philosophers_stone',
         unlock=('won_as:256', 'Win a run with Dr. Crowler'), fusion=False, fill=['Spellcaster', 'Rock'],
         own=r'Homunculus|Alchemy Cycle|Card of Sanctity|Tsukuyomi|Transmigration|Royal Magical Library|'
             r'Dark Factory of Mass Production|^(Golem Sentry|Dummy Golem|Destroyer Golem|Lava Golem|Mine Golem|Goggle Golem)$',
         drop=r'^$', extra=[]),
    dict(key='YUBEL', name='Yubel', race='Fiend', attribute='DARK', theme='Fiend / Super Fusion',
         cards=['Yubel', 'Yubel - Terror Incarnate', 'Super Polymerization'], relic='twisted_love',
         unlock=('won_as:261', 'Win a run with Jesse Anderson'), fusion=True, fill=['Fiend'],
         own=r'^Yubel|Super Polymerization|Spirit Caller|^Evil HERO|Dark Fusion|Ultimate Insect',
         drop=r'^$', extra=[]),
    dict(key='ATTICUS-RHODES', name='Atticus Rhodes', race='Dragon', attribute='DARK', theme='Dragon / Red-Eyes',
         cards=['Red-Eyes Darkness Dragon', 'Red-Eyes Black Dragon', 'Inferno Fire Blast'], relic='darkness_mask',
         unlock=('won_as:257', 'Win a run with Camula'), fusion=True, fill=['Dragon', 'Fiend'],
         own=r'^Red-Eyes|Inferno Fire Blast|Meteor (Black )?Dragon|Metalmorph|Mask of Darkness|Dragon Ice|Ancient Rules|'
             r'Call of Darkness|Allure of Darkness',
         drop=r'^$', extra=[]),
    dict(key='TYRANNO-HASSLEBERRY', name='Tyranno Hassleberry', race='Dinosaur', attribute='EARTH',
         theme='Dinosaur / Evolution', cards=['Ultimate Tyranno', 'Black Tyranno', 'Ultra Evolution Pill'],
         relic='wild_instinct', unlock=('won_as:258', 'Win a run with Kagemaru'), fusion=False, fill=['Dinosaur', 'Beast', 'Reptile'],
         own=r'Tyranno|Gilasaurus|Evolution Pill|^Fossil|Jurassic|Sabersaurus|Babycerasaurus|Destroyersaurus|'
             r'Super-Ancient Dinobeast|Hyper Hammerhead|Megasonic Eye',
         drop=r'^$', extra=[]),
    dict(key='AXEL-BRODIE', name='Axel Brodie', race='Pyro', attribute='FIRE', theme='Pyro / Volcanic',
         cards=['Volcanic Doomfire', 'Volcanic Scattershot', 'Blaze Accelerator'], relic='blaze_cannon',
         unlock=('won_as:259', 'Win a run with Aster Phoenix'), fusion=False, fill=['Pyro', 'Machine', 'Warrior'],
         own=r'^Volcanic|Blaze Accelerator|Blazewing Butterfly|Thestalos|UFO Turtle|Ultimate Baseball Kid',
         drop=r'^$', extra=[]),
    dict(key='TANIA', name='Tania', race='Warrior', attribute='EARTH', theme='Warrior / Amazoness',
         cards=['Amazoness Paladin', 'Amazoness Tiger', 'Amazoness Village'], relic='amazon_pride',
         unlock=('won_as:260', 'Win a run with Sartorius'), fusion=False, fill=['Warrior', 'Beast'],
         own=r'^Amazoness', drop=r'^$',
         extra=['Reinforcement of the Army', 'The Warrior Returning Alive', 'Marauding Captain']),
]


# Second loadout per duelist (user-approved list, 2026-12-18): name, new starting relic, signature cards,
# the card whose art becomes the backdrop, and named cards the starter pack must also hold.
ALTERNATES = {
    'JADEN-YUKI': dict(name='Neo-Spacian', relic='cosmic_contact', background_card='Elemental HERO Neos',
                       cards=['Elemental HERO Neos', 'Neo-Spacian Aqua Dolphin', 'Neo Space'], additions=[]),
    'SYRUS-TRUESDALE': dict(name='Stealth Union', relic='roid_garage', background_card='Super Vehicroid - Stealth Union',
                            cards=['Super Vehicroid - Stealth Union', 'Truckroid', 'Expressroid'], additions=[]),
    'CHAZZ-PRINCETON': dict(name='Catapult Cannon', relic='assembly_line', background_card='VWXYZ-Dragon Catapult Cannon',
                            cards=['XYZ-Dragon Cannon', 'X-Head Cannon', 'Y-Dragon Head', 'Z-Metal Tank'], additions=[]),
    'ALEXIS-RHODES': dict(name='Prima Ballerina', relic='centre_stage', background_card='Cyber Gymnast',
                          cards=['Cyber Prima', 'Cyber Tutu', 'Cyber Gymnast'],
                          additions=['Marauding Captain', 'Command Knight']),
    'ZANE-TRUESDALE': dict(name='Underworld', relic='dark_circuit', background_card='Cyberdark Dragon',
                           cards=['Cyberdark Dragon', 'Cyberdark Horn', 'Cyberdark Edge', 'Cyberdark Keel'], additions=[]),
    'BASTION-MISAWA': dict(name='Magnet Force', relic='formula_board', background_card='Valkyrion the Magna Warrior',
                           cards=['Valkyrion the Magna Warrior', 'Alpha The Magnet Warrior', 'Beta The Magnet Warrior',
                                  'Gamma the Magnet Warrior'],
                           additions=['Magnet Circle LV2', 'Magnetic Mosquito', 'Giant Rat']),
    'DR-CROWLER': dict(name='Gadget Workshop', relic='faculty_tools', background_card='Green Gadget',
                       cards=['Green Gadget', 'Red Gadget', 'Yellow Gadget'], additions=['Gadget Soldier']),
    'CAMULA': dict(name='Undead Court', relic='midnight_toll', background_card='Il Blud',
                   cards=['Zombie Master', 'Il Blud', 'Book of Life'], additions=[]),
    'KAGEMARU': dict(name='Shadow Rider', relic='stolen_youth', background_card='Dark Necrofear',
                     cards=['Dark Necrofear', 'Dark Ruler Ha Des', 'Phantasmal Martyrs'],
                     additions=['Mad Dog of Darkness', 'Lesser Fiend', 'Goblin King']),
    # "Destiny HERO - Plasma" is not in the pool, so this loadout leads with Dreadmaster; Dragoon is in the pack.
    'ASTER-PHOENIX': dict(name="Destiny's End", relic='final_verdict', background_card='Destiny HERO - Dreadmaster',
                          cards=['Destiny HERO - Dreadmaster', 'Destiny HERO - Dasher', 'Destiny HERO - Double Dude'],
                          additions=['Destiny End Dragoon']),
    'SARTORIUS': dict(name='Light of Destruction', relic='blinding_light', background_card='Judgment Dragon',
                      cards=['Judgment Dragon', 'Lumina, Lightsworn Summoner', 'Solar Recharge'],
                      additions=['Lyla, Lightsworn Sorceress', 'Garoth, Lightsworn Warrior', 'Wulf, Lightsworn Beast',
                                 'Celestia, Lightsworn Angel', 'Ryko, Lightsworn Hunter', 'Jain, Lightsworn Paladin',
                                 'Ehren, Lightsworn Monk', 'Aurkus, Lightsworn Druid', 'Gragonith, Lightsworn Dragon',
                                 'Realm of Light']),
    'JESSE-ANDERSON': dict(name='Rainbow Dark', relic='shadow_prism', background_card='Rainbow Dark Dragon',
                           cards=['Rainbow Dark Dragon', 'Crystal Beast Amethyst Cat', 'Crystal Promise'], additions=[]),
    'AMNAEL': dict(name='Golem Workshop', relic='golem_workshop', background_card='Lava Golem',
                   cards=['Golem Sentry', 'Destroyer Golem', 'Lava Golem'], additions=['Dummy Golem']),
    'YUBEL': dict(name='Supreme King', relic='supreme_king', background_card='Evil HERO Dark Gaia',
                  cards=['Evil HERO Dark Gaia', 'Evil HERO Malicious Edge', 'Dark Fusion'],
                  additions=['Evil HERO Inferno Wing', 'Evil HERO Infernal Gainer', 'Evil HERO Lightning Golem']),
    'ATTICUS-RHODES': dict(name='Black Metal', relic='black_meteor', background_card='Red-Eyes Black Metal Dragon',
                           cards=['Red-Eyes Black Metal Dragon', 'Metalmorph', 'Meteor Black Dragon'],
                           additions=['Meteor Dragon']),
    'TYRANNO-HASSLEBERRY': dict(name='Fossil Dig', relic='fossil_bed', background_card='Super-Ancient Dinobeast',
                                cards=['Fossil Dyna Pachycephalo', 'Miracle Jurassic Egg', 'Jurassic World'],
                                additions=['Babycerasaurus', 'Fossil Excavation', 'Super-Ancient Dinobeast']),
    'AXEL-BRODIE': dict(name='Firestorm Monarch', relic='firestorm_crown', background_card='Thestalos the Firestorm Monarch',
                        cards=['Thestalos the Firestorm Monarch', 'UFO Turtle', 'Ultimate Baseball Kid'], additions=[]),
    'TANIA': dict(name='Amazoness Hunt', relic='chain_huntress', background_card='Amazoness Swords Woman',
                  cards=['Amazoness Swords Woman', 'Amazoness Chain Master', 'Amazoness Archers'], additions=[]),
}


def build():
    import campaign as g
    from complete_character_pack_references import complete
    era = json.loads((ROOT / 'data/era-cards.json').read_text(encoding='utf8'))
    packs_path = ROOT / 'data/packs.json'
    packs = json.loads(packs_path.read_text(encoding='utf8'))
    by_name = {c['name']: c for c in era}
    new_ids = {'DRAFT-' + d['key'] for d in DUELISTS}
    packs = [p for p in packs if p['id'] not in new_ids]
    boosters = [p for p in packs if p['id'].startswith(GX_PACK_PREFIX) and not p.get('draft_only')]
    gx_boosters = [p for p in boosters if p.get('date', '') >= GX_ERA_START]

    def is_rare(card):
        """Rare slots are for boss monsters and cards printed above plain Rare."""
        kind = card['data']['type']
        if kind & (TYPE_FUSION | TYPE_RITUAL) or card['name'] in signature_names:
            return True
        if kind & TYPE_MONSTER and card['level'] >= BOSS_LEVEL:
            return True
        return any(label in HIGH_RARITIES for label in printed_rarity(card['id']) or [])

    def printed_rarity(cid):
        for p in boosters:
            labels = p.get('rarities', {}).get(str(cid))
            if labels:
                return labels
        return None

    signature_names = {name for d in DUELISTS for name in d['cards'] + ALTERNATES[d['key']]['cards']}
    roster, rows, variants = [], [], {}
    for offset, d in enumerate(DUELISTS):
        alternate = ALTERNATES[d['key']]
        alternate_names = alternate['cards'] + alternate['additions']
        missing = [n for n in d['cards'] + d['extra'] + alternate_names + [alternate['background_card']] if n not in by_name]
        assert not missing, (d['name'], 'cards not in the pool', missing)
        own = [c for c in era if re.search(d['own'], c['name']) and not re.search(d['drop'], c['name'])]
        if d.get('coin'):
            own += [c for c in era if c not in own and re.search(r'[Tt]oss a coin', c['desc'])]
        named = d['cards'] + d['extra'] + alternate_names + STAPLES + (FUSION_STAPLES if d['fusion'] else [])
        chosen = {c['id']: c for c in own}
        chosen.update({by_name[n]['id']: by_name[n] for n in named if n in by_name})
        # Round the pack out with the strongest low-Level monsters of the duelist's own Types.
        filler = sorted((c for c in era if c['race'] in d['fill'] and c['id'] not in chosen and c['name'] not in FILLER_EXCLUSIONS
                         and c['data']['type'] & TYPE_MONSTER and not c['data']['type'] & (TYPE_FUSION | TYPE_RITUAL)
                         and 0 < c['level'] <= FILLER_LEVEL_CAP),
                        key=lambda c: (-(c['atk'] + c['defense']), c['id']))
        for card in filler:
            if sum(not is_rare(c) for c in chosen.values()) >= MIN_COMMONS:
                break
            chosen[card['id']] = card
        common = [cid for cid, c in chosen.items() if not is_rare(c)]
        rare = [cid for cid, c in chosen.items() if is_rare(c)]
        coverage = sorted(gx_boosters, key=lambda p: -len(set(p['common'] + p['rare']) & {c['id'] for c in own}))
        support = [p['id'] for p in coverage[:SUPPORT_PACK_COUNT]]
        pack_id = 'DRAFT-' + d['key']
        # The second loadout's two extra boosters: the best-fitting GX packs the main loadout does not already open.
        alternate_ids = {by_name[n]['id'] for n in alternate_names}
        spare = sorted((p for p in gx_boosters if p['id'] not in support),
                       key=lambda p: -len(set(p['common'] + p['rare']) & (alternate_ids | {c['id'] for c in own})))
        variants[str(FIRST_ID + offset)] = dict(
            name=alternate['name'], starting_relic=alternate['relic'],
            supporting_packs=[p['id'] for p in spare[:SUPPORT_PACK_COUNT]], cards=alternate['cards'],
            pack_additions=alternate['additions'], background_card=alternate['background_card'],
            background=f'character-backgrounds/variant-{FIRST_ID + offset}.jpg')
        rows.append(dict(id=pack_id, name=d['name'], region='CUSTOM', code=d['key'], draft_only=True,
                         reward_pack=support[0], size=PACK_SIZE, image='', common=common, rare=rare))
        roster.append(dict(id=FIRST_ID + offset, name=d['name'], pack=pack_id,
                           sprite='duelist-gx-' + d['key'].lower() + '.png', race=d['race'], attribute=d['attribute'],
                           theme=d['theme'], cards=d['cards'], type=2, bonus=BONUS, color=COLOR,
                           starting_relic=d['relic'], starting_packs=[pack_id, pack_id] + support,
                           background=f'character-backgrounds/{FIRST_ID + offset}.jpg'))

    # Every card a pack's cards mention by name must be in that pack too (existing project rule).
    scratch = packs + rows
    g_known = {c['id'] for c in g.CARDS}
    for row in rows:
        unknown = [cid for cid in row['common'] + row['rare'] if cid not in g_known]
        assert not unknown, (row['name'], 'cards the game does not know', unknown[:5])
    complete(scratch)
    for row in rows:
        row['rarities'] = {str(cid): labels for cid in row['common'] + row['rare']
                           if (labels := printed_rarity(cid))}
        row['rare_display'] = [cid for cid in row['rare']
                               if row['rarities'].get(str(cid), ['Rare']) != ['Common']]
        print(f"{row['name']:<18} common {len(row['common']):>3} rare {len(row['rare']):>3}  reward {row['reward_pack']}")
    packs_path.write_text(json.dumps(packs + rows, indent=2) + '\n', encoding='utf8')
    (ROOT / 'data/gx-characters.json').write_text(json.dumps(dict(
        _notes='GX era duelists (2026-12-18). IDs are permanent save slots and must never be reused or reordered.',
        characters=roster), indent=2) + '\n', encoding='utf8')

    # Plain name tiles stand in for portraits and pack art until real pictures exist; backdrops are card crops
    # made by tools/generate_art_crops.py.
    from add_gx_era import labelled_tile
    for character in roster:
        labelled_tile(ROOT / 'assets' / character['sprite'], PORTRAIT_SIZE, character['name'])
        labelled_tile(ROOT / 'assets/packs' / f"{character['pack']}.jpg", PACK_ART_SIZE, character['name'], 'STARTER')

    variants_path = ROOT / 'data/character-variants.json'
    variant_data = json.loads(variants_path.read_text(encoding='utf8'))
    variant_data['variants'].update(variants)
    variants_path.write_text(json.dumps(variant_data, indent=VARIANTS_INDENT, ensure_ascii=False) + '\n', encoding='utf8')

    progress_path = ROOT / 'data/character-progression.json'
    progress = json.loads(progress_path.read_text(encoding='utf8'))
    for offset, d in enumerate(DUELISTS):
        # No unlock rule means the duelist is playable from the start (user, 2026-12-18: Jaden), the same
        # "runs, target 0" rule mods use for their always-available duelists (mod_hooks.py).
        metric, description = d['unlock'] or ('runs', 'Available from the beginning')
        target = 1 if d['unlock'] else 0
        progress['unlocks'][str(FIRST_ID + offset)] = dict(metric=metric, target=target, description=description)
    progress_path.write_text(json.dumps(progress, indent=1), encoding='utf8')
    return roster


# Opponent decks (user, 2026-12-18: "all stages all 18"). Every GX duelist can be met in duels 1-9 (Tiers 1-3) and in
# later loops (Tier 4). The decks are drawn from the duelist's own starter pack and grow stronger each tier.
DECK_SIZE = 40
OPPONENT_FILES_INDENT = 2
OPPONENT_DECK_SOURCE = "Built from the duelist's GX starter pack (user, 2026-12-18)"
# How strong each tier is: copies of the signature cards and of the best own monsters, how many staples and
# big (Level 5+) monsters, how many Fusion monsters in the Extra Deck, and whether rare cards may be used.
TIER_RECIPES = {
    1: dict(signature=1, own=1, staples=3, big=2, fusions=3, monsters=22, rares=False),
    2: dict(signature=2, own=2, staples=6, big=3, fusions=6, monsters=21, rares=True),
    3: dict(signature=3, own=2, staples=10, big=4, fusions=10, monsters=20, rares=True),
    4: dict(signature=3, own=3, staples=16, big=4, fusions=15, monsters=19, rares=True),
}
# Staples in the order lower tiers get them: the gentle ones first, the strongest last.
STAPLE_ORDER = ['Trap Hole', 'Fissure', 'Waboku', 'Sangan', 'Dust Tornado', 'Mystical Space Typhoon',
                'Swords of Revealing Light', 'Monster Reborn', 'Pot of Greed', 'Mirror Force', 'Book of Moon',
                'Call of the Haunted', 'Heavy Storm', 'Graceful Charity', 'Premature Burial', 'Magic Cylinder',
                'Tribute to the Doomed', 'Soul Exchange', 'Card Destruction', 'Dark Hole']
TYPE_SPELL = 0x2


def deck_slug(key):
    return 'gx-' + key.lower()


def opponent_deck(d, pack, cards, limits, tier):
    """One 40-card Main Deck plus Extra Deck for duelist d at the given tier, from its starter pack's cards."""
    recipe = TIER_RECIPES[tier]
    by_name = {}
    for cid in pack['common'] + (pack['rare'] if recipe['rares'] else []):
        card = cards.get(cid)
        if card: by_name.setdefault(card['name'], card)
    for name in d['cards'] + d['extra']:  # signature cards are always allowed, even rare ones at Tier 1
        for cid in pack['common'] + pack['rare']:
            if cards.get(cid, {}).get('name') == name: by_name.setdefault(name, cards[cid])
    main, extra = [], []
    def room(name):
        return min(3, limits.get(name, 3)) - main.count(name) - extra.count(name)
    def add(name, copies):
        if name not in by_name: return
        for _ in range(max(0, min(copies, room(name), DECK_SIZE - len(main)))): main.append(name)
    def kind(card): return card['data']['type']
    def is_monster(card): return bool(kind(card) & TYPE_MONSTER)
    def is_fusion(card): return bool(kind(card) & TYPE_FUSION)
    def is_ritual_monster(card): return is_monster(card) and bool(kind(card) & TYPE_RITUAL)
    def is_ritual_spell(card): return kind(card) & TYPE_SPELL and bool(kind(card) & TYPE_RITUAL)
    def level(card): return card['data'].get('level', 0) & 0xff
    def own(card): return card['name'] in d['cards'] + d['extra'] or (re.search(d['own'], card['name']) and not re.search(d['drop'], card['name']))
    pool = [c for c in by_name.values() if not is_fusion(c)]
    # Ritual monsters come only with a Ritual Spell to summon them.
    if not any(is_ritual_spell(c) for c in pool): pool = [c for c in pool if not is_ritual_monster(c)]
    strength = lambda c: (-bool(own(c)), -(c['data'].get('attack') or 0), c['name'])

    for name in d['cards']:
        card = by_name.get(name)
        if card and not is_fusion(card): add(name, recipe['signature'])
    if d['fusion']:
        # Fusion duelists always get Polymerization, even when their starter pack lacks it.
        by_name.setdefault('Polymerization', next(c for c in cards.values() if c['name'] == 'Polymerization'))
        add('Polymerization', recipe['signature'])
    for name in STAPLE_ORDER[:recipe['staples']]:
        if name in by_name: add(name, 1)
    monsters = lambda: sum(is_monster(by_name[n]) for n in main)
    big = lambda: sum(is_monster(by_name[n]) and level(by_name[n]) > FILLER_LEVEL_CAP for n in main)
    small = sorted((c for c in pool if is_monster(c) and level(c) <= FILLER_LEVEL_CAP), key=strength)
    large = sorted((c for c in pool if is_monster(c) and level(c) > FILLER_LEVEL_CAP and own(c)), key=strength)
    for card in large:
        if big() >= recipe['big'] or monsters() >= recipe['monsters']: break
        add(card['name'], 1)
    for copies in (recipe['own'], 1):
        for card in small:
            if monsters() >= recipe['monsters']: break
            if own(card) or copies == 1:
                add(card['name'], copies - main.count(card['name']))
    # Own Spells and Traps next (rarer first at higher tiers), then anything left to reach 40.
    support = sorted((c for c in pool if not is_monster(c) and own(c)), key=lambda c: c['name'])
    for card in support: add(card['name'], 2 if tier >= 3 else 1)
    rest = sorted((c for c in pool if not is_monster(c)), key=lambda c: c['name']) + small
    for card in rest:
        if len(main) >= DECK_SIZE: break
        add(card['name'], 1)
    for card in small + rest:
        if len(main) >= DECK_SIZE: break
        add(card['name'], 2)
    if d['fusion'] or any(is_fusion(c) for c in by_name.values() if own(c)):
        fusions = sorted((c for c in by_name.values() if is_fusion(c) and own(c)), key=lambda c: (c['name'] not in d['cards'], c['name']))
        for card in fusions[:recipe['fusions']]:
            if room(card['name']) > 0: extra.append(card['name'])
    assert len(main) == DECK_SIZE, (d['key'], tier, len(main))
    ids = {name: card['id'] for name, card in by_name.items()}
    return [ids[n] for n in main], [ids[n] for n in extra]


def write_opponent_decks():
    """Writes four decks per GX duelist to data/decks and lists them as opponents (Tiers 1-3 and the loop Tier 4)."""
    cards = {c['id']: c for c in json.loads((ROOT / 'data/era-cards.json').read_text(encoding='utf8'))}
    packs = {p['id']: p for p in json.loads((ROOT / 'data/packs.json').read_text(encoding='utf8'))}
    limits = json.loads((ROOT / 'data/collector-banlist.json').read_text(encoding='utf8'))['names']
    fixed_path, tier4_path = ROOT / 'data/fixed-opponents.json', ROOT / 'data/tier4-decks.json'
    fixed, tier4 = json.loads(fixed_path.read_text(encoding='utf8')), json.loads(tier4_path.read_text(encoding='utf8'))
    for offset, d in enumerate(DUELISTS):
        cid = FIRST_ID + offset
        rows = []
        for tier in TIER_RECIPES:
            main, extra = opponent_deck(d, packs['DRAFT-' + d['key']], cards, limits, tier)
            name = f"{deck_slug(d['key'])}-tier-{tier}"
            body = ['# ' + OPPONENT_DECK_SOURCE, '#main', *map(str, main), '#extra', *map(str, extra), '!side']
            (ROOT / 'data/decks' / f'{name}.ydk').write_text('\n'.join(body) + '\n', encoding='utf8')
            if tier < 4: rows.append(dict(character=cid, name=d['name'], tier=tier, deck=name, source=OPPONENT_DECK_SOURCE, fixed=True))
            else: tier4[str(cid)] = dict(character=cid, title=d['name'], tier=4, deck=name, name=d['name'], source=OPPONENT_DECK_SOURCE)
        fixed['opponents'][str(cid)] = rows
    fixed_path.write_text(json.dumps(fixed, indent=OPPONENT_FILES_INDENT, ensure_ascii=False) + '\n', encoding='utf8')
    tier4_path.write_text(json.dumps(tier4, indent=OPPONENT_FILES_INDENT, ensure_ascii=False) + '\n', encoding='utf8')


if __name__ == '__main__':
    if '--opponent-decks' in sys.argv: write_opponent_decks(); print('opponent decks', len(DUELISTS) * len(TIER_RECIPES))
    else: print('duelists', len(build()))
