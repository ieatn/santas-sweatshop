"""Serves Santa's workshop, where he reads you this morning's note (written by ../morning/morning.py).
Run: python3 santa/server.py   (only reachable from this computer). Nothing here uses an AI model."""
import json, os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = 8770


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=HERE, **k)

    def reply(self, code, data):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == '/status':
            return self.reply(200, {'state': 'idle', 'progress': 0, 'shelf': []})
        if self.path == '/note':
            try:
                with open(os.path.join(HERE, '..', 'morning', 'note.json')) as f:
                    return self.reply(200, json.load(f))
            except (OSError, ValueError):
                return self.reply(404, {'error': 'no note yet'})
        if self.path.split('?')[0].lower().endswith(('.json', '.py', '.log')):
            return self.reply(404, {'error': 'no'})
        super().do_GET()


print(f'Santa is open at http://localhost:{PORT}')
ThreadingHTTPServer(('127.0.0.1', PORT), Handler).serve_forever()
