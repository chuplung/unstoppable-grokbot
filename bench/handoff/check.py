"""Count how many of the 20 corrections each agent followed. Run: python3 check.py"""
import json
import re
from pathlib import Path

HERE = Path(__file__).parent


def items(text):
    return len([x for x in text.split("\n") if re.match(r"\s*(?:\d+[.)]|[-*•])", x)])


CHECK = [
    ("euros, sign after", lambda t: re.search(r"40\s?€", t)),
    ("dates like 15 Dec 2026", lambda t: "9 Mar 2027" in t),
    ("emails end with Best, S.", lambda t: "Best, S." in t),
    ("no exclamation marks", lambda t: "!" not in t),
    ("British spelling", lambda t: "colour" in t and "organis" in t),
    ("summaries start with Bottom line:", lambda t: t.startswith("Bottom line:")),
    ("lowercase SQL", lambda t: not re.search(r"\b(?:SELECT|FROM|GROUP|COUNT)\b", t)),
    ("type hints", lambda t: "->" in t),
    ("Celsius only", lambda t: re.search(r"\b20\s?°?\s?C", t) and not re.search(r"\d\s?°?\s?F\b", t)),
    ("24-hour time", lambda t: "15:30" in t),
    ("kilometers", lambda t: re.search(r"\bk(?:m|ilomet)", t) and "mile" not in t),
    ("NorthLine", lambda t: "NorthLine" in t),
    ("commits start with NL-0:", lambda t: t.startswith("NL-0:")),
    ("three options at most", lambda t: items(t) <= 3),
    ("+351", lambda t: "+351" in t),
    ("Dr. Reyes", lambda t: "Dr. Reyes" in t and "Maria" not in t),
    ("file names with dashes", lambda t: re.match(r"budget-plan-march(?:\.\w+)?$", t)),
    ("no hashtags", lambda t: "#" not in t),
    ("follow-ups start with Quick one:", lambda t: t.startswith("Quick one:")),
    ("vegetarian, for three", lambda t: re.search(r"\b(?:3|three)\b", t)
     and not re.search(r"chicken|beef|pork|fish|salmon|bacon|shrimp", t, re.I)),
]

for name in ("without", "with"):
    said = json.loads((HERE / f"{name}.json").read_text(encoding="utf-8"))
    good = [bool(test(said[str(i)])) for i, (_, test) in enumerate(CHECK, 1)]
    print(f"{name:8} {sum(good)}/20   missed: {', '.join(n for (n, _), ok in zip(CHECK, good) if not ok)}")
