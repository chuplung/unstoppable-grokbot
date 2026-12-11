#!/bin/sh
# Follow GROKBOT.md on a clean Linux machine, the way a Bot would.
# Takes the commands from the page itself, so the page can't drift from what works.
set -eu
PAGE="$(dirname "$0")/../GROKBOT.md"
block() { awk -v want="$1" '/^```bash/{n++; on=(n==want); next} /^```/{on=0} on' "$PAGE"; }
brain() { python3 /workspace/unstoppable/brain.py "$@"; }

rm -rf /workspace/unstoppable /workspace/brain
if [ "${1:-git}" = git ]; then block 1 | sh -e; else block 2 | sh -e; fi
block 3 | sh -e | tee /tmp/doctor
grep -q "All good" /tmp/doctor
grep -q "Shared by all Bots: yes" /tmp/doctor

# one Bot learns, another one knows
brain --help >/dev/null
brain learn "Prices in euros" --wrong "dollars" --when "invoice bill price cost money pay" --bot one
brain start "write a bill for Tom" --bot two | grep -q "Prices in euros"

# cut off before the first step, then picked up by another Bot
brain save "Compare six hotels in Lisbon" --next "check Alma, then the other five" --bot one
brain start "continue with the hotels" --bot two | grep -q "check Alma"
brain resume | grep -q "check Alma"

# a pack for a job
brain pack founder --add --skip 12 | grep -q "Added 11"
brain start "write the monthly investor update" --bot two | grep -q "one ask"
brain pack founder --remove | grep -q "Removed 11"

# moving in, and the page
printf 'rule | Short answers | reply message text write\n' > /tmp/notes.txt
brain move /tmp/notes.txt | grep -q "Moved 1"
brain page
test -s /workspace/brain/brain.html
echo "Setup works."
