# DG redraw (owner 29 Nov 17:30: redraw in klad; faults list 17:29). One 32 x 48 grid, one character per pixel, written by hand.
import sys, json
PAL = {
 '0': ('ink', '#1e1620'),
 'S': ('skin-1', '#f0d2b4'), 's': ('skin-2', '#d8ae90'), 'k': ('skin-3', '#b8876c'),
 'H': ('hair-1', '#2e2a38'), 'h': ('hair-2', '#4a4558'),
 'R': ('robe-1', '#6e7c95'), 'r': ('robe-2', '#4d5772'), 'q': ('robe-3', '#343a52'), 'Q': ('robe-4', '#262a3e'),
 'E': ('sash-1', '#c4492f'), 'e': ('sash-2', '#96322a'), 'd': ('sash-3', '#64221f'),
 'W': ('scarf-1', '#f4f0e6'), 'w': ('scarf-2', '#e6dcc4'), 'v': ('scarf-3', '#b8aa8e'),
 'T': ('trouser-1', '#6a5d52'), 't': ('trouser-2', '#4e443e'),
 'B': ('shoe-1', '#4a4046'), 'b': ('shoe-2', '#2e2830'),
 'P': ('scroll-1', '#e2c98e'), 'p': ('scroll-2', '#bc9a5e'), 'o': ('scroll-3', '#7b633c'),
 'L': ('blade-1', '#dfe4ec'), 'l': ('blade-2', '#8f99aa'),
}
G = [
"................................",  # 0
"...............000..............",  # 1 topknot
"..............0HhH0.............",  # 2
"..............0eEe0.............",  # 3 red cord
"............0HHHHHH0............",  # 4
"...........0HHhhHHHH0...........",  # 5
"..........0HHhhHHHHHH0..........",  # 6
"..........0HHHHHHHhHH0..........",  # 7 fringe
"..........0HSSSSSsHHH0..........",  # 8 forehead
"..........0HHHSHHsHHH0..........",  # 9 brows
"..........0SS0S00skHH0..........",  # 10 eyes
"..........0SS0S0WskHH0..........",  # 11 catchlight
"..........0SSSSSSskHH0..........",  # 12
"...........0SSkSskHH0...........",  # 13 mouth
"............0SskkkH0............",  # 14 chin
"...........0WWwwwv0H0...........",  # 15 scarf at the neck
"........0RRrWwwwvrrrwv0.........",  # 16 scarf tail over the back shoulder
".......0RRRrWvrrrrqwvq0.........",  # 17
".......0RRrrWvrrrrqqv0q0........",  # 18 back arm (x21-23)
".......0RRrqWvrrrrqqQ0rq0.......",  # 19
".......0RRrqRvrrrrqqQ0rq0.......",  # 20
"......0RRRrqRrrrrqqQQ0rq0.......",  # 21
"......0RRRr0RrrrrqqQQ0rq0.......",  # 22 front sleeve widens
".....0RRRrr0RrrrqqqQQ0rq0.......",  # 23
"..00000SSs00000000QQ0rqq0.......",  # 24 front hand on the scroll
"0LlpPPSSskPPPPppo0QQ0rqq0.......",  # 25 scroll top, blade
"0llooPskkoPPpppoo0QQ0kSk0.......",  # 26 scroll lower half, back hand
"..00000000000000eeQ0.0k0........",  # 27
"....0eEEEEeeeeeeedd0............",  # 28 sash
".....0dEEdeeeeeeddd0............",  # 29 knot
"......0EeRRrrrrqqQQ0............",  # 30 sash tails
".....0RREdRrrrrqqQQ0............",  # 31
".....0RRRrRrrrrqqqQQ0...........",  # 32 skirt: lit left panel, mid, one fold, shade right
"....0RRRrRrrrrqrqqQQ0...........",  # 33
"....0RRRrrrrrrqrqqQQQ0..........",  # 34
"...0RRRrrrrrrrqrqqqQQ0..........",  # 35
"...0eeeeeeeeeeeeeeeed0..........",  # 36 hem
"....0TTTtt0...0tttt0............",  # 37 legs: front leg forward, back leg two steps darker
"....0TTTtt0...0tttt0............",  # 38
".....0TTTt0...0tttt0............",  # 39
".....0TTTt0....0ttt0............",  # 40
".....0wwwv0....0wvv0............",  # 41 leg wraps
".....0wwwv0....0wvv0............",  # 42
".....0TTvt0....0ttt0............",  # 43
"....0BBBBb0...0BBBb0............",  # 44 shoes
"...0BBBBbb0..0BBBbb0............",  # 45
"...0bbbbbbb0.0bbbbbb0...........",  # 46
"....0000000...000000............",  # 47
]
G = [r.ljust(32, '.')[:32] for r in G]
if __name__ == '__main__':
    from PIL import Image
    im = Image.new('RGBA', (32, 48))
    for y, r in enumerate(G):
        for x, ch in enumerate(r):
            if ch != '.': im.putpixel((x, y), tuple(int(PAL[ch][1][i:i+2], 16) for i in (1, 3, 5)) + (255,))
    im.save(sys.argv[1] if len(sys.argv) > 1 else 'draft.png')
