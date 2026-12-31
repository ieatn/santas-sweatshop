"""Morning note: a tiny personal agent. A Sprite wakes it daily; it reads your public GitHub projects and writes where you left off.
    python3 morning.py --practice    print the note, change nothing
    python3 morning.py               write MORNING.md to your repository
config.json: {"gateway": "http://sprite.internal/v1/gateway/github/<connector id>", "repo": "you/repo"}. No token is stored."""
import base64, json, pathlib, sys, urllib.error, urllib.request
from datetime import datetime, timezone

config = json.loads((pathlib.Path(__file__).parent / 'config.json').read_text())


def github(path, body=None):
    request = urllib.request.Request(config['gateway'] + path, method='PUT' if body else 'GET', data=json.dumps(body).encode() if body else None,
                                     headers={'Accept': 'application/vnd.github+json', 'User-Agent': 'morning-note', 'Content-Type': 'application/json'})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def ago(stamp):
    days = (datetime.now(timezone.utc) - datetime.fromisoformat(stamp.replace('Z', '+00:00'))).days
    return 'today' if days < 1 else 'yesterday' if days == 1 else f'{days} days ago'


projects = []
for repo in github('/user/repos?visibility=public&affiliation=owner&sort=pushed&per_page=10'):
    if repo['private'] or repo['fork'] or repo['name'].startswith('santas-sweatshop'):  # never private names; not this agent's own home
        continue
    try:
        commit = github(f"/repos/{repo['full_name']}/commits?per_page=1")[0]['commit']
    except urllib.error.HTTPError:
        continue  # an empty project
    projects.append((repo['name'], commit['message'].split('\n')[0][:100], ago(commit['committer']['date'])))
    if len(projects) == 3:
        break

lines = [f"# Morning note, {datetime.now().strftime('%A %d %B')}", '']
if projects:
    name, last, when = projects[0]
    lines += [f'**Pick up `{name}`.** The last thing you did, {when}: "{last}"', '']
    lines += [f'- `{n}`: "{m}" ({w})' for n, m, w in projects[1:]]
else:
    lines += ['No public projects to report. Go outside.']
note = '\n'.join(lines) + '\n'
print(note)
said = (f'Morning! Pick up {projects[0][0]}. The last thing you did, {projects[0][2]}: \u201c{projects[0][1]}\u201d' if projects else 'Morning! Nothing to report. Suspicious.')
(pathlib.Path(__file__).parent / 'note.json').write_text(json.dumps({'day': datetime.now().strftime('%Y-%m-%d %H:%M'), 'said': said}))  # what Santa reads out

if '--practice' not in sys.argv:
    path = f"/repos/{config['repo']}/contents/MORNING.md"
    body = {'message': 'Morning note', 'content': base64.b64encode(note.encode()).decode()}
    try:
        body['sha'] = github(path)['sha']
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
    github(path, body)
    print('written to GitHub')
