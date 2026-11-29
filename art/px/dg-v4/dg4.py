import sys
sys.path.insert(0, '.')
from pal4 import PAL
# DG v4 (owner 29 Nov 18:02: Gemini reference sheet; light robe, bigger head). 32 x 48, written by hand, one character per pixel.
R = [
 # 0123456789012345678901234567890 1
  "................................",  # 0
  "..............0000..............",  # 1 bun
  ".............0HhhH0.............",  # 2
  ".............0HHhH0.............",  # 3
  "............0eEEee0.............",  # 4 red cord
  "..........00HHHHHH000...........",  # 5
  ".........0HHHhhhHHHHH0..........",  # 6 hair cap
  "........0HHhhHHHHHHHHH0.........",  # 7
  "........0HHHHHHHHHHHHH0.........",  # 8
  "........0HHSSSHHSSSSHH0.........",  # 9 fringe parts
  "........0HSSSSSSSSSSsH0.........",  # 10
  "........0HShhSSShhSsHH0.........",  # 11 brows
  "........0HS00SSS00SsHH0.........",  # 12 eyes
  "........0HSW0SSSW0SskH0.........",  # 13 catchlights
  ".........0SSSSSSSSskk0..........",  # 14 cheeks
  ".........0SSSSkkSSskk0..........",  # 15 mouth
  "..........0kSSSSSskk0...........",  # 16 chin
  "...........00kkkkk00............",  # 17 neck
  "..........0WWWWwwwWv0...........",  # 18 scarf
  "........00UWWwwwwwvvR00.........",  # 19 shoulders
  ".......0UUUUwvRRRRRwvRr0........",  # 20 cross collar, scarf tail on the chest
  ".......0UURRwvqURRrrwvrr0.......",  # 21
  "......0UUR0WvRUqRrrrr0vwr0......",  # 22 arms apart from the torso
  "......0URR0wvRURqrrrq0rvwv0.....",  # 23 back scarf tail flies
  "......0URr0RRRRRrqrrq0rr0v0.....",  # 24
  "......0URr0RRRRRrrqqq0rr0.......",  # 25
  ".....0UURr0RRRRRrrrqq0rrr0......",  # 26
  "..0000SSss0EEEeeeeedd0Ssk0......",  # 27 hand on the scroll; sash; back hand
  "0LLlpPSSkPPPPppPoeddd0kk0.......",  # 28 scroll with the blade out of its end
  "0llloPskkoopoooo0eeEd0..........",  # 29
  "..0000000000000d0dEEd0..........",  # 30 sash knot tails
  "........0RRRRRrr0Ee0rq0.........",  # 31 skirt
  ".......0URRRRRrrrdd0rq0.........",  # 32
  ".......0URRRRRrrrrrrqq0.........",  # 33
  "......0UURRRRRrrrrrrqqq0........",  # 34
  "......0URRRRrRRrrrrqrqq0........",  # 35
  "......0eeeeeeeeeeeeeeed0........",  # 36 hem
  ".......0TTTTt000ttttt0..........",  # 37 trousers
  ".......0TTTTt0.0tttt0...........",  # 38
  "........0TTTt0.0tttt0...........",  # 39
  "........0WwwvwW0wwvw0...........",  # 40 leg wraps
  "........0wWwvw00wwvw0...........",  # 41
  "........0WwwvW00wWvw0...........",  # 42
  "........0wwwvw00wwvw0...........",  # 43
  ".......0BBBBbb00BBbb0...........",  # 44 shoes
  "......0BBBBBbb00BBBbb0..........",  # 45
  "......0bbbbbbb00bbbbbb0.........",  # 46
  ".......0000000..000000..........",  # 47
]
G = [r.ljust(32, '.')[:32] for r in R]
bad = [i for i, r in enumerate(R) if len(r) != 32]
if __name__ == '__main__':
    from PIL import Image
    print('rows not 32 wide:', bad)
    im = Image.new('RGBA', (32, 48))
    for y, r in enumerate(G):
        for x, ch in enumerate(r):
            if ch != '.': im.putpixel((x, y), tuple(int(PAL[ch][1][i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    im.save('draft4.png')
    c = Image.new('RGBA', (32 + 40, 52), (168, 101, 82, 255)); c.alpha_composite(im, (2, 2))
    ref = Image.open('idle34.png'); ref = ref.resize((int(ref.width * 46 / ref.height), 46), Image.LANCZOS); c.alpha_composite(ref, (38, 3))
    c.resize((c.width * 8, c.height * 8), Image.NEAREST).save('view4.png')
