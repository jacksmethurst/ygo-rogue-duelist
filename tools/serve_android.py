from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from urllib.parse import urlsplit
import json
import os
import re
import sys

TOOLS = Path(__file__).resolve().parent
WEB = TOOLS.parent / 'android/web'
STYLE_VERSION_PATH = '/__dev/styles'
MUSIC_URL = '/assets/music/'
PRIVATE_TRACK_ID = re.compile(r'(?:forbidden-memories|duelists-of-the-roses)-[a-z0-9-]+')
USER_DATA = Path.home() / 'Library/Application Support' if sys.platform == 'darwin' else Path(
 os.environ.get('XDG_DATA_HOME') or Path.home() / '.local/share')
PRIVATE_MUSIC = USER_DATA / 'Rogue Duelist' / 'private-soundtracks'
SimpleHTTPRequestHandler.extensions_map.update({'.js':'text/javascript','.mjs':'text/javascript','.wasm':'application/wasm','.json':'application/json'})


def style_version():
 entries = []
 for path in sorted(WEB.glob('*.css')):
  try:
   entries.append((path.name, path.stat().st_mtime_ns))
  except FileNotFoundError:
   continue  # An editor may be replacing the file during this check.
 return sha256(repr(entries).encode()).hexdigest()


def private_soundtrack():
 try:
  tracks = json.loads((PRIVATE_MUSIC / 'tracks.json').read_text(encoding='utf8'))
 except FileNotFoundError:
  return []
 except (OSError, ValueError) as error:
  print(f'Could not read private soundtracks: {error}', file=sys.stderr)
  return []
 if not isinstance(tracks, list):
  print('Private soundtrack track list must be an array.', file=sys.stderr)
  return []
 return [track for track in tracks if isinstance(track, dict) and isinstance(track.get('id'), str)
         and PRIVATE_TRACK_ID.fullmatch(track['id']) and (PRIVATE_MUSIC / f"{track['id']}.m4a").is_file()]


class DevHandler(SimpleHTTPRequestHandler):
 def send_head(self):
  path = urlsplit(self.path).path
  if path == STYLE_VERSION_PATH:
   return self.dev_response(style_version().encode(), 'text/plain')
  if path == '/__dev/styles.js':
   return self.dev_response((TOOLS / 'dev-styles.js').read_bytes(), 'text/javascript')
  if path == '/content.json':
   tracks = private_soundtrack()
   if tracks and (WEB / 'content.json').is_file():
    content = json.loads((WEB / 'content.json').read_text(encoding='utf8'))
    shipped = content.get('soundtrack', [])
    shipped_ids = {track['id'] for track in shipped}
    content['soundtrack'] = [*shipped, *(track for track in tracks if track['id'] not in shipped_ids)]
    return self.dev_response(json.dumps(content, ensure_ascii=False).encode(), 'application/json')
  if path.startswith(MUSIC_URL) and path.endswith('.m4a'):
   track_id = path[len(MUSIC_URL):-len('.m4a')]
   if PRIVATE_TRACK_ID.fullmatch(track_id) and not (WEB / path[1:]).is_file():
    try:
     audio = (PRIVATE_MUSIC / f'{track_id}.m4a').read_bytes()
    except FileNotFoundError:
     return super().send_head()
    return self.dev_response(audio, 'audio/mp4')
  if path in ('/', '/index.html'):
   page = (WEB / 'index.html').read_bytes()
   script = f'<script defer src="/__dev/styles.js" data-version="{style_version()}"></script>'.encode()
   return self.dev_response(page.replace(b'</head>', script + b'</head>', 1), 'text/html; charset=utf-8')
  return super().send_head()

 def dev_response(self, body, content_type):
  self.send_response(200)
  self.send_header('Content-Type', content_type)
  self.send_header('Content-Length', str(len(body)))
  self.send_header('Cache-Control', 'no-store')
  self.end_headers()
  return BytesIO(body)

 def log_request(self, code='-', size='-'):
  if urlsplit(self.path).path != STYLE_VERSION_PATH or code != 200:
   super().log_request(code, size)


def serve(handler,default):
 """Serve on $PORT, else the default port, moving to the next free one so parallel sessions don't collide."""
 import os,socket
 wanted=os.environ.get('PORT')
 for port in ([int(wanted)] if wanted else range(default,default+20)):
  try:server=ThreadingHTTPServer(('127.0.0.1',port),handler)
  except OSError:continue
  print(f'Serving on http://127.0.0.1:{port}',flush=True);server.serve_forever();return
 raise SystemExit(f'No free port from {wanted or default}')
if __name__ == '__main__':
 os.chdir(WEB)
 serve(DevHandler,4181)
