# The Assassin Run: design note (owner go 29 Nov 2026 10:48 Brunei; proposal, one page)

Owner, 29 Nov 10:04: the character art is bad; try pixel art; surroundings lacking; ONE character through the game, the other suits as opponents; an assassin after Kaymuse makes more sense for Qin.
Owner, 29 Nov 10:48: "use klad to do the pixel character and improve the building" (= go for the sample below, not for a build).

## Hook
You are the assassin from Yan (Jing Ke anchor; original character, own name TBD). You carry a map scroll to the court of Empress Kaymuse; the dagger is rolled inside it (图穷匕见). The palace is out to get you: every hall, guard, decree and fire targets the one intruder (jam theme).

## Loop
Enter the palace -> cross halls, one per school -> each hall's court champion (one of the nine 甲 suits) fights you with that school's kit -> beat them and take one of their skills (skill transfer kept) -> her decrees change the rules between halls -> the palace burns wing by wing behind you -> the core: the Tiger Demon, then Kaymuse. Her closing line stands: the winner becomes the next statue.

## Carries over (built)
Palace room graph, doors and previews, room build/detach; dynamic combat camera (CONFIG.PAL_FRAME); decrees and their bags; 皇家 guards and 反贼 rebels; the burning (40 s wing, 5 s warning, fairness monitor); Tiger Demon fight; the nine kits as champion movesets; skill transfer; loading cards, pools, perf gates.

## Dropped
Royale bot brain as a player model (kept only as champion AI), leader/crown, bounty, plates, Royal Rumble mode.

## Art route (to prove with ONE sample first)
- Characters: hand-placed pixel sprites drawn in klad (pixel layers, palette-locked). Native hero height 48 px for 1.8 m.
- Play size from CONFIG: pitch 40 deg, CAM_DIST 14 m, close 0.75x, FOV 50 -> a standing figure is about 114 px (wide) to 152 px (close) tall on a 1080p screen. Sample is drawn as a 640x360 scene shown at 3x (hero 144 px).
- Known cost: the dynamic zoom gives non-integer pixel scales. Fix if approved: render the 3D scene into a low-resolution target (640x360 class) with nearest-neighbour upscale, so sprites and halls share one pixel size at every zoom.
- Sprites need facings and frames: 4 or 8 directions x idle/run/attack/hit per character. Mirror left/right to halve it.
- Building: halls get floor pattern, lacquer columns, mural band, bronze 鼎, and fire/smoke/char where a wing burns (what the 29 Nov panel found missing).

## Open owner questions (after the sample)
1. Pixel look approved or not.
2. Halls: pixel textures on the existing 3D rooms (low-res render) vs fully drawn 2D rooms.
3. Assassin's name and look (sample: grey-blue travelling robe, red sash, scroll; distinct from the black-lacquer champions).
