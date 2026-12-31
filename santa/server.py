"""Serves Santa's workshop, where he reads you this morning's note (written by ../morning/morning.py).
You can also pick which projects get checked. Run: python3 santa/server.py   (only reachable from this computer).
Nothing here uses an AI model."""
import json, os, subprocess, sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = int(os.environ.get('PORT', 8770))
CHECKER = os.path.join(HERE, '..', 'checker')
sys.path.insert(0, CHECKER)
import check

running = None   # the check in progress, if any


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
            return self.reply(200, {'state': 'idle', 'progress': 0, 'shelf': [], 'checking': bool(running and running.poll() is None)})
        if self.path == '/projects':
            try:
                return self.reply(200, {'projects': [r['name'] for r in check.mine()], 'picked': check.picked()})
            except (OSError, ValueError):
                return self.reply(502, {'error': 'GitHub did not answer'})
        if self.path == '/note':
            try:
                with open(os.path.join(HERE, '..', 'morning', 'note.json')) as f:
                    return self.reply(200, json.load(f))
            except (OSError, ValueError):
                return self.reply(404, {'error': 'no note yet'})
        if self.path.split('?')[0].lower().endswith(('.json', '.py', '.log')):
            return self.reply(404, {'error': 'no'})
        super().do_GET()

    def do_POST(self):
        global running
        if self.path != '/picks' or self.headers.get('Origin') not in (f'http://localhost:{PORT}', f'http://127.0.0.1:{PORT}'):
            return self.reply(403, {'error': 'no'})
        if running and running.poll() is None:
            return self.reply(409, {'error': 'already checking'})
        try:
            names = json.loads(self.rfile.read(min(int(self.headers.get('Content-Length', 0)), 2000)))['names']
            assert 1 <= len(names) <= 5 and set(names) <= {r['name'] for r in check.mine()}
        except (OSError, ValueError, KeyError, TypeError, AssertionError):
            return self.reply(400, {'error': 'pick one to five of your own projects'})
        check.PICKS.write_text(json.dumps(names))
        practice = ['--practice'] if os.environ.get('CHECK_PRACTICE') else []
        running = subprocess.Popen([sys.executable, 'check.py', *practice], cwd=CHECKER)
        self.reply(200, {'checking': True})


print(f'Santa is open at http://localhost:{PORT}')
ThreadingHTTPServer(('127.0.0.1', PORT), Handler).serve_forever()
