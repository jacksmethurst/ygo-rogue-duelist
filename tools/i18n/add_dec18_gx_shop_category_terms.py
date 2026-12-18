"""GX shop boosts (user, 2026-12-18): the five new archetype category labels in every built-in language, using the
official card-game names for each archetype. Never overwrites an existing translation."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
TERMS = {
 'Elemental HERO cards': {'de': '„Elementar-HELD“-Karten', 'es': 'Cartas "HÉROE Elemental"', 'fr': 'Cartes HÉROS Élémentaire',
  'it': 'Carte EROE Elementale', 'ja': '「E・HERO」カード', 'ko': '「엘리멘틀 히어로」 카드', 'pt': 'Cards HERÓI do Elemento',
  'zh': '「元素英雄」卡', 'zh-tw': '「元素英雄」卡', 'ar': 'بطاقات البطل العنصري', 'tr': 'Elemental HERO kartları'},
 'Destiny HERO cards': {'de': '„Bestimmungs-HELD“-Karten', 'es': 'Cartas "HÉROE del Destino"', 'fr': 'Cartes HÉROS de la Destinée',
  'it': 'Carte EROE Destino', 'ja': '「D-HERO」カード', 'ko': '「데스티니 히어로」 카드', 'pt': 'Cards HERÓI do Destino',
  'zh': '「命运英雄」卡', 'zh-tw': '「命運英雄」卡', 'ar': 'بطاقات بطل القدر', 'tr': 'Destiny HERO kartları'},
 'Cyber Dragon cards': {'de': '„Cyber-Drache“-Karten', 'es': 'Cartas "Ciber Dragón"', 'fr': 'Cartes Cyber Dragon',
  'it': 'Carte Cyber Drago', 'ja': '「サイバー・ドラゴン」カード', 'ko': '「사이버 드래곤」 카드', 'pt': 'Cards Ciberdragão',
  'zh': '「电子龙」卡', 'zh-tw': '「電子龍」卡', 'ar': 'بطاقات التنين الإلكتروني', 'tr': 'Cyber Dragon kartları'},
 'Crystal Beast cards': {'de': '„Kristallungeheuer“-Karten', 'es': 'Cartas "Bestia de Cristal"', 'fr': 'Cartes Bête Cristalline',
  'it': 'Carte Bestia di Cristallo', 'ja': '「宝玉獣」カード', 'ko': '「보옥수」 카드', 'pt': 'Cards Besta de Cristal',
  'zh': '「宝玉兽」卡', 'zh-tw': '「寶玉獸」卡', 'ar': 'بطاقات الوحش الكريستالي', 'tr': 'Crystal Beast kartları'},
 'Gladiator Beast cards': {'de': '„Gladiatorungeheuer“-Karten', 'es': 'Cartas "Bestia Gladiador"', 'fr': 'Cartes Bête Gladiateur',
  'it': 'Carte Bestia Gladiatore', 'ja': '「剣闘獣」カード', 'ko': '「검투수」 카드', 'pt': 'Cards Besta Gladiadora',
  'zh': '「剑斗兽」卡', 'zh-tw': '「劍鬥獸」卡', 'ar': 'بطاقات الوحش المجالد', 'tr': 'Gladiator Beast kartları'},
}
LANGS = ('de', 'es', 'fr', 'it', 'ja', 'ko', 'pt', 'zh', 'zh-tw', 'ar', 'tr')
def main():
    for lang in LANGS:
        path = ROOT / f'data/i18n/ui/{lang}.json'
        table = json.loads(path.read_text(encoding='utf-8-sig'))
        for key, text in TERMS.items(): table.setdefault(key, text[lang])
        path.write_text(json.dumps(table, ensure_ascii=False, indent=1) + '\n', encoding='utf8', newline='\n')
    path = ROOT / 'data/i18n/catalog.json'
    catalog = json.loads(path.read_text(encoding='utf-8-sig'))
    known = {r.get('en') for r in catalog}
    catalog += [{'group': 'python', 'en': k, 'kind': 'exact', 'ctx': 'shop_rewards.py'} for k in TERMS if k not in known]
    path.write_text(json.dumps(catalog, ensure_ascii=False, indent=1) + '\n', encoding='utf8', newline='\n')
if __name__ == '__main__':
    main()
