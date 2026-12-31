/* Loaded into Doofas by start.exe. The file of the game is not changed, only its copy in memory:
 *
 * - The dinosaur is where the mouse is. The game holds the mouse in the middle of the screen and
 *   moves the dinosaur by as much as the mouse moves away from there. So the two never are at the
 *   same place, and with a mouse that only knows places, as in a virtual machine or a tablet,
 *   nothing moves at all.
 * - Escape leaves the game, which has no way out of its own.
 *
 * The addresses are those of the only version there is; if something else is there, that part is
 * left as it was. They were found in the game's engine, Multimedia Fusion 2. */
#include <windows.h>

static char *game; /* where the program is in memory */
#define AT(address) (game + (address) - 0x400000)
#define NUMBER(place) (*(int *)(place))
#define FASTEST 48 /* the most the dinosaur moves at once, or it would jump over walls */

static int limit(int v) { return v > FASTEST ? FASTEST : v < -FASTEST ? -FASTEST : v; }

/* What the engine knows about an object: its place is that of one corner of its picture, the left
 * one when the dinosaur looks to the right, and the right one when it looks to the left. */
#define X(object) NUMBER((object) + 0x4c)
#define Y(object) NUMBER((object) + 0x54)
#define CORNER(object) NUMBER((object) + 0x58) /* where that corner is in the picture */
#define WIDTH(object) NUMBER((object) + 0x60)
#define HALF 31 /* from the corner to the middle of the dinosaur */
#define DOWN 26

/* How far the middle is to the right of the corner. When the dinosaur turns around, it changes
 * sides, so the place changes too, and the dinosaur itself stays where it is. */
static int middle(char *object) {
  static char *before;
  static int side;
  int now = 2 * CORNER(object) > WIDTH(object) ? -HALF : HALF;
  if (object == before) X(object) += side - now;
  before = object;
  return side = now;
}

/* The engine's movement by the mouse. It adds the two numbers at 0x150 to the object's place. */
static void move(char *object) {
  char *running = *(char **)AT(0x4b39d4);
  ((void (*)(void))AT(0x42b0d0))(); /* puts the mouse's place in the level there, as in the menus */
  NUMBER(running + 0x150) = limit(NUMBER(running + 0x150) - middle(object) - X(object));
  NUMBER(running + 0x154) = limit(NUMBER(running + 0x154) - DOWN - Y(object));
  ((void (*)(char *))AT(0x42fcd0))(object);
  middle(object);
}

/* Nobody holds the mouse in the middle any more */
static BOOL WINAPI leave_mouse(int x, int y) { (void)x; (void)y; return TRUE; }

static BOOL WINAPI peek(MSG *message, HWND window, UINT first, UINT last, UINT remove) {
  BOOL there = PeekMessageW(message, window, first, last, remove);
  if (there && message->message == WM_KEYDOWN && message->wParam == VK_ESCAPE)
    PostMessageW(GetAncestor(message->hwnd, GA_ROOT), WM_CLOSE, 0, 0);
  return there;
}

static void put(void *place, void *value) {
  DWORD before;
  if (!VirtualProtect(place, sizeof value, PAGE_EXECUTE_READWRITE, &before)) return;
  memcpy(place, &value, sizeof value);
  VirtualProtect(place, sizeof value, before, &before);
}

/* Have the program call something of ours instead of a function of Windows */
static void instead(const char *name, void *ours) {
  IMAGE_NT_HEADERS *head = (void *)(game + ((IMAGE_DOS_HEADER *)game)->e_lfanew);
  IMAGE_IMPORT_DESCRIPTOR *library = (void *)(game + head->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_IMPORT].VirtualAddress);
  for (; library->Name; library++) {
    IMAGE_THUNK_DATA *names = (void *)(game + library->OriginalFirstThunk), *calls = (void *)(game + library->FirstThunk);
    for (; names->u1.AddressOfData; names++, calls++)
      if (!IMAGE_SNAP_BY_ORDINAL(names->u1.Ordinal) &&
          !strcmp((char *)((IMAGE_IMPORT_BY_NAME *)(game + names->u1.AddressOfData))->Name, name)) put(&calls->u1.Function, ours);
  }
}

BOOL WINAPI DllMain(HINSTANCE self, DWORD why, void *unused) {
  (void)self; (void)unused;
  if (why != DLL_PROCESS_ATTACH) return TRUE;
  game = (char *)GetModuleHandleW(NULL);
  instead("PeekMessageW", peek);
  IMAGE_NT_HEADERS *head = (void *)(game + ((IMAGE_DOS_HEADER *)game)->e_lfanew);
  if (head->OptionalHeader.SizeOfImage < 0x100000) return TRUE;
  /* where the engine notes which function moves the object, and the start of the other two */
  if (*(char **)AT(0x42fc21) == AT(0x42fcd0) && !memcmp(AT(0x42fcd0), "\x55\x8b\xec\x83\xec\x08", 6) &&
      !memcmp(AT(0x42b0d0), "\x55\x8b\xec\x83\xec\x28", 6)) {
    put(AT(0x42fc21), move);
    instead("SetCursorPos", leave_mouse);
  }
  return TRUE;
}
