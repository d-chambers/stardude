# Builds the game for the browser. Needs Emscripten: . ../../../emsdk/emsdk_env.sh && make -j6
SRC := ../src
OUT := build
DIST := dist
CONTENT := ../content

SOURCES := $(shell python3 tools/sources.py $(SRC))
OBJECTS := $(patsubst $(SRC)/%.c,$(OUT)/%.o,$(SOURCES))

PORTS := -sUSE_SDL=2 -sUSE_LIBPNG=1 -sUSE_ZLIB=1 -sUSE_VORBIS=1 -sUSE_OGG=1
CFLAGS := -O2 -g0 -pthread $(PORTS) -I$(SRC) -DNDEBUG -DGFXMODULE_SDL -DSDL_DIR=SDL2 -DUSE_INTERNAL_MIKMOD \
	-DHAVE_ZIP=1 -DTHREADLIB_SDL -DHAVE_JOYSTICK $(EXTRA)
# main() waits and sleeps, so it runs in a worker of its own and the page stays free.
LDFLAGS := -O2 -pthread $(PORTS) -lidbfs.js -sPROXY_TO_PTHREAD -sPTHREAD_POOL_SIZE=5 -sINITIAL_MEMORY=268435456 \
	-sSTACK_SIZE=1048576 -sDEFAULT_PTHREAD_STACK_SIZE=1048576 -sENVIRONMENT=web,worker -sFORCE_FILESYSTEM \
	-sEXPORTED_RUNTIME_METHODS=FS,IDBFS,addRunDependency,removeRunDependency -sEXIT_RUNTIME=1 $(EXTRA_LINK)

all: $(DIST)/uqm.js $(DIST)/index.html packs

$(SRC)/config_unix.h: config_unix.h.in
	cp $< $@

$(OUT)/%.o: $(SRC)/%.c $(SRC)/config_unix.h Makefile
	@mkdir -p $(@D)
	@echo "CC $*.c"
	@emcc $(CFLAGS) -MMD -c $< -o $@

$(DIST)/uqm.js: $(OBJECTS) Makefile
	@mkdir -p $(DIST)
	@echo "LINK $@"
	@emcc $(LDFLAGS) $(OBJECTS) -o $@

$(DIST)/index.html: site/index.html
	@mkdir -p $(DIST)
	cp $< $@

# The game reads its content straight out of zip files.
packs: $(DIST)/base.uqm $(DIST)/voices.uqm
$(DIST)/base.uqm:
	@mkdir -p $(DIST)
	cd $(CONTENT) && zip -q -r -9 -X "$(abspath $@)" base menu.key uqm.key uqm.rmp
# Already compressed, so only stored.
$(DIST)/voices.uqm:
	@mkdir -p $(DIST)
	cd $(CONTENT)/addons && zip -q -r -0 -X "$(abspath $@)" 3dovoice 3domusic

clean:
	rm -rf $(OUT) $(DIST)

.PHONY: all packs clean
-include $(OBJECTS:.o=.d)
