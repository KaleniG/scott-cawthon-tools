import os
p=os.path.expanduser('~/Projects/scott-cawthon-tools/android/android/controls.c')
s=open(p).read()
if 'pad.tap = (b[6]' in s: raise SystemExit('already done')
def sub(a,b):
    global s
    assert a in s, a[:70]; s=s.replace(a,b,1)
i=s.index('/* Keyboard, mouse'); j=s.index(' * Built without a C library')
s=s[:i]+'''/* Mouse, keyboard and gamepad for games that only know a touchscreen.
 *
 * Runs inside the Android machine. It takes over QEMU's keyboard and mouse, gets the
 * gamepad from gamepad.c over a serial line, and touches the screen where the cursor is.
 * The game itself is not changed.
 *
'''+s[j:]
i=s.index('/* ── where things are on the screen'); j=s.index('/* ── output')
s=s[:i]+'''#define SIZE 32767          /* range of the touchscreen, both ways */
static int asp_w = 1280, asp_h = 720;

'''+s[j:]
sub('enum { DRIVE, SHOOT, POINT, FINGERS };','enum { POINT, FINGERS };')
sub('static struct { int up, down, left, right, space, ctrl; } key;','static struct { int up, down, left, right, press, ctrl; } key;')
sub('static struct { int dx, dy, ax, ay, fire, tap, back, hatx, haty; } pad;\nstatic int aim_x = 1000, aim_y = 0; /* last direction, for the fire button */','static struct { int tap, back, x, y; } pad;')
sub('    case KEY_SPACE: key.space = v; break;','    case KEY_SPACE: case KEY_ENTER: case KEY_KPENTER: key.press = v; break;')
i=s.index('static float root('); j=s.index('/* The gamepad: gamepad.c')
s=s[:i]+s[j:]
sub('''    pad.dx = (signed char)b[1] * 10; pad.dy = (signed char)b[2] * 10;
    pad.ax = (signed char)b[3] * 10; pad.ay = (signed char)b[4] * 10;
    pad.hatx = (b[5] >> 1 & 1) - (b[5] & 1); pad.haty = (b[5] >> 3 & 1) - (b[5] >> 2 & 1);
    pad.fire = b[6] & 1; pad.tap = b[6] >> 1 & 1;''','''    /* The cross, or the left stick pushed at least halfway */
    pad.x = (b[5] >> 1 & 1) - (b[5] & 1); pad.y = (b[5] >> 3 & 1) - (b[5] >> 2 & 1);
    if (!pad.x) pad.x = ((signed char)b[1] > 50) - ((signed char)b[1] < -50);
    if (!pad.y) pad.y = ((signed char)b[2] > 50) - ((signed char)b[2] < -50);
    pad.tap = (b[6] | b[6] >> 1) & 1;''')
sub("/* The gamepad's cross moves Android's own cursor","/* The arrow keys and the gamepad's cross move Android's own cursor")
sub('  int step, x, y;\n  if (!pad.hatx && !pad.haty) { since = 0; return; }','  int step, x, y, dx = pad.x + key.right - key.left, dy = pad.y + key.down - key.up;\n  if (!dx && !dy) { since = 0; return; }')
sub('  if (pad.hatx && pad.haty && step > 3) step = 3;','  if (dx && dy && step > 3) step = 3;')
sub('limit(cursor_x + pad.hatx * step','limit(cursor_x + dx * step'); sub('limit(cursor_y + pad.haty * step','limit(cursor_y + dy * step')
sub('  unsigned looked = 0, tapped = 0, landed = 0, driven = 0;\n  int i, tapping = 0;','  unsigned looked = 0;\n  int i;')
sub('int which[DEVICES], n = 0, dx, dy, ax, ay, shoot = 0, tx = 0, ty = 0;','int which[DEVICES], n = 0;')
i=s.index('    /* Driving */'); j=s.index('    /* Pointing with the mouse')
s=s[:i]+s[j:]
i=s.index('    /* Pointing with the mouse'); j=s.index('    send_fingers();')
s=s[:i]+'''    move_cursor(t);
    finger[POINT].down = mouse.left || pad.tap || key.press;
    finger[POINT].x = mouse.x; finger[POINT].y = mouse.y;

'''+s[j:]
open(p,'w').write(s)
