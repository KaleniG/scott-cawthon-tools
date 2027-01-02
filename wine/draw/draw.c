/* Loaded into the game by start.exe. The file of the game is not changed, only its copy in memory.
 *
 * The engine of this game (Multimedia Fusion 1.5) draws each picture in memory, and then copies every
 * place where something has changed to the screen, one by one. With Wine, each of these copies takes
 * as long as a whole picture, because Wine shows all of the enlarged screen again. With thirty small
 * things moving, the game is in slow motion; when you walk, everything moves, and the engine copies
 * the whole picture at once, which is fast. So this makes one copy out of all those of a picture. */
#define CINTERFACE
#define INITGUID
#include <windows.h>
#include <ddraw.h>

static IDirectDrawSurface *screen; /* what is seen */
static IDirectDrawSurface *from;   /* where the picture is that has to go there, or NULL */
static RECT changed;               /* the part of it that has changed */

static typeof(((IDirectDrawSurfaceVtbl *)0)->Blt) blt;
static typeof(((IDirectDrawSurfaceVtbl *)0)->BltFast) blt_fast;
static typeof(((IDirectDrawSurfaceVtbl *)0)->GetDC) get_dc;
static typeof(((IDirectDrawSurfaceVtbl *)0)->Lock) lock;
static typeof(((IDirectDrawSurfaceVtbl *)0)->Release) release;
static typeof(((IDirectDraw2Vtbl *)0)->CreateSurface) create_surface;
static typeof(DirectDrawCreate) *create;

static void show(void) {
  IDirectDrawSurface *picture = from;
  if (!picture) return;
  from = NULL;
  blt(screen, &changed, picture, &changed, DDBLT_WAIT, NULL);
}

static HRESULT WINAPI our_blt(IDirectDrawSurface *to, RECT *there, IDirectDrawSurface *picture, RECT *here, DWORD how, DDBLTFX *more) {
  if (from && from != picture) show();
  if (to == screen && picture && there && here && !more && !(how & ~DDBLT_WAIT) && EqualRect(there, here) && !IsRectEmpty(here)) {
    if (from) UnionRect(&changed, &changed, here); else changed = *here;
    from = picture;
    return DD_OK;
  }
  show();
  return blt(to, there, picture, here, how, more);
}

/* Before anything else happens to the pictures, and when the game looks for news from Windows, which
 * it does between two pictures, the last one has to be on the screen. */
static HRESULT WINAPI our_blt_fast(IDirectDrawSurface *to, DWORD x, DWORD y, IDirectDrawSurface *picture, RECT *here, DWORD how) {
  show();
  return blt_fast(to, x, y, picture, here, how);
}
static HRESULT WINAPI our_get_dc(IDirectDrawSurface *to, HDC *dc) { show(); return get_dc(to, dc); }
static HRESULT WINAPI our_lock(IDirectDrawSurface *to, RECT *where, DDSURFACEDESC *what, DWORD how, HANDLE event) {
  show();
  return lock(to, where, what, how, event);
}
static ULONG WINAPI our_release(IDirectDrawSurface *which) {
  show();
  ULONG left = release(which);
  if (!left && which == screen) screen = NULL;
  return left;
}
static BOOL WINAPI our_peek(MSG *news, HWND window, UINT first, UINT last, UINT how) {
  show();
  return PeekMessageA(news, window, first, last, how);
}

static void put(void *place, void *value) {
  DWORD before;
  if (!VirtualProtect(place, sizeof value, PAGE_EXECUTE_READWRITE, &before)) return;
  memcpy(place, &value, sizeof value);
  VirtualProtect(place, sizeof value, before, &before);
}

/* One of the functions of DirectDraw, which has them in tables */
#define INSTEAD(table, name, theirs, ours) do { if ((table)->name != (ours)) { (theirs) = (table)->name; put(&(table)->name, (void *)(ours)); } } while (0)

static HRESULT WINAPI our_create_surface(IDirectDraw2 *draw, DDSURFACEDESC *what, IDirectDrawSurface **surface, IUnknown *outer) {
  HRESULT result = create_surface(draw, what, surface, outer);
  if (FAILED(result)) return result;
  IDirectDrawSurfaceVtbl *table = (void *)(*surface)->lpVtbl;
  INSTEAD(table, Blt, blt, our_blt);
  INSTEAD(table, BltFast, blt_fast, our_blt_fast);
  INSTEAD(table, GetDC, get_dc, our_get_dc);
  INSTEAD(table, Lock, lock, our_lock);
  INSTEAD(table, Release, release, our_release);
  if ((what->dwFlags & DDSD_CAPS) && (what->ddsCaps.dwCaps & DDSCAPS_PRIMARYSURFACE)) { show(); screen = *surface; }
  return result;
}

static HRESULT WINAPI our_create(GUID *card, IDirectDraw **draw, IUnknown *outer) {
  IDirectDraw2 *newer;
  HRESULT result = create(card, draw, outer);
  if (SUCCEEDED(result) && SUCCEEDED(IDirectDraw_QueryInterface(*draw, &IID_IDirectDraw2, (void **)&newer))) {
    INSTEAD((IDirectDraw2Vtbl *)newer->lpVtbl, CreateSurface, create_surface, our_create_surface);
    IDirectDraw2_Release(newer);
  }
  return result;
}

static FARPROC WINAPI our_address(HMODULE library, const char *name) {
  FARPROC found = GetProcAddress(library, name);
  if (!found || IS_INTRESOURCE(name) || strcmp(name, "DirectDrawCreate")) return found;
  create = (void *)found;
  return (FARPROC)(void *)our_create;
}

/* Have the program call something of ours instead of a function of Windows */
static void instead(char *program, const char *library, const char *name, void *ours) {
  void *theirs = (void *)GetProcAddress(GetModuleHandleA(library), name);
  IMAGE_NT_HEADERS *head = (void *)(program + ((IMAGE_DOS_HEADER *)program)->e_lfanew);
  IMAGE_IMPORT_DESCRIPTOR *part = (void *)(program + head->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_IMPORT].VirtualAddress);
  for (; part->Name; part++)
    for (IMAGE_THUNK_DATA *call = (void *)(program + part->FirstThunk); call->u1.Function; call++)
      if ((void *)call->u1.Function == theirs) put(&call->u1.Function, ours);
}

BOOL WINAPI DllMain(HINSTANCE self, DWORD why, void *unused) {
  (void)self; (void)unused;
  char *engine = (char *)GetModuleHandleA("cncs232.dll");
  if (why != DLL_PROCESS_ATTACH || !engine) return TRUE;
  instead(engine, "kernel32.dll", "GetProcAddress", (void *)our_address);
  instead((char *)GetModuleHandleA(NULL), "user32.dll", "PeekMessageA", (void *)our_peek);
  instead(engine, "user32.dll", "PeekMessageA", (void *)our_peek);
  return TRUE;
}
