import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import serve_android


class PrivateSoundtrackTest(unittest.TestCase):
 def test_preview_reads_private_tracks_after_rebuild(self):
  track = {'id': 'forbidden-memories-title', 'pack': 'forbidden-memories', 'scenes': ['title']}
  with TemporaryDirectory() as folder:
   root = Path(folder)
   private = root / 'private'
   private.mkdir()
   (private / 'tracks.json').write_text(json.dumps([track]), encoding='utf8')
   audio = private / f"{track['id']}.m4a"
   audio.write_bytes(b'private audio')
   with patch.object(serve_android, 'PRIVATE_MUSIC', private):
    for name in ('first-preview', 'rebuilt-preview'):
     web = root / name
     web.mkdir()
     content_file = web / 'content.json'
     shipped = {'soundtrack': [{'id': 'default-title'}]}
     content_file.write_text(json.dumps(shipped), encoding='utf8')
     with patch.object(serve_android, 'WEB', web):
      handler = object.__new__(serve_android.DevHandler)
      handler.dev_response = lambda body, content_type: (body, content_type)
      handler.path = '/content.json'
      body, _ = handler.send_head()
      self.assertEqual(json.loads(body)['soundtrack'], [*shipped['soundtrack'], track])
      self.assertEqual(json.loads(content_file.read_text(encoding='utf8')), shipped)
      handler.path = f"/assets/music/{track['id']}.m4a"
      self.assertEqual(handler.send_head(), (b'private audio', 'audio/mp4'))
    audio.unlink()
    self.assertEqual(serve_android.private_soundtrack(), [])


if __name__ == '__main__':
 unittest.main()
