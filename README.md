# Santa's Sweatshop: the morning note

An entry for [Fly.io Hack-mas](https://fly.io/hackmas/).

A small personal agent on a Fly.io Sprite. It reads your public GitHub projects through the Sprite's **GitHub connector**, decides where you left off, writes [MORNING.md](MORNING.md) here, and a suspiciously jolly Santa reads it to you while three tired elves sit next door.

It follows a fixed rule (your most recently updated public project) and uses no AI model. It was built with Claude Code. In this entry it is run by hand.

## Run it on a Sprite

Copy `santa/` and `morning/` to `/home/sprite/`, add a GitHub connector, and create `morning/config.json` (kept out of this repository):

```json
{"gateway": "http://sprite.internal/v1/gateway/github/<connector id>", "repo": "you/your-repo"}
```

```bash
python3 morning/morning.py
python3 santa/server.py
```

Open port 8770 through `sprite proxy`. Private repositories and forks are never mentioned in the note.

To have it run every morning, add a Sprite automation:

```bash
sprite automations create morning-note --cron '0 9 * * *' --exec -- python3 /home/sprite/morning/morning.py
```

## Also here

| Folder | What it is |
|--------|------------|
| `game-version/` | The first version: tell Santa a game and the elves build it with Claude |
| `inspector/` | An early command-line experiment: an elf tries an errand on a website |
| `docs/` | Games the elves made, at https://ieatn.github.io/santas-sweatshop/ |
