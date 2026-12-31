"""Serves Santa's workshop and lets Claude build the game you ask for.
Run: python3 santa/server.py   (only reachable from this computer)"""
import glob, json, os, re, subprocess, tempfile, threading, time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import shelf as github_shelf

HERE = os.path.dirname(os.path.abspath(__file__))
GAMES = os.path.join(HERE, 'games')
PORT = 8770
MODEL = os.environ.get('ELF_MODEL', 'sonnet')
MAX_BUILDS = 20  # per server run, so your Claude plan cannot be drained
os.makedirs(GAMES, exist_ok=True)

SYSTEM = """You write tiny browser games. Reply with one complete HTML file and nothing else.
Rules: under 200 lines; all code inline; no external files, links, network calls or storage;
draw on a canvas that fills the window; playable with both arrow keys/space and mouse or touch;
show the score and a one-line how-to on screen; restart on click after losing.
Never let the title, score and how-to overlap each other.
Use original characters and names, never ones from existing games or films.
Give the game a short, funny title of two to four words with some personality, like a tiny story
(never a plain description such as "Gift Stacker"). Show the title on screen and in <title>."""

job = {'state': 'idle', 'wish': '', 'progress': 0, 'game': None, 'error': '', 'tail': '', 'lines': 0, 'colors': [], 'parts': []}
builds = 0
lock = threading.Lock()


def build(wish):
    env = {k: v for k, v in os.environ.items() if not k.startswith('CLAUDE')}
    text, started = '', time.time()
    try:
        with tempfile.TemporaryDirectory() as empty:  # the elves get no tools and no files
            proc = subprocess.Popen(
                ['claude', '-p', f'Make this game: {wish}', '--model', MODEL, '--system-prompt', SYSTEM,
                 '--tools', '', '--strict-mcp-config', '--setting-sources', '', '--no-session-persistence',
                 '--output-format', 'stream-json', '--verbose', '--include-partial-messages'],
                cwd=empty, env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
            killer = threading.Timer(300, proc.kill)
            killer.start()
            for line in proc.stdout:
                event = json.loads(line)
                if event.get('type') == 'stream_event':
                    text += event['event'].get('delta', {}).get('text', '')
                    job['progress'] = min(95, len(text) * 100 // 8000)  # estimate from code written so far
                    # what the elves show on their desks comes from the real code
                    job['tail'] = text[-2500:]
                    job['lines'] = text.count('\n')
                    job['colors'] = list(dict.fromkeys(re.findall(r'#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b', text)))[-8:]
                    job['parts'] = re.findall(r'function\s+(\w+)\s*\(', text)[-4:]
                elif event.get('type') == 'result':
                    text = event.get('result') or text
            proc.wait()
            killer.cancel()
        start, end = text.lower().find('<!doctype'), text.lower().rfind('</html>')
        if start < 0 or end < 0:
            raise ValueError('The elves produced no game. ' + text[:200])
        name = f'game-{int(started)}.html'
        with open(os.path.join(GAMES, name), 'w') as f:
            f.write(text[start:end + 7])
        with open(os.path.join(GAMES, name[:-5] + '.json'), 'w') as f:  # the record shown on the elves' computers
            json.dump({'wish': wish, 'game': 'games/' + name, 'made': time.strftime('%H:%M'), 'seconds': round(time.time() - started),
                       'lines': job['lines'], 'colors': job['colors'], 'parts': job['parts']}, f)
        saved = github_shelf.save(name)
        record = os.path.join(GAMES, name[:-5] + '.json')
        with open(record) as f:
            data = json.load(f)
        with open(record, 'w') as f:
            json.dump({**data, 'saved': saved}, f)
        job.update(state='done', progress=100, game='games/' + name, seconds=round(time.time() - started))
    except Exception as e:
        job.update(state='failed', error=str(e)[:200])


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
            latest = sorted(glob.glob(os.path.join(GAMES, '*.html')))
            shelf = []
            for path in sorted(glob.glob(os.path.join(GAMES, '*.json')), reverse=True)[:6]:
                with open(path) as f:
                    shelf.append(json.load(f))
            return self.reply(200, {**job, 'shelf': shelf, 'latest': latest and 'games/' + os.path.basename(latest[-1]) or None})
        if self.path.split('?')[0].lower().endswith(('.json', '.py')):
            return self.reply(404, {'error': 'no'})
        super().do_GET()

    def do_POST(self):
        global builds
        # only this page may order: blocks other websites from spending your Claude usage
        ours = {f'http://localhost:{PORT}', f'http://127.0.0.1:{PORT}'}
        if self.path != '/order' or self.headers.get('Origin') not in ours:
            return self.reply(403, {'error': 'no'})
        try:
            length = min(int(self.headers.get('Content-Length', 0)), 2000)
            wish = str(json.loads(self.rfile.read(length))['wish']).strip()[:200]
        except Exception:
            return self.reply(400, {'error': 'bad order'})
        with lock:
            if not wish or job['state'] == 'building' or builds >= MAX_BUILDS:
                return self.reply(409, {'error': 'The elves are busy.'})
            builds += 1
            job.update(state='building', wish=wish, progress=0, game=None, error='', tail='', lines=0, colors=[], parts=[])
        threading.Thread(target=build, args=(wish,), daemon=True).start()
        self.reply(200, job)


print(f'Santa is open at http://localhost:{PORT}')
ThreadingHTTPServer(('127.0.0.1', PORT), Handler).serve_forever()
