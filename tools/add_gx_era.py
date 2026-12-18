"""Extends the card pool through the GX era (user, 2026-12-18): the thirteen main boosters from The Lost Millennium to
Light of Destruction, including the Elemental HERO and Vehicroid cards that the 2005 expansion left out.

Card data and English text come from runtime/expansions/cards.cdb (the engine's own database). Pack lists, rarities
and release dates come from YGOJSON (dependencies/ygojson). No pictures are added: new packs carry no pack image and
new cards have no bundled art file.

Usage: python tools/add_gx_era.py          adds the cards and packs
       python tools/add_gx_era.py --art    fetches missing card pictures and makes plain pack tiles (user choice, 2026-12-18)
Never overwrites an existing card, pack or picture; re-running changes nothing.
"""
import json, runpy, sqlite3, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
runpy.run_path(str(ROOT / 'tools/safe_write.py'))['install']()
from add_nov23_toon_cards import ATTRIBUTES, RACES, spell_race

GX_CUTOFF = '2008-03-31'
GX_PACKS = ('The Lost Millennium', 'Cybernetic Revolution', 'Elemental Energy', 'Shadow of Infinity', 'Enemy of Justice',
            'Power of the Duelist', 'Cyberdark Impact', 'Strike of Neos', 'Force of the Breaker', 'Tactical Evolution',
            "Gladiator's Assault", 'Phantom Darkness', 'Light of Destruction')
ENGLISH_LOCALES = ('na', 'en')
PACK_SIZE = 9
ALT_ART_ID_GAP = 20
RARITY_LABELS = {'common': 'Common', 'shortprint': 'Common', 'supershortprint': 'Common', 'normal': 'Common', 'rare': 'Rare',
                 'super': 'Super Rare', 'ultra': 'Ultra Rare', 'secret': 'Secret Rare', 'ultimate': 'Ultimate Rare',
                 'parallel': 'Parallel Rare'}
TYPE_MONSTER, TYPE_EFFECT, TYPE_FUSION, TYPE_RITUAL, TYPE_SPIRIT, TYPE_UNION = 0x1, 0x20, 0x40, 0x80, 0x200, 0x400
TYPE_TOKEN, TYPE_FLIP, TYPE_TOON = 0x4000, 0x200000, 0x400000
EXTRA_RACES = {1048576: 'Psychic', 2097152: 'Divine-Beast'}


def kind(typ):
    """The pool's own type label for a card, matching the labels already in era-cards.json."""
    if not typ & TYPE_MONSTER:
        return 'Spell Card' if typ & 2 else 'Trap Card'
    if typ & TYPE_FUSION:
        return 'Fusion Monster'
    if typ & TYPE_RITUAL:
        return 'Ritual Effect Monster' if typ & TYPE_EFFECT else 'Ritual Monster'
    for bit, label in ((TYPE_SPIRIT, 'Spirit Monster'), (TYPE_UNION, 'Union Effect Monster'), (TYPE_TOON, 'Toon Monster'),
                       (TYPE_FLIP, 'Flip Effect Monster'), (TYPE_EFFECT, 'Effect Monster')):
        if typ & bit:
            return label
    return 'Normal Monster'


def card_row(db, cid, date):
    """One pool entry built from the engine database, or None when the engine does not know the card."""
    data = db.execute('select * from datas where id=?', (cid,)).fetchone()
    txt = db.execute('select * from texts where id=?', (cid,)).fetchone()
    if not data or not txt:
        return None
    _, _, alias, setcode, typ, atk, defense, level, race, attr, _ = data
    if typ & TYPE_TOKEN:
        return None
    monster = typ & TYPE_MONSTER
    return dict(id=cid, name=txt[1], desc=txt[2].replace('\r\n', '\n'), type=kind(typ),
                race={**RACES, **EXTRA_RACES}.get(race, 'Normal') if monster else spell_race(typ),
                attribute=ATTRIBUTES.get(attr, ''), level=level & 255, atk=atk if monster else 0,
                defense=defense if monster else 0, date=date, sets=[],
                image=f'https://images.ygoprodeck.com/images/cards/{cid}.jpg',
                data=dict(code=cid, alias=alias, setcodes=[(setcode >> n) & 65535 for n in (0, 16, 32, 48) if (setcode >> n) & 65535],
                          type=typ, level=level & 255, attribute=attr, race=str(race), attack=atk if monster else 0,
                          defense=defense if monster else 0, lscale=0, rscale=0, link_marker=0),
                strings=[s or '' for s in txt[3:19]])


