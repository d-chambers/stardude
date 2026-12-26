# Stardude

The Ur-Quan Masters, the open source version of Star Control II, running in your browser.

## [▶ Play now](https://derchambers.com/stardude/)

This is [MegaMod](https://github.com/JHGuitarFreak/UQM-MegaMod), a version of the game with optional HD graphics and many extras. For the game as it was, leave **HD graphics** off and choose the Original difficulty.

Nothing to install. The first load is about 29 MB. HD graphics are an optional 240 MB more, and voices 144 MB; each loads once. You need a keyboard and a current desktop browser; it is tested in Chromium and Firefox.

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

Save from the Game menu while flying. Load from the title screen, also after closing the browser. Saves stay in that browser on that device, and clearing its site data deletes them. Only one tab can play at a time. Saves from the plain game that used to be at this address are copied over the first time you play.

## Building

The C code is compiled to WebAssembly with Emscripten. The published game is on the [megamod branch](https://github.com/d-chambers/stardude/tree/megamod); its [web/README.md](https://github.com/d-chambers/stardude/blob/megamod/web/README.md) explains how to build and run it. This branch holds the plain game, which can still be built from [sc2/web](sc2/web/README.md) but is no longer published. Every push to `main` publishes the site.

## Credits and licence

This is a fork of [The Ur-Quan Masters](https://sc2.sourceforge.net/), based on the original game by Toys for Bob. The code is under the GNU GPL version 2. The content is under CC BY-NC-SA 2.5, which does not allow commercial use. See [sc2/COPYING](sc2/COPYING).
