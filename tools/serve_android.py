from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from urllib.parse import urlsplit
import os

TOOLS = Path(__file__).resolve().parent
WEB = TOOLS.parent / 'android/web'
STYLE_VERSION_PATH = '/__dev/styles'
SimpleHTTPRequestHandler.extensions_map.update({'.js':'text/javascript','.mjs':'text/javascript','.wasm':'application/wasm','.json':'application/json'})


def style_version():
 entries = []
 for path in sorted(WEB.glob('*.css')):
  try:
   entries.append((path.name, path.stat().st_mtime_ns))
  except FileNotFoundError:
   continue  # An editor may be replacing the file during this check.
 return sha256(repr(entries).encode()).hexdigest()


class DevHandler(SimpleHTTPRequestHandler):
 def send_head(self):
  path = urlsplit(self.path).path
  if path == STYLE_VERSION_PATH:
   return self.dev_response(style_version().encode(), 'text/plain')
  if path == '/__dev/styles.js':
   return self.dev_response((TOOLS / 'dev-styles.js').read_bytes(), 'text/javascript')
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
