"""Does it work on someone else's computer? Fetches each of your public projects into an empty folder,
installs, type-checks, builds and tests it. Posts the results to CHECKUP.md and gives Santa his line.
    python3 check.py --practice    print the report, publish nothing
    python3 check.py               also write CHECKUP.md to your repository
Error output stays in report.md on the Sprite; only the results are published.
Reads ../morning/config.json for the GitHub connector."""
import base64, json, os, pathlib, re, subprocess, sys, tempfile, time, urllib.error, urllib.request
from datetime import datetime

HERE = pathlib.Path(__file__).parent
config = json.loads((HERE.parent / 'morning' / 'config.json').read_text())


def github(path, body=None):
    request = urllib.request.Request(config['gateway'] + path, method='PUT' if body else 'GET', data=json.dumps(body).encode() if body else None,
                                     headers={'Accept': 'application/vnd.github+json', 'User-Agent': 'setup-check', 'Content-Type': 'application/json'})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


PICKS = HERE / 'picks.json'   # chosen by talking to Santa


def mine():
    """Your own public projects, newest first. Private ones are never listed: the report is public."""
    repos = github('/user/repos?visibility=public&affiliation=owner&sort=pushed&per_page=100')
    return [r for r in repos if not (r['private'] or r['fork'] or r['name'].startswith('santas-sweatshop'))]


def picked():
    try:
        return json.loads(PICKS.read_text())
    except (OSError, ValueError):
        return []


def projects():
    repos, names = mine(), picked()
    return [r for r in repos if r['name'] in names] or repos[:3]


def steps(folder):
    """What a stranger would run, worked out from the files that are there."""
    package = folder / 'package.json'
    if package.exists():
        scripts = json.loads(package.read_text()).get('scripts', {})
        yield 'install', ['npm', 'ci' if (folder / 'package-lock.json').exists() else 'install', '--no-audit', '--no-fund']
        for name in ('typecheck', 'build', 'test'):
            command = scripts.get(name, '')
            if command and 'no test specified' not in command and not re.search('electron-builder|electron-forge', command):
                yield name, ['npm', 'run', name]
    elif (folder / 'requirements.txt').exists():
        yield 'make environment', ['python3', '-m', 'venv', '.venv']
        yield 'install', ['.venv/bin/pip', 'install', '-q', '-r', 'requirements.txt']
        if (folder / 'tests').is_dir():
            yield 'install pytest', ['.venv/bin/pip', 'install', '-q', 'pytest']
            yield 'test', ['.venv/bin/python', '-m', 'pytest', '-q']


def check(repo):
    with tempfile.TemporaryDirectory() as temp:
        folder = pathlib.Path(temp) / 'project'
        clean = {'PATH': os.environ['PATH'], 'HOME': temp, 'CI': '1'}   # empty home: no saved settings or caches
        got = subprocess.run(['git', 'clone', '-q', '--depth', '1', repo['clone_url'], str(folder)], env=clean, capture_output=True, text=True, timeout=300)
        if got.returncode:
            return 'could not download', [got.stderr.strip()[-600:]]
        places = [p for p in [folder, *sorted(folder.iterdir())] if p.is_dir() and ((p / 'package.json').exists() or (p / 'requirements.txt').exists())]
        if not places:
            return 'nothing to set up (no package.json or requirements.txt)', []
        place, done = places[0], []
        for name, command in steps(place):
            try:
                ran = subprocess.run(command, cwd=place, env=clean, capture_output=True, text=True, timeout=600)
            except (subprocess.TimeoutExpired, FileNotFoundError) as e:
                return f'broke at {name}', [str(e)[:600]]
            if ran.returncode:
                return f'broke at {name}', [(ran.stdout + ran.stderr).strip()[-900:]]
            done.append(name)
        return 'works: ' + ', '.join(done) if done else 'nothing to run', []


def main():
    lines = [f"# Setup check, {datetime.now().strftime('%d %B')}", '', 'Does each project work on a clean computer?', '']
    public, results = list(lines), []
    for repo in projects():
        start = time.time()
        try:
            result, detail = check(repo)
        except Exception as e:  # one odd project must not stop the others
            result, detail = 'could not be checked', [str(e)[:600]]
        line = f"- **{repo['name']}**: {result} ({time.time() - start:.0f}s)"
        results.append((repo['name'], result))
        public.append(line)
        lines += [line, *(['', '```', *detail, '```', ''] if detail else [])]
    report = '\n'.join(lines) + '\n'
    (HERE / 'report.md').write_text(report)
    print(report)

    # what Santa reads out
    good = [n for n, r in results if r.startswith('works')]
    bad = [n for n, r in results if r.startswith(('broke', 'could not'))]
    empty = [n for n, r in results if r.startswith('nothing')]
    said = 'Toy inspection! ' + (f'BROKEN: {", ".join(bad)}. ' if bad else '') + f'{len(good)} of {len(results)} ' + ('toy works.' if len(results) == 1 else 'toys work.') + (f' Nothing in the box: {", ".join(empty)}.' if empty else '')
    (HERE.parent / 'morning' / 'note.json').write_text(json.dumps({'day': datetime.now().strftime('%Y-%m-%d %H:%M'), 'said': said}))

    if '--practice' not in sys.argv:
        path = f"/repos/{config['repo']}/contents/CHECKUP.md"
        body = {'message': 'Setup check', 'content': base64.b64encode(('\n'.join(public) + '\n').encode()).decode()}
        try:
            body['sha'] = github(path)['sha']
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
        github(path, body)
        print('written to GitHub')


if __name__ == '__main__':
    main()
