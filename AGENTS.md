# For coding agents

The same brain works here, on this computer instead of GrokBot's.

1. `git clone --depth 1 https://github.com/chuplung/unstoppable-grokbot ~/.unstoppable`
2. `python3 ~/.unstoppable/brain.py doctor` (the last line must be `All good.`)
3. Copy `skill/SKILL.md` into your skills folder as `unstoppable/SKILL.md`, and in
   it replace `/workspace/unstoppable` with `~/.unstoppable` and `/workspace/brain`
   with `~/.brain`.
4. Ask the user before editing their instructions file. If they agree, add:
   "Before any real task use the unstoppable skill. When I correct you, save the
   lesson with it."

Working on this repo: `python3 -m unittest discover -s tests` must pass. Python 3.9+,
standard library only, no network calls.
