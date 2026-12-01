# Hit effects: reference study (1 Dec 2026 10:29, owner: "/cocolito /pixel-vfx look for similar game for effect")
Status: research only, nothing drawn. References are for technique (timing, shape, layering); no effect is copied from any game.

## What we need effects for
Eleven suit basic attacks (PX43 法甲 approved, PX48 the rest), the glyph flash (PX49) already sits above the attacker. Missing: what happens AT THE TARGET (hit spark, hit flash, hit-stop) and on release for shots.
- Cuts: 法 sword (approved arc smear), 儒 cut, 农 hoe.
- Shots: 儒 arrow, 墨 bolt (muzzle flash done), 纵横 token, 杂 orb, 阴阳 dark and light orbs, 名 wheel (out and back).
- Open hand: 道 (water wave done).

## Similar games found (searched 1 Dec; looked at by text only, no image measured)
| Game | Why it is similar | What to study | Fit with our rules |
|---|---|---|---|
| Otherworld Legends (战魂铭人, ChillyRoom, 2020) | Top-down pixel brawler with kung fu heroes, mixes 2D and 3D pixel art, built for phones first | Melee hit sparks, combo finishers, how effects stay readable on a phone screen | Closest match on view, genre and platform |
| Wandering Sword (逸剑风云决, 2023) | Wuxia, pixel characters in 3D scenes (Unreal 4), described by its makers as pixel art plus modern effects | Martial-arts flavour, skill timing and layout around pixel figures | Its effects are high-resolution over pixel figures. Our rule is one pixel grid and no semi-transparent pixels, so we take timing and layout only |
| Hero's Adventure: Road to Passion (大侠立志传, 2023) | Pixel wuxia RPG | Martial-arts move language | Same note as Wandering Sword |
| Eiyuden Chronicle (2024) | 2D sprites billboarded in 3D scenes (as our rooms) | How sprites and effects sit in 3D depth | Large sprites; layout only |
| Hyper Light Drifter (2016) | Top-down pixel action, melee-first | Restraint: short, sharp hits; about 4 frames of pause when a dash connects | Pure pixel; good fit |
| Children of Morta (2019) | Top-down pixel action RPG | Its makers used high-resolution dynamic lights over pixel art, on purpose | The opposite of our one-grid rule: a contrast, not a model |
| Arifureta Rebellion Soul (your chibi look) | Chibi pixel characters | Nothing found on its effects in text; needs footage | Unknown until measured |

## Numbers from published combat-feel guides (60 fps)
- Hit-stop, attacker and target both frozen: light weapon 2-3 frames, medium (sword, bow) 4-6, heavy 6-10. Light jab 2-4 frames; heavy 6-10; boss supers 12-18.
- Hit flash: target drawn pure white for 2 frames; crits 4 frames plus a brief 1.0 to 1.1 to 1.0 scale-up; tints for resisted (blue) or healed (green).
- Slash shape: one smooth crescent along the swing, head thicker than the tapered tail, few stray pixels; the full shape lasts only 1-2 frames.
- Smear: one per melee hit (a second only on charged ones), about two colours; past three they stop reading at about 320 x 180.
- Sparks: 3-8 debris pixels on a light hit; bigger bursts only for kills; halve melee particles when shots are on screen.
- Shake: melee 4-8 frames short and fast; only from blows near the player; never stacked from every enemy.
- Sound: the hit sound starts on the same frame as the hit-stop; contact, freeze, flash peak and sound within one frame of each other.
- Effects never cover the silhouette or the face (also pixel-vfx rule 6).

## MEASURED from his four screen recordings (1 Dec 11:16)
Sources: 111004 and 111104 = Otherworld Legends shorts (portrait), 111526 = Hyper Light Drifter gameplay (landscape), 111345 = mostly browsing (an Otherworld review and Wandering Sword thumbnails: too small to measure). All four were captured at 30 unique frames per second (half the 60 fps frames are repeats), so times below are +-17-33 ms. YouTube scaling blurs single pixels; sizes are +-1 px. The recordings and frames stay out of the repo (other studios' footage).

Hyper Light Drifter (frames 1612-1636 of 111526, reduced to its native about 480 x 270 by area; the screen showed it at 3.975x):
- The drifter is about 26 px tall.
- Sword slash: ONE flat colour (cyan, measured mean #54fbf9 under compression), no outline, no gradient, hard edges. A crescent 46 x 33 px = 1.8x the character's height wide, 13 px thick in the middle, tapering to about 7 at the tail. Full shape for 2 frames (about 34 ms), a thinner trailing piece for 1 frame, then gone: about 50 ms in all.
- Enemy hit: the whole enemy turns pure white for 1 frame (#f6f4f9 measured), then a solid red silhouette (#ef0506) for about 33 ms, then normal. No sparks, no particles on a plain hit.
- Every effect sits on the game's own pixel grid, 1-2 flat colours.

Otherworld Legends (frames 197-212, 345-384 and 462-477 of 111104; 1-40 of 111004):
- Normal hit: a white-hot core burst for 33-67 ms (1-2 captured frames), measured as white-pixel share across 761 frames (10 bursts found).
- Heavy and skill hits: 165-266 ms bursts plus a camera zoom-punch (in about 100 ms, back by about 200 ms) and a red splat banner behind the damage number.
- A Chinese sound word (嘣, 啪叽) appears AT THE IMPACT: white fill, thick black outline, tilted, with speed lines; about 0.65x the character's height; stays about 730 ms (frames 350-372) and fades over the last 200 ms.
- Bosses flash as a tinted silhouette (red, black) when hit; arrows leave a long white streak about 1.5x a character's height.
- Its bursts are soft glows (semi-transparent, off the pixel grid): this part breaks our one-grid, no-semi-alpha rule, so only its timing and the sound-word idea are usable.

Compared with ours: our glyph flash (PX49) is 18 px on a 64 px sprite (about 0.36x the visible character), above the ATTACKER, 400 ms. Otherworld's sound word is about 0.65x, at the IMPACT, about 730 ms. Hyper Light Drifter's slash is wider than our 法甲 arc smear relative to the body (1.8x height against about 1.1x, our number from PX43, to be re-measured before the sample).

## Proposed plan (needs the owner's go)
1. Measure first: footage of Otherworld Legends and Hyper Light Drifter hits. The session cannot download game images, so this needs his screenshots or a screen recording (phone is fine). Measure: spark size against the character, frames per spark, colours, flash length.
2. Render pixelfx candidates (MIT, github patch-gg/pixelfx) per family: impacts (cuts), projectile impacts (shots), water (道), shadow/holy (阴/阳). Bake by pixel-vfx rule 2(b): hard alpha 0.5, snap to each suit's own ramp, orphan merge, 0 semi-alpha. Size at the peak frame against our 64 px champions, never upscaled.
3. ONE sample: 法甲's approved cut landing on a guard 卒, with a 2-frame white flash, a medium hit-stop and the spark, at play size in the hall (GIF). Wait for approval, then the other ten.
4. Hit-stop and flash are game code (CONFIG values, one per weapon weight): they go into the game batch.
