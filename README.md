# Stardude

The Ur-Quan Masters, the open source version of Star Control II, running in your browser.

## [▶ Play now](https://derchambers.com/stardude/)

## [▶ Play in HD](https://derchambers.com/stardude/hd/)

The HD version is [MegaMod](https://github.com/JHGuitarFreak/UQM-MegaMod), with redrawn graphics (230 MB more to load, once) and many extras. Its source is on the [megamod branch](https://github.com/d-chambers/stardude/tree/megamod), and its saved games are separate.

Nothing to install. The first load is about 14 MB; voices and 3DO music are an optional 134 MB more. You need a keyboard and a current desktop browser; it is tested in Chromium and Firefox.

## Controls

| Key | Flying and combat | Menus |
| --- | --- | --- |
| Arrows | Steer and thrust | Choose |
| Enter or right Ctrl | Fire | Confirm |
| Right Shift | Special weapon in combat, main menu in space | Back |
| Space | Main menu in space | Back |
| Escape | Emergency warp in combat | Back |
| F10 | Quit | Quit |

On a planet, right Shift or Escape brings the lander back to the ship. The [manual](sc2/doc/users/manual.txt) has the rest.

## Saved games

Save from the Game menu while flying. Load from the title screen, also after closing the browser. Saves stay in that browser on that device, and clearing its site data deletes them. Only one tab can play at a time.

## Building

The original C code is compiled to WebAssembly with Emscripten. See [sc2/web/README.md](sc2/web/README.md) to build and run it yourself. Every push to `main` publishes the site.

## Credits and licence

This is a fork of [The Ur-Quan Masters](https://sc2.sourceforge.net/), based on the original game by Toys for Bob. The code is under the GNU GPL version 2. The content is under CC BY-NC-SA 2.5, which does not allow commercial use. See [sc2/COPYING](sc2/COPYING).
