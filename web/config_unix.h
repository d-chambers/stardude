/* Browser configuration. The Makefile includes this first, so that a src/config_unix.h
 * left by the game's own build, which has the same guard, changes nothing. */
#ifndef CONFIG_UNIX_H_
#define CONFIG_UNIX_H_

#define CONTENTDIR "/content"
/* Kept in the browser's IndexedDB, see site/index.html */
#define USERDIR "/megamod/"
#define CONFIGDIR USERDIR
#define MELEEDIR "${UQM_CONFIG_DIR}/teams/"
#define SAVEDIR "${UQM_CONFIG_DIR}/save/"
#define SCRSHOTDIR "${UQM_CONFIG_DIR}/screenshots/"

/* What Emscripten's C library has. readdir_r and strupr come from port.c. */
#define HAVE_SETENV
#define HAVE_STRCASECMP_UQM
#define HAVE_GETOPT_LONG
#define HAVE_ISWGRAPH
#define HAVE_WCHAR_T
#define HAVE_WINT_T
#define HAVE__BOOL

#endif