def canonical_id(db, password, aliases):
    """The one id the pool uses for a card: alternate-art printings resolve to their original."""
    cid = int(aliases.get(str(password), password))
    row = db.execute('select alias from datas where id=?', (cid,)).fetchone()
    if row and row[0] and abs(row[0] - cid) < ALT_ART_ID_GAP:
        return row[0]
    return cid


def main():
    db = sqlite3.connect(ROOT / 'runtime/expansions/cards.cdb')
    raw = {c['id']: c for c in json.loads((ROOT / 'dependencies/ygojson/cards.json').read_text(encoding='utf8'))}
    sets = json.loads((ROOT / 'dependencies/ygojson/sets.json').read_text(encoding='utf8'))
    era_path, packs_path, config_path = ROOT / 'data/era-cards.json', ROOT / 'data/packs.json', ROOT / 'data/content-era.json'
    aliases_path = ROOT / 'data/card-aliases.json'
    era = json.loads(era_path.read_text(encoding='utf8'))
    packs = json.loads(packs_path.read_text(encoding='utf8'))
    aliases = json.loads(aliases_path.read_text(encoding='utf8'))
    have, have_packs = {c['id'] for c in era}, {p['id'] for p in packs}
    skipped = []
    for name in GX_PACKS:
        source = next(s for s in sets if s['name'].get('en') == name and any(l in s.get('locales', {}) for l in ENGLISH_LOCALES))
        locales = source['locales']
        english = next(locales[l] for l in ENGLISH_LOCALES if l in locales)
        code = english.get('prefix', '').split('-')[0]
        date = next((locales[l]['date'] for l in (*ENGLISH_LOCALES, 'jp') if locales.get(l, {}).get('date')), '')
        assert code and date and date <= GX_CUTOFF, (name, code, date)
        common, rare, rarities = set(), set(), {}
        for content in source['contents']:
            if not set(content.get('locales', [])) & set(ENGLISH_LOCALES):
                continue
            for printing in content['cards']:
                password = next((p for p in raw[printing['card']].get('passwords', []) if p.isdigit()), None)
                if password is None:
                    continue
                cid = canonical_id(db, password, aliases)
                if cid not in have:
                    row = card_row(db, cid, date)
                    if row is None:
                        skipped.append((code, password))
                        continue
                    era.append(row)
                    have.add(cid)
                rarity = printing.get('rarity') or 'common'
                label = RARITY_LABELS.get(rarity, rarity.replace('_', ' ').title())
                rarities.setdefault(str(cid), set()).add(label)
                (common if label == 'Common' else rare).add(cid)
        rare -= common
        assert common and rare, (name, len(common), len(rare))
        pack_id = 'EN-' + code
        if pack_id not in have_packs:
            ids = sorted(common | rare)
            packs.append(dict(id=pack_id, name=name, region='EN', code=code, date=date, image='', common=sorted(common),
                              rare=sorted(rare), size=PACK_SIZE,
                              rarities={str(cid): sorted(rarities[str(cid)]) for cid in ids},
                              rare_display=[cid for cid in ids if any('Rare' in label for label in rarities[str(cid)])],
                              rarity_source='Original North American TCG set printing; YGOJSON', source_set=source['id']))
            have_packs.add(pack_id)
        print('pack', pack_id, name, date, len(common), 'common', len(rare), 'rare')
    config = json.loads(config_path.read_text(encoding='utf8'))
    config.update(cutoff=GX_CUTOFF, excluded_archetypes=[], excluded_card_ids=[],
                  excluded_pack_ids=[pid for pid in config.get('excluded_pack_ids', []) if pid not in have_packs],
                  notes=config['notes'].split(' GX era added')[0] + ' GX era added 2026-12-18 (tools/add_gx_era.py): thirteen TCG boosters through Light of Destruction.')
    era_path.write_text(json.dumps(era, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    packs_path.write_text(json.dumps(packs, indent=2) + '\n', encoding='utf8')
    config_path.write_text(json.dumps(config, indent=2) + '\n', encoding='utf8')
    print('pool', len(era), 'cards;', len(packs), 'packs; skipped', skipped)
    # The themed packs promise every card of their families, so new family members join them (existing project rule).
    sys.path.insert(0, str(ROOT))
    from complete_custom_pack_references import complete
    packs = json.loads(packs_path.read_text(encoding='utf8'))
    additions = complete(packs)
    packs_path.write_text(json.dumps(packs, indent=2) + '\n', encoding='utf8')
    print('themed packs gained', [(row['pack'], row['card']) for row in additions])


CARD_ART_SIZE = (610, 889)
PACK_ART_SIZE = (496, 880)
JPEG_QUALITY = 85
DOWNLOAD_WORKERS = 4
DOWNLOAD_TIMEOUT_SECONDS = 60
PACK_TILE_BACKGROUND, PACK_TILE_BORDER, PACK_TILE_TEXT = (24, 28, 44), (196, 164, 92), (240, 232, 210)
PACK_TILE_FONT = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'


def fetch_card_art(card):
    """Saves one card picture at the size the bundled pictures use. Returns the id on failure, else None."""
    import io, urllib.request
    from PIL import Image
    target = ROOT / 'assets/cards' / f"{card['id']}.jpg"
    if target.exists():
        return None
    try:
        request = urllib.request.Request(card['image'], headers={'User-Agent': 'ygo-rogue-duelist/add_gx_era'})
        with urllib.request.urlopen(request, timeout=DOWNLOAD_TIMEOUT_SECONDS) as response:
            picture = Image.open(io.BytesIO(response.read())).convert('RGB').resize(CARD_ART_SIZE, Image.Resampling.LANCZOS)
        temporary = target.with_suffix('.download-tmp')
        picture.save(temporary, format='JPEG', quality=JPEG_QUALITY, optimize=True)
        temporary.replace(target)
        return None
    except Exception as error:
        print('failed', card['id'], card['name'], error)
        return card['id']


TILE_BORDER_INSET, TILE_BORDER_WIDTH, TILE_WRAP_CHARS = 14, 6, 13
TILE_TITLE_RATIO, TILE_CAPTION_RATIO, TILE_CAPTION_GAP_RATIO = 0.109, 0.081, 0.102


def labelled_tile(target, size, title, caption=''):
    """A plain labelled tile: a stand-in picture the user can replace with their own art later."""
    from PIL import Image, ImageDraw, ImageFont
    import textwrap
    if target.exists():
        return
    width, height = size
    tile = Image.new('RGB', size, PACK_TILE_BACKGROUND)
    draw = ImageDraw.Draw(tile)
    draw.rectangle((TILE_BORDER_INSET, TILE_BORDER_INSET, width - TILE_BORDER_INSET - 1, height - TILE_BORDER_INSET - 1),
                   outline=PACK_TILE_BORDER, width=TILE_BORDER_WIDTH)
    title_font = ImageFont.truetype(PACK_TILE_FONT, round(width * TILE_TITLE_RATIO))
    caption_font = ImageFont.truetype(PACK_TILE_FONT, round(width * TILE_CAPTION_RATIO))
    draw.multiline_text((width / 2, height / 2), textwrap.fill(title, TILE_WRAP_CHARS), font=title_font,
                        fill=PACK_TILE_TEXT, anchor='mm', align='center', spacing=TILE_BORDER_INSET)
    if caption:
        draw.text((width / 2, height - height * TILE_CAPTION_GAP_RATIO), caption, font=caption_font,
                  fill=PACK_TILE_BORDER, anchor='mm')
    if target.suffix == '.png':
        tile.save(target, format='PNG', optimize=True)
    else:
        tile.save(target, format='JPEG', quality=JPEG_QUALITY, optimize=True)


def pack_tile(pack):
    """Stands in for booster art, which is not bundled for the GX packs."""
    labelled_tile(ROOT / 'assets/packs' / f"{pack['id']}.jpg", PACK_ART_SIZE, pack['name'], pack['code'])


def art():
    from concurrent.futures import ThreadPoolExecutor
    era = json.loads((ROOT / 'data/era-cards.json').read_text(encoding='utf8'))
    packs = json.loads((ROOT / 'data/packs.json').read_text(encoding='utf8'))
    with ThreadPoolExecutor(DOWNLOAD_WORKERS) as pool:
        tokens = json.loads((ROOT / 'data/tokens.json').read_text(encoding='utf8'))
        wanted = {card['id']: card for card in [*era, *(t for t in tokens if t['image'].startswith('http'))]}
        failed = [cid for cid in pool.map(fetch_card_art, wanted.values()) if cid]
    for pack in packs:
        if pack['name'] in GX_PACKS and pack['id'].startswith('EN-'):
            pack_tile(pack)
    print('card pictures missing:', failed)


if __name__ == '__main__':
    art() if '--art' in sys.argv else main()
