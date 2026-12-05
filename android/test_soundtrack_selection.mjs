import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {availableSoundtrack, soundtrackPlaylist} from './web/music-config.js';

const memories = 'forbidden-memories';
const roses = 'duelists-of-the-roses';
const tracks = [
 {id:'current-duel'},
 {id:'memories-duel', pack:memories, scenes:['duel']},
 {id:'memories-title', pack:memories, scenes:['title']},
 {id:'roses-duel', pack:roses, scenes:['duel']},
 {id:'roses-boss', pack:roses, scenes:['boss']},
];

assert.equal(availableSoundtrack('default', []), true);
assert.equal(availableSoundtrack(memories, []), false);
assert.equal(availableSoundtrack(roses, []), false);
assert.equal(availableSoundtrack(memories, tracks), true);
assert.equal(availableSoundtrack(roses, tracks), true);
assert.equal(availableSoundtrack('unknown', tracks), false);
assert.equal(soundtrackPlaylist('default', 'duel', tracks), null);
assert.deepEqual(soundtrackPlaylist(memories, 'title', tracks), ['memories-title']);
assert.deepEqual(soundtrackPlaylist(memories, 'boss', tracks), ['memories-duel']);
assert.deepEqual(soundtrackPlaylist(roses, 'boss', tracks), ['roses-boss']);
assert.deepEqual(soundtrackPlaylist(roses, 'duel', tracks), ['roses-duel']);
assert.equal(soundtrackPlaylist(roses, 'title', tracks), null);
assert.equal(soundtrackPlaylist(roses, 'current-duel', tracks), null);

const cwd = fileURLToPath(new URL('../', import.meta.url));
const saved = execFileSync('python3', ['-B', '-c', `
import json
import tempfile
from pathlib import Path
import storage

with tempfile.TemporaryDirectory() as folder:
    storage.ROOT = Path(folder)
    selections = [storage.settings()['soundtrack']]
    for value in ('forbidden-memories', 'duelists-of-the-roses', 'unknown', [], 'default'):
        storage.write(storage.ROOT / 'settings.json', {'soundtrack': value})
        selections.append(storage.settings()['soundtrack'])
    print(json.dumps(selections))
`], {cwd, encoding:'utf8'});
assert.deepEqual(JSON.parse(saved), ['default', memories, roses, 'default', 'default', 'default']);
console.log('PASS soundtrack availability, scene selection and saved preferences');
