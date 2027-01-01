/* Loaded into the game by start.exe. The file of the game is not changed, only its copy in memory.
 *
 * In games made with Multimedia Fusion 2, an object can be moved by the mouse: here, it is
#{dinosaur
 * the dinosaur.
#}
#{no-dinosaur
 * the game's own mouse pointer.
#}
 * The engine holds the real mouse in the middle of the screen and moves the object by as much as
 * the mouse moves away from there. With a mouse that only knows places, as in a virtual machine
 * or on a tablet, nothing moves at all. This puts the object where the mouse is instead.
#{dinosaur
 *
 * Also, Escape leaves the game, which has no way out of its own.
#}
 *
 * The functions of the engine are found by how they begin. If they aren't there, nothing is
 * changed. */
#include <windows.h>

#define NUMBER(place) (*(int *)(place))

/* What the engine knows about an object, and about the running level */
#define X(object) NUMBER((object) + 0x4c)
#define Y(object) NUMBER((object) + 0x54)
#define MOUSE_X(running) NUMBER((running) + 0x150)
#define MOUSE_Y(running) NUMBER((running) + 0x154)

static void (*engine_move)(char *); /* adds the two numbers above to the object's place */
static void (*engine_mouse)(void);  /* puts the mouse's place in the level there, as in the menus */
static char **engine_running;
#{dinosaur

/* Its place is that of one corner of its picture, the left one when it looks to the right, and the
 * right one when it looks to the left. */
#define CORNER(object) NUMBER((object) + 0x58) /* where that corner is in the picture */
#define WIDTH(object) NUMBER((object) + 0x60)
#define HALF 31 /* from the corner to the middle of the dinosaur */
#define DOWN 26
#define FASTEST 48 /* the most it moves at once, or it would jump over walls */

static int limit(int v) { return v > FASTEST ? FASTEST : v < -FASTEST ? -FASTEST : v; }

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
#}

static void move(char *object) {
  char *running = *engine_running;
  engine_mouse();
#{dinosaur
  MOUSE_X(running) = limit(MOUSE_X(running) - middle(object) - X(object));
  MOUSE_Y(running) = limit(MOUSE_Y(running) - DOWN - Y(object));
  engine_move(object);
  middle(object);
#}
#{no-dinosaur
  MOUSE_X(running) -= X(object);
  MOUSE_Y(running) -= Y(object);
  engine_move(object);
#}
}

/* Nobody holds the mouse in the middle any more */
static BOOL WINAPI leave_mouse(int x, int y) { (void)x; (void)y; return TRUE; }
#{dinosaur

static BOOL WINAPI peek(MSG *message, HWND window, UINT first, UINT last, UINT remove) {
  BOOL there = PeekMessageW(message, window, first, last, remove);
  if (there && message->message == WM_KEYDOWN && message->wParam == VK_ESCAPE)
    PostMessageW(GetAncestor(message->hwnd, GA_ROOT), WM_CLOSE, 0, 0);
  return there;
}
#}

static void put(void *place, void *value) {
  DWORD before;
  if (!VirtualProtect(place, sizeof value, PAGE_EXECUTE_READWRITE, &before)) return;
  memcpy(place, &value, sizeof value);
  VirtualProtect(place, sizeof value, before, &before);
}

static IMAGE_NT_HEADERS *head(char *program) { return (void *)(program + ((IMAGE_DOS_HEADER *)program)->e_lfanew); }

/* Have the program call something of ours instead of a function of Windows */
static void instead(char *program, const char *name, void *ours) {
  IMAGE_IMPORT_DESCRIPTOR *library = (void *)(program + head(program)->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_IMPORT].VirtualAddress);
  for (; library->Name; library++) {
    IMAGE_THUNK_DATA *names = (void *)(program + library->OriginalFirstThunk), *calls = (void *)(program + library->FirstThunk);
    for (; names->u1.AddressOfData; names++, calls++)
      if (!IMAGE_SNAP_BY_ORDINAL(names->u1.Ordinal) &&
          !strcmp((char *)((IMAGE_IMPORT_BY_NAME *)(program + names->u1.AddressOfData))->Name, name)) put(&calls->u1.Function, ours);
  }
}

/* The only place in the program's code with these bytes; "?" stands for any byte */
static char *find(char *program, const char *bytes, int length) {
  IMAGE_SECTION_HEADER *code = IMAGE_FIRST_SECTION(head(program));
  char *from = program + code->VirtualAddress, *to = from + code->Misc.VirtualSize - length, *found = NULL;
  for (char *at = from; at < to; at++) {
    int i = 0;
    while (i < length && (bytes[i] == '?' || at[i] == bytes[i])) i++;
    if (i < length) continue;
    if (found) return NULL;
    found = at;
  }
  return found;
}
#define FIND(program, bytes) find(program, bytes, sizeof bytes - 1)

BOOL WINAPI DllMain(HINSTANCE self, DWORD why, void *unused) {
  (void)self; (void)unused;
  if (why != DLL_PROCESS_ATTACH) return TRUE;
  char *program = (char *)GetModuleHandleW(NULL);
#{dinosaur
  instead(program, "PeekMessageW", peek);
#}
  char *moves = FIND(program, "\x55\x8b\xec\x83\xec\x08\x53\x56\x8b\x75\x08\x57\x83\xbe\x40\x01\0\0\0\x8b\x5e\x08\x8b\x4e\x4c\x8b\x46\x54");
  char *mouse = FIND(program, "\x55\x8b\xec\x83\xec\x28\xa1????\x33\xc5\x89\x45\xfc\x8b\x15????\x56\x66\x83\xba\x34\x04\0\0\x02");
  if (!moves || !mouse) return TRUE;
  /* where the engine notes that this function moves the object: mov [edi+0xc0], moves */
  char note[] = "\xc7\x87\xc0\0\0\0....";
  memcpy(note + 6, &moves, 4);
  char *noted = find(program, note, 10);
  if (!noted) return TRUE;
  engine_move = (void (*)(char *))moves;
  engine_mouse = (void (*)(void))mouse;
  engine_running = *(char ***)(mouse + 18);
  put(noted + 6, move);
  instead(program, "SetCursorPos", leave_mouse);
  return TRUE;
}
