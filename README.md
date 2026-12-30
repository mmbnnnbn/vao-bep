# Vào Bếp

**Play it:** https://mmbnnnbn.github.io/vao-bep/

A cooking game with 24 Vietnamese dishes. You swipe to cut, drag to roll, lift food out of the pot and plate each one by hand, in English or Vietnamese.

## Run it

It is a plain website with no build step. Serve the `docs` folder:

```bash
python3 -m http.server 8000 -d docs
```

Then open http://localhost:8000.

## Where things are

- `docs/js/dishes.js`: the recipes, step by step. The format is explained at the top.
- `docs/js/ways.js`: how to cut, peel, tear, fold or roll each food, one hand movement at a time.
- `docs/js/data.js`: actions, liquids, cooked colours, sizes and Vietnamese names.
- `docs/js/main.js`: the game itself.
- `docs/js/sound.js`: kitchen sounds and music, all made in code.
- `docs/art/`: the pictures.
- `tools/`: scripts that check the recipes, play the dishes in a browser, and draw the art with Blender (`bpy`).

## Check it

After changing a recipe:

```bash
node tools/check.mjs
```

To play a dish automatically (needs Playwright and the server above):

```bash
node tools/play.cjs http://localhost:8000/ pho-bo 390 700
```

The recipes have not been taste-tested yet.
