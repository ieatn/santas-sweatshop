# Santa's Sweatshop: does it work on someone else's computer?

An entry for [Fly.io Hack-mas](https://fly.io/hackmas/).

A small personal agent on a Fly.io Sprite. Every Monday it lists your public projects through the Sprite's **GitHub connector**, fetches each into an empty folder with an empty home, installs, type-checks, builds and tests it, and writes [CHECKUP.md](CHECKUP.md) here. Then a suspiciously jolly Santa reads you the verdict while three tired elves sit next door.

It follows fixed rules and uses no AI model. It was built with Claude Code.

## What it does not do

It runs standard Node and Python commands; it does not read your README, fix anything, or check that an app opens. You pick up to five projects by talking to Santa (until you do, it takes your three most recently updated public ones). It installs and runs their code on a Sprite that can reach your GitHub connector, so only point it at code you trust.

**[Try the demo](https://ieatn.github.io/santas-sweatshop/try/)**: walk up to Santa and pick projects. It replays results recorded on the Sprite and runs nothing. [Watch the video](https://ieatn.github.io/santas-sweatshop/demo.mp4).

## Run it on a Sprite

Copy `santa/`, `checker/` and `morning/` to `/home/sprite/`, add a GitHub connector, and create `morning/config.json` (kept out of this repository):

```json
{"gateway": "http://sprite.internal/v1/gateway/github/<connector id>", "repo": "you/your-repo"}
```

```bash
python3 checker/check.py --practice
python3 checker/check.py
python3 santa/server.py
```

Open port 8770 through `sprite proxy` to see Santa. Then add a weekly Sprite automation (Mondays at 9, in your time zone) that runs `python3 /home/sprite/checker/check.py`.

## Also here

| Folder | What it is |
|--------|------------|
| `morning/` | An earlier agent: a short note on where you left off |
| `game-version/` | The first version: tell Santa a game and the elves build it with Claude |
| `inspector/` | An early command-line experiment: an elf tries an errand on a website |
| `docs/` | Games the elves made, at https://ieatn.github.io/santas-sweatshop/ |
