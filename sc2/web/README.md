# The Ur-Quan Masters in a browser

The original C game compiled to WebAssembly with Emscripten, not rewritten. Network play is left out.

## Build and play

```bash
. ../../../emsdk/emsdk_env.sh   # any Emscripten install will do; made with 7.0.5
make -j6
node serve.mjs                  # http://localhost:8090
```

`dist/` holds everything a web server needs. The server must send `Cross-Origin-Opener-Policy: same-origin` and `Cross-Origin-Embedder-Policy: require-corp`, because browsers allow WebAssembly threads only then. Away from localhost it also needs HTTPS.

`voices.uqm` (134 MB) is only downloaded by players who tick the box. Saved games and settings are kept in the browser's IndexedDB. Add `?log` to the address to see the game's messages in the console, and `?arg=--scale&arg=hq` and so on to pass the game's own options.

## How it fits together

- `main()` runs in a worker (`PROXY_TO_PTHREAD`) and the game's own threads are WebAssembly threads, so its waits and locks work unchanged. Sound is mixed on the page's own thread by SDL.
- `tools/sources.py` asks the game's Makeinfo files which C files to compile, so new files are found by themselves.
- Changes to the game itself, all in `../src`: two callbacks that were cast to another function type (`uqm/misc.c`, `uqm/hyper.c`), an include that was only made with network play (`uqm.c`), and the start of sound (`libs/sound/mixer/sdl/audiodrv_sdl.c`).

`./check.sh` plays the built game in several test browsers at once and leaves screenshots in `build/shots`; look at them, it does not judge them. Only `tabs.mjs`, for the page around the game, says `ok` or fails by itself.

Only one tab can play at a time, since two would overwrite each other's saved games.

## Licence

The code is under the GNU GPL version 2, so whoever publishes a build must offer its source. The content is under CC BY-NC-SA 2.5: no commercial use. See `../COPYING`.
