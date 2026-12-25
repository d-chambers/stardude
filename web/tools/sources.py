"""Print the C files the game's own build description (the Makeinfo files) selects for a browser build."""
import os
import subprocess
import sys

CONFIG = {
    "uqm_USE_INTERNAL_MIKMOD": "1", "uqm_NETPLAY": "", "uqm_USE_INTERNAL_LUA": "1", "uqm_SOUNDMODULE": "mixsdl", "uqm_OGGVORBIS": "vorbisfile",
    "uqm_THREADLIB": "SDL", "uqm_HAVE_GETOPT_LONG": "1", "uqm_HAVE_REGEX": "1", "uqm_USE_ZIP_IO": "1",
    "uqm_GFXMODULE": "sdl", "HOST_SYSTEM": "Emscripten", "PATH": os.environ["PATH"],
}


def walk(folder):
    script = f'. "{folder}/Makeinfo"; echo $uqm_CFILES; echo $uqm_SUBDIRS'
    result = subprocess.run(["bash", "-c", script], capture_output=True, text=True, env=CONFIG, check=True)
    files, folders = result.stdout.split("\n")[:2]
    yield from (os.path.normpath(f"{folder}/{name}") for name in files.split())
    for name in folders.split():
        yield from walk(f"{folder}/{name}")


print("\n".join(walk(sys.argv[1])))
