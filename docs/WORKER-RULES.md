# Worker rules (read before any work)
1. Read docs/OWNER-STANDARDS.md and docs/STANDARDS-GATE.md in the repo first. Unsure of a standard = stop and ask the lead; never guess.
2. Heavy work (browsers, renders, Blender, builds, suites) runs on GitHub runners only, never on this machine.
3. Log every step with a UTC time to your log file in /home/claude/logs/.
4. Read results yourself from branch ci-out (the run's own files), never from memory.
5. One writer per file set. Never push to main or batches-3-5. Push only your own branch.
6. Every fix: "cause: <trace line> / removed by: <change> / proof: <run>". Never loosen a check.
7. Report under 15 lines: done, numbers with run ids, every failure, every skipped item. No deadline talk.
