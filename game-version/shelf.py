"""Saves finished games to GitHub through the Sprite's connector: no token ever touches the Sprite.
Settings live in github.json (not published): {"gateway": "http://sprite.internal/v1/gateway/github/<id>", "repo": "owner/name"}"""
import base64, glob, html, json, os, urllib.error, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))


def settings():
    try:
        with open(os.path.join(HERE, 'github.json')) as f:
            return json.load(f)
    except OSError:
        return None  # no connector set up, so games just stay here


def call(cfg, method, path, body=None):
    request = urllib.request.Request(
        f"{cfg['gateway']}/repos/{cfg['repo']}/{path}", method=method,
        data=json.dumps(body).encode() if body else None,
        headers={'Accept': 'application/vnd.github+json', 'User-Agent': 'santas-sweatshop', 'Content-Type': 'application/json'})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def put(cfg, path, text, message):
    body = {'message': message, 'content': base64.b64encode(text.encode()).decode()}
    try:
        body['sha'] = call(cfg, 'GET', 'contents/' + path)['sha']  # needed to replace a file
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
    call(cfg, 'PUT', 'contents/' + path, body)


def index_page():
    rows = []
    for path in sorted(glob.glob(os.path.join(HERE, 'games', '*.json')), reverse=True):
        with open(path) as f:
            g = json.load(f)
        rows.append(f'<li><a href="{html.escape(g["game"])}">{html.escape(g["wish"])}</a></li>')
    return ('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            "<title>Santa's shelf</title><style>body{font:20px Georgia,serif;background:#4a0f16;color:#fff5df;max-width:600px;margin:40px auto;padding:0 20px}"
            "a{color:#ffd35a}li{margin:12px 0}</style><h1>Santa's shelf</h1><p>Made by three elves who would like to go home.</p><p><a href=workshop/>Walk into the workshop</a></p><ul>"
            + ''.join(rows) + '</ul>')


def visitor_status():
    """What the public walk-around copy shows: the finished games, and the newest one wrapped up."""
    records = []
    for path in sorted(glob.glob(os.path.join(HERE, 'games', '*.json')), reverse=True)[:6]:
        with open(path) as f:
            g = json.load(f)
        records.append({**g, 'game': '../' + g['game'], 'saved': 'saved to GitHub'})
    latest = records[0]['game'] if records else None
    return json.dumps({'state': 'done' if latest else 'idle', 'wish': '', 'progress': 0, 'game': latest, 'latest': latest, 'shelf': records})


def save(name):
    """Returns a short note for the elves' computers."""
    cfg = settings()
    if not cfg:
        return 'kept in the workshop'
    try:
        with open(os.path.join(HERE, 'games', name)) as f:
            put(cfg, 'games/' + name, f.read(), 'A new present from the elves')
        put(cfg, 'index.html', index_page(), "Update Santa's shelf")
        put(cfg, 'workshop/status.json', visitor_status(), 'Stock the workshop')
        return 'saved to GitHub'
    except urllib.error.HTTPError as e:
        return f'GitHub said no ({e.code})'
    except Exception:
        return 'could not reach GitHub'
