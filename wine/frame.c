/* Loaded into Xwayland with LD_PRELOAD, when the game plays in a small window.
 *
 * Xwayland calls its window "Xwayland on :2" and doesn't say which app it belongs to. This gives
 * it the name of the game (FRAME_TITLE) and of its menu entry (FRAME_APP), for the icon. It also
 * keeps the window from being resized, because the game's picture would stay as it is. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdlib.h>

enum { RESIZE = 1 << 1, FULLSCREEN = 1 << 3 }; /* libdecor's names: LIBDECOR_ACTION_... */

static const char *wanted(const char *name, const char *otherwise) {
  const char *value = getenv(name);
  return value && *value ? value : otherwise;
}

void libdecor_frame_set_title(void *frame, const char *title) {
  void (*real)(void *, const char *) = dlsym(RTLD_NEXT, "libdecor_frame_set_title");
  void (*unset)(void *, int) = dlsym(RTLD_NEXT, "libdecor_frame_unset_capabilities");
  if (real) real(frame, wanted("FRAME_TITLE", title));
  if (unset) unset(frame, RESIZE | FULLSCREEN);
}

void libdecor_frame_set_app_id(void *frame, const char *app) {
  void (*real)(void *, const char *) = dlsym(RTLD_NEXT, "libdecor_frame_set_app_id");
  if (real) real(frame, wanted("FRAME_APP", app));
}
