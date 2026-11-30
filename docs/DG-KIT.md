# DG's kit and the champion skill pick (batch PX2; design note)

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
