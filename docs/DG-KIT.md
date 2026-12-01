# PX46 design note (1 Dec 2026 08:58): DG writes; suits give upgrades, not skills. PROPOSAL, nothing built
Owner 1 Dec 08:58: "change again let DG attack, skill ult to be calligraphy and poetry inspired. brush stroke for it. defeat suit only allow him to choose increase range and power or other".
What this REPLACES (owner's own earlier decisions, changed by him): 29 Nov 13:1x "every champion he beats gives him one of its skills" (rules 3 and 5 below: the empty Q, W, R slots and the skill pick), and 1 Dec 01:30 "keep 2 taken skills" with the glyph on a taken skill. DG never uses a suit's skill now, so DG never flashes a glyph; the glyph flash stays for the nine suits' own attacks.
What stays: DG is not a suit; nine champions as opponents; the 8 s credit window (rule 5's condition) and rule 6; the pick menu pauses the game (dt 0); the dash on Space.

## The frame (lead's proposal, owner to confirm)
- Calligraphy: the Eight Principles of 永 (永字八法), the eight basic strokes: 侧 dot, 勒 horizontal, 努 vertical, 趯 hook, 策 rising, 掠 long left-falling, 啄 short left-falling, 磔 right-falling.
- Poetry: 荆轲's 易水歌 (Warring States, recorded in the 史记): 风萧萧兮易水寒，壮士一去兮不复还. Its second line has eight characters, one per stroke of 永.
- DG's weapon stays the dagger from the map scroll (图穷匕见); the dagger is his brush.

## Kit (values are the current CONFIG.DG_KIT numbers unless marked NEW)
1. Attack (unchanged numbers: range 1.8 m, 0.45 s, 7 damage): each stab writes one stroke, three in turn: 掠, 啄, 磔 (the PX45 shader strokes rise, fall, dash, renamed; art exists as a sample, not approved).
2. Skill, key E = today's Map Dagger (lunge up to 4 m, stab radius 1.2 m, 35 damage, 8 s cooldown, ignores armour), written as 勒: one long horizontal stroke laid along the lunge, with the pressed end where he lands. Same numbers, new look. Name from the poem: 一去 ("once gone").
3. Ult, key R, NEW: 不复还 ("no return"). He writes 永 in eight strokes around himself, about 1.6 s; each stroke hits foes in its path; the eighth (磔) is the heavy one. The eight characters 壮士一去兮不复还 are written one per stroke. Charged by landing hits, like the suits' charge ults. Numbers to be set by the duel probe (tests/probe-dg-duel.mjs) so that DG with 0 upgrades wins about half of the nine duels; NOT guessed here.
4. Dash on Space: unchanged (movement only). ASSUMED kept; the owner named attack, skill and ult.

## Upgrades: the pick after a suit falls (replaces the skill pick)
- Same trigger and menu as rule 5 (DG's damage within 8 s, game paused, 3 cards, click or keys 1/2/3, 44 px targets). Nine suits = at most nine picks.
- Cards 1 and 2 are always offered; card 3 is one of the "other" three in turn:
  - 长锋 Long Tip (a long-tipped brush): +12 % range on attack, skill and ult.
  - 重墨 Heavy Ink: +12 % damage on attack, skill and ult.
  - 疾书 Swift Hand: attack 12 % faster.
  - 飞白 Flying White: the stroke's dry tail carries on: a stab also hits the next foe behind the first, at half damage.
  - 余墨 Ink Remains: the ult charges 15 % faster.
- Each card can be taken 3 times (the menu shows 1/3, 2/3, 3/3; a full card is replaced by another). Three picks of one card = x1.36, under the 1.4x cap in the standards.
- Fairness: no upgrade changes a champion's tells; champions do not scale with DG's picks (to be checked by the bot sweep at several skill levels once built).

## Art and tech consequences
- Skill and ult strokes: klad maps + shaders/ink_stroke.frag (the PX45 route). One sample each (勒, then 永) before the rest.
- Range upgrades lengthen the strokes: 3 variants x 4 lengths as maps, or one map stretched along the stroke by the shader. Not decided; measure both when the art is approved.
- Characters for the ult: Cubic 11 (OFL-1.1, checked in PX42) baked as pixel bitmaps, or written as real strokes with klad (heavier, closer to the idea). Owner's call after a sample.
- Game batch (after the design is confirmed): remove the Q, W, R slots from DG's HUD, the skill-pick cards and their TEXT keys; add the upgrade state, cards and TEXT keys; R ult; checks that change on purpose are listed in that batch, with mutation tests.

## Owner 1 Dec 09:02: "yes to all" (A, B, C below are DECIDED: the 永 ult with the poem, the five cards at +12 % x3, the skill = Map Dagger restyled)
- A. The ult idea (永 in eight strokes with the poem's eight characters), or another.
- B. The five cards and "+12 %, 3 times each", or other cards.
- C. Skill = the existing Map Dagger restyled (cheapest), or a new skill.

# (older, partly superseded by PX46 above) DG's kit and the champion skill pick (batch PX2; design note)

Owner decisions (29 Nov 2026, do not reopen):
- 13:01: the selection shows only the Burning Palace (Royal Rumble leaves the menu); DG is not one of the nine suits (no school pick, no "Your school: ... suit").
- 13:1x: DG starts with a basic attack and a dash; every champion he beats gives him one of its skills, and he CHOOSES which one in a menu. All nine champions stay as opponents.

- 1 Dec 01:30-01:3x (owner): DG can only keep 2 taken skills or ultimates. After a defeat he chooses between 3 cards (the defeated suit's skills and ultimate, detailed). With 2 held, a new pick shows his 2 held skills and he chooses which one the new card replaces, or skips the new card. Glyph flash: DG's dagger and dash have none; a skill or ultimate he took from a suit flashes that suit's glyph when he uses it. NOT BUILT (game batch after the art; rule 5 below is the old 3-slot version).
- 1 Dec 07:18 (owner, confirmed): glyph flash "only the nine suits and only when he use suit".

## Rules
1. Menu: one mode, the Burning Palace. Royal Rumble stays in the code behind CONFIG (off), so its checks can still run through the test hooks.
2. No school select in the player's flow. The run starts with DG at the palace entrance room (an outer court or gate room, never a school hall; the shortest route to the core stays at least 5 rooms).
3. DG's kit (CONFIG.DG_KIT, one comment line per value): a basic dagger attack (short range, fast) and a dash. Q, W and R start empty: the buttons show an empty slot and do nothing.
4. Nine champions: one bot per school (all nine), each in its own hall, using its existing kit and brain.
5. Skill pick: when a champion dies and DG dealt it damage in the last CONFIG.DG_KIT.creditS seconds (8 s), the game pauses (dt 0, nothing runs) and a menu shows that champion's three skills (Q, W, R) as cards: the skill name, the slot, one line of what it does, and "replaces <name>" if DG already holds a skill in that slot. DG picks one with a click or tap (44 px targets) or keys 1/2/3; the skill goes into its own slot (a Q skill into Q). Closing without a pick is not possible (one pick per champion). Then play resumes.
6. A champion that dies with no DG credit (fire, guards, another champion) gives no pick.
7. The core opens when all nine champions are down (was: when the player is the last suit).
8. HUD: "DG" in place of the school line; skill buttons show the held skill's name or the empty slot.
9. Every string from TEXT keys (a missing key fails a test).

## Not in PX2 (next)
- Champions preferring DG as their target (today they keep the royale brain and also fight each other).
- DG's own animation frames (run, attack, hit, death) and the champions' pixel sprites.
- Balance of DG's basic attack against nine kits.

## Panel notes (premortem)
- Player: "If a champion dies to the fire after I wore it down, I lose the pick." Answer: credit window 8 s from DG's last hit, not the last hit itself.
- Critic: "Picking R first makes every run the same." Answer: allowed; the slot rule means DG can never hold two Q skills, so each run has at most three skills from up to three champions' slots; balance is the next batch.
- QA: the menu pauses time; checks must wait on the menu's open state, not the clock; tests keep the old pickSchool hook for the kit checks.

# PX6: 图穷匕见 "Map Dagger", DG's own strike (owner 29 Nov 14:57: "if [DG is not balanced] give him a skill based on the assassin of Emperor Qin")
Measured first (probe tests/probe-dg-duel.mjs, DG on the test autopilot with dagger only, 1 v 1 in his start room, run 46238106239):
DG beats 法 yinyang 杂 名 纵横 (5 of 9, 8-37 hp left) and loses to 儒 (champion left at 56 hp), 道 (10), 墨 (30), 农 (16).
Verdict: not balanced (the armoured and counter kits beat a bare dagger), so DG gets one own skill from the story of 荆轲:
the map of 督亢 is unrolled before the king and the dagger rolled inside it appears (图穷匕见), then the lunge.
Rules:
1. Key E (phone: a button beside Dash); DG's own like the dash, never a Q/W/R slot, so a champion pick never replaces it.
2. A lunge of up to range m toward the cursor (desktop) or his facing, like the dash (walls, rails and the void stop it), then a stab around where he lands.
3. The blade finds the gap: the stab ignores armour (pierce: the target's armour tier does not reduce it; other damage-taken effects still apply).
4. (Dropped in the same batch: an ambush bonus on a champion not targeting DG. Champions target DG on sight since PX4, so it almost never applied; the duel numbers below did not use it.)
5. Every value in CONFIG.DG_KIT.strike; every string from TEXT.
Panel notes:
- Critic: "One skill that fixes armour makes every run open with E." Answer: yes, it is his signature; the cooldown keeps the dagger his main damage.
- Player: "Ambush rewards entering a hall unseen." Answer: champions see DG on entering (PX4), so it never fired: dropped.
- QA: the duel probe re-runs with the autopilot using E when ready and in reach; numbers are tuned once from it, then fixed.
