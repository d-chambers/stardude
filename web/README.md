# The Ur-Quan Masters MegaMod in a browser

Play it at <https://derchambers.com/stardude/>. The Pages workflow on this repository's `main` branch builds and publishes it. A push to `main` starts that; after a push to this branch, start it by hand with `gh workflow run pages.yml`.

MegaMod 0.8.5 compiled to WebAssembly with Emscripten, with HD graphics and voices as options. Network play is left out.

## Build and play

Needs Emscripten (made with 7.0.5), zip, Python 3 and Node, and the content at the same version beside this repository:

```bash
git clone --depth 1 -b 0.8.5 https://github.com/JHGuitarFreak/UQM-MegaMod-Content.git ../../content
make -j6
node serve.mjs    # http://localhost:8090
```

Code and content must have the same version, or menus show the wrong words.

`dist/` holds everything a web server needs: about 27 MB for the game, 240 MB for HD and 144 MB for voices. The browser keeps the packs, so they load once. The page works like that of the plain game's browser build: threads need two headers, which `sw.js` adds where the server cannot, and saves stay in the browser's IndexedDB, under `/megamod`. The plain game was at the same address before, so its saves are copied over once; `site/hd/` sends visitors on from this game's own former address.

Add `?log` to the address to see the game's messages, and `?arg=--skipintro` and so on to pass the game's own options.

## Art

Some images in MegaMod's HD pack came with a custom, unknown or no licence. `tools/draw_art.py` draws replacements for these 41, kept in `art/` and put over the originals when `hd.uqm` is made. `make art` draws them anew.

## Tests

`node saves.mjs` saves, closes the browser and loads the save in a new one. `node tabs.mjs` checks the page around the game. Both say `ok` or fail, and need Playwright; `PLAYWRIGHT` can name a package.json that has it, `BROWSER=firefox` and `PACKS="hd voices"` vary the first. `node run.mjs <folder> <step>...` plays given keys and takes screenshots.

## Licence

The code is under the GNU GPL version 2, the content under CC BY-NC-SA 2.5: no commercial use.
