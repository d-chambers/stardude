# Builds the game for the browser. Needs Emscripten: . ../../../emsdk/emsdk_env.sh && make -j6
SRC := ../src
OUT := build
DIST := dist
# A checkout of UQM-MegaMod-Content at the same version tag
CONTENT := ../../content

SOURCES := $(shell python3 tools/sources.py $(SRC))
OBJECTS := $(patsubst $(SRC)/%.c,$(OUT)/%.o,$(SOURCES))

PORTS := -sUSE_SDL=2 -sUSE_LIBPNG=1 -sUSE_ZLIB=1 -sUSE_VORBIS=1 -sUSE_OGG=1
CFLAGS := -O2 -g0 -pthread $(PORTS) -include config_unix.h -I. -I$(SRC) -DNDEBUG -DGFXMODULE_SDL -DSDL_DIR=SDL2 -DUSE_INTERNAL_MIKMOD -DUSE_INTERNAL_LUA \
	-DHAVE_ZIP=1 -DTHREADLIB_SDL -DHAVE_JOYSTICK $(EXTRA)
# main() waits and sleeps, so it runs in a worker of its own and the page stays free.
LDFLAGS := -O2 -pthread $(PORTS) -lidbfs.js -sPROXY_TO_PTHREAD -sPTHREAD_POOL_SIZE=5 -sINITIAL_MEMORY=536870912 \
	-sSTACK_SIZE=1048576 -sDEFAULT_PTHREAD_STACK_SIZE=1048576 -sENVIRONMENT=web,worker -sFORCE_FILESYSTEM \
	-sEXPORTED_RUNTIME_METHODS=FS,IDBFS,addRunDependency,removeRunDependency -sEXIT_RUNTIME=1 $(EXTRA_LINK)

all: $(DIST)/uqm.js $(DIST)/index.html $(DIST)/sw.js $(DIST)/hd/index.html packs

$(OUT)/%.o: $(SRC)/%.c Makefile
	@mkdir -p $(@D)
	@echo "CC $*.c"
	@emcc $(CFLAGS) -MMD -MP -c $< -o $@

$(DIST)/uqm.js: $(OBJECTS) Makefile
	@mkdir -p $(DIST)
	@echo "LINK $@"
	@emcc $(LDFLAGS) $(OBJECTS) -o $@

$(DIST)/index.html $(DIST)/sw.js $(DIST)/hd/index.html: $(DIST)/%: site/%
	@mkdir -p $(@D)
	cp $< $@

# The game reads its content straight out of zip files, already compressed images among them.
PACKS := base hd voices
packs: $(DIST)/packs.json
# From the names and checksums of the files in each, as the zip files themselves differ from build to build
$(DIST)/packs.json: $(PACKS:%=$(DIST)/%.uqm) $(DIST)/uqm.js
	(echo "\"engine\": \"$$(cat $(DIST)/uqm.js $(DIST)/uqm.wasm | sha256sum | cut -c1-16)\""; for p in $(PACKS); do echo "\"$$p\": \"$$(unzip -v $(DIST)/$$p.uqm | awk '$$7 ~ /^[0-9a-f]{8}$$/ {print $$7, $$8, $$9}' | LC_ALL=C sort | sha256sum | cut -c1-16)\""; done) | paste -sd, | sed 's/.*/{&}/' > $@
BASE := base menu.key uqm.key uqm.rmp gamecontrollerdb.txt
$(DIST)/base.uqm: $(shell find $(BASE:%=$(CONTENT)/%) -type f | sed 's/ /\\ /g')
	@mkdir -p $(DIST)
	@rm -f $@
	cd $(CONTENT) && zip -q -r -9 -X "$(abspath $@)" $(BASE)
$(DIST)/hd.uqm: $(shell find $(CONTENT)/addons/mm-hd art -type f | sed 's/ /\\ /g')
	@mkdir -p $(DIST)
	@rm -f $@
	cd $(CONTENT)/addons && zip -q -r -1 -X "$(abspath $@)" mm-hd
	cd art && zip -q -r -1 -X "$(abspath $@)" mm-hd # Our own art, over the original's
$(DIST)/voices.uqm: $(shell find $(CONTENT)/addons/mm-3dovoice -type f | sed 's/ /\\ /g')
	@mkdir -p $(DIST)
	@rm -f $@
	cd $(CONTENT)/addons && zip -q -r -0 -X "$(abspath $@)" mm-3dovoice

# Draws art/ anew, only needed after a change to the script.
art:
	python3 tools/draw_art.py $(CONTENT)/addons/mm-hd $(CONTENT)/base art/mm-hd

clean:
	rm -rf $(OUT) $(DIST)

.PHONY: all packs art clean
-include $(OBJECTS:.o=.d)
