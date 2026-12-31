# Santa's Sweatshop

An entry for [Fly.io Hack-mas](https://fly.io/hackmas/).

Tell a very jolly Santa what game you want. Next door, three very tired elves build it. Walk in, look over their shoulders at the code, slap them if you must, and open your present when it's done.

**Play games the elves have made:** https://ieatn.github.io/santas-sweatshop/


## New: the elves inspect websites for AI agents

An elf gets an errand (such as "Buy the Red Sled"), tries it in a real browser on a Fly.io Sprite, and reports where it got stuck, hidden instructions aimed at agents, and fixes. It also checks the page for things that trip agents up. This is an early engine in `inspector/`: it runs from the command line and is not yet part of the 3D workshop. The practice shop's problems are planted on purpose. It does not scan for malware and cannot declare a site safe.

```
cd inspector
pip install playwright && playwright install chromium
python elf.py "Buy the Red Sled." shop
python elf.py "Buy the Red Sled." shop-fixed
```

## How it works

- The workshop runs on a [Fly.io Sprite](https://sprites.dev) as a service, on a private address.
- When you order, the server asks Claude (with no tools and no files) to write a one-file browser game. The elves' computers show the real code as it arrives.
- Each finished game is saved to a public GitHub repository through the Sprite's **GitHub connector**, so no GitHub token is ever stored on the Sprite.
- At most 20 games can be ordered per server run, and only the workshop's own page can order.

## Run it

You need Python 3 and [Claude Code](https://claude.com/claude-code), signed in. Each game uses your own Claude plan.

```bash
python3 santa/server.py
```

Then open http://localhost:8770.

To save games to GitHub from a Sprite, add a GitHub connector and create `santa/github.json`:

```json
{"gateway": "http://sprite.internal/v1/gateway/github/<connector id>", "repo": "you/your-games-repo"}
```

## What's inside

| File | What it does |
|------|--------------|
| `santa/index.html` | The 3D parlor, the workshop, Santa and the elves (three.js) |
| `santa/sound.js` | Music and sound effects, made in the browser |
| `santa/server.py` | Takes orders and runs the build |
| `santa/shelf.py` | Saves games through the connector |
| `elf.py`, `santa/models.py` | Blender scripts for the elf and Santa models |

Made with Claude Code.
