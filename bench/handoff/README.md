# The handoff test

Does a correction you give one agent reach another one?

1. An agent got 20 corrections ([corrections.txt](corrections.txt)) and saved them with the skill.
2. A fresh agent, which never saw them, got 20 other jobs ([tasks.txt](tasks.txt)) with the same skill: [with.json](with.json).
3. Another fresh agent got the same 20 jobs without it: [without.json](without.json).
4. `python3 check.py` counts how many answers follow your corrections.

Result: **18 of 20** with the brain, **1 of 20** without.

All three agents ran on the same small language model. Between steps 1 and 2 the number of rules shown on every task went from 5 to 8.

The two misses: "three options at most" wasn't found for the gift ideas, and the brain didn't know that Maria Reyes is the boss.
