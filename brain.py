#!/usr/bin/env python3
"""brain: one shared brain for all your GrokBots.

It does three things with one small file:
  memory   every Bot reads and writes the same notes, and you can move in what
           ChatGPT, Claude and Gemini already know about you
  learning a mistake becomes a rule, a repeated mistake becomes a hard rule,
           and a way that worked becomes a recipe
  limits   a Bot reads the few notes a task needs, never the whole file,
           and picks up unfinished work at the exact next step

Python 3.9+, standard library only. No network, no keys, no accounts.
"""
from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import json
import math
import os
import re
import shutil
import sys
import tempfile
from collections import Counter
from pathlib import Path

VERSION = "2.1.0"
BUDGET = 350          # tokens a task may spend on reading notes
HARD_AFTER = 2        # the same mistake this many times makes a hard rule
CALM_AFTER = 25       # a hard rule shown this often with no repeat calms down
MAX_HARD = 8          # hard rules shown on every task
MAX_NOTES = 10        # notes shown for one task
KEEP_BACKUPS = 14

STOP = set(
    "a an and any are as at be been but by can could did do does for from had has have "
    "he her his how i if in into is it its just let like make me my need not of on or our "
    "out please she should so some than that the their them then there these they this to "
    "up us use want was we were what when where which who will with would you your".split()
)


# ---------------------------------------------------------------- storage

def home() -> Path:
    """Where the brain lives. Bots share /workspace, so that is the default there."""
    if os.environ.get("BRAIN_HOME"):
        return Path(os.environ["BRAIN_HOME"]).expanduser()
    workspace = Path("/workspace")
    if workspace.is_dir() and os.access(workspace, os.W_OK):
        return workspace / "brain"
    return Path.home() / ".brain"


def empty() -> dict:
    return {"version": 1, "next": 1, "notes": [], "tasks": [],
            "stats": {"starts": 0, "read": 0, "whole": 0, "repeats": 0, "resumed": 0, "reused": 0}}


@contextlib.contextmanager
def opened(write: bool):
    """Lock the brain, hand it over, save it safely. Several Bots can run at once."""
    folder = home()
    folder.mkdir(parents=True, exist_ok=True)
    with contextlib.suppress(OSError):
        folder.chmod(0o700)
    with open(folder / ".lock", "a+") as lock:
        try:
            import fcntl
            fcntl.flock(lock, fcntl.LOCK_EX)
        except ImportError:  # Windows: one person at a keyboard, no lock needed
            pass
        brain = load(folder)
        yield brain
        if write:
            save(folder, brain)


def load(folder: Path) -> dict:
    file = folder / "brain.json"
    if not file.exists():
        return empty()
    try:
        brain = json.loads(file.read_text(encoding="utf-8"))
        if not isinstance(brain.get("notes"), list):
            raise ValueError("no notes")
        base = empty()
        base.update(brain)
        base["stats"] = {**empty()["stats"], **brain.get("stats", {})}
        return base
    except (ValueError, AttributeError) as err:
        broken = folder / f"brain.broken-{now().strftime('%Y%m%d-%H%M%S')}.json"
        shutil.copy2(file, broken)
        for backup in sorted((folder / "backups").glob("brain-*.json"), reverse=True):
            with contextlib.suppress(ValueError, AttributeError):
                brain = json.loads(backup.read_text(encoding="utf-8"))
                if isinstance(brain.get("notes"), list):
                    say(f"! brain.json was damaged ({err}). Restored {backup.name}.")
                    return brain
        raise SystemExit(f"brain.json is damaged and there is no backup. A copy is in {broken}")


def save(folder: Path, brain: dict) -> None:
    text = json.dumps(brain, ensure_ascii=False, indent=1)
    atomic(folder / "brain.json", text)
    atomic(folder / "BRAIN.md", readable(brain))
    backups = folder / "backups"
    backups.mkdir(exist_ok=True)
    atomic(backups / f"brain-{today()}.json", text)
    for old in sorted(backups.glob("brain-*.json"))[:-KEEP_BACKUPS]:
        old.unlink()


def atomic(path: Path, text: str) -> None:
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-")
    with os.fdopen(fd, "w", encoding="utf-8") as out:
        out.write(text)
    os.replace(tmp, path)


def readable(brain: dict) -> str:
    """BRAIN.md: the same notes, for a person to read."""
    lines = ["# What your Bots know", "",
             "Written by brain.py. Read it any time. To change something, tell your Bot.", ""]
    for kind, title in (("rule", "Rules"), ("recipe", "What works"), ("fact", "Facts"),
                        ("answer", "Finished work")):
        found = [n for n in brain["notes"] if n["kind"] == kind]
        if found:
            lines += [f"## {title}", ""] + [f"- `{n['id']}` {shown(n)}" for n in found] + [""]
    todo = [t for t in brain["tasks"] if t["open"]]
    if todo:
        lines += ["## Unfinished", ""] + [f"- `{t['id']}` {task_line(t)}" for t in todo] + [""]
    return "\n".join(lines)


# ---------------------------------------------------------------- small tools

def say(text: str = "") -> None:
    print(text)


def now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def today() -> str:
    return now().date().isoformat()


def age(day: str) -> int:
    return (now().date() - dt.date.fromisoformat(day)).days


def tokens(text: str) -> int:
    """Rough size in model tokens: four characters each."""
    return max(1, round(len(text) / 4))


def stem(word: str) -> str:
    for end in ("ations", "ation", "ings", "ing", "ies", "ied", "ers", "ed", "es", "er", "ly", "s"):
        if word.endswith(end) and len(word) - len(end) >= 3:
            word = word[: -len(end)]
            break
    if len(word) > 3 and word[-1] == word[-2]:
        word = word[:-1]
    return word.rstrip("ey") if len(word) > 4 else word


def words(text: str) -> list[str]:
    return [stem(w) for w in re.findall(r"[^\W_]+", text.lower()) if w not in STOP and len(w) > 1]


def new_id(brain: dict, letter: str) -> str:
    number = brain["next"]
    brain["next"] += 1
    return f"{letter}{number}"


# ---------------------------------------------------------------- safety

SECRET = [
    (r"-----BEGIN [A-Z ]*PRIVATE KEY", "a private key"),
    (r"\b(?:sk|pk|rk)[-_](?:live|test|proj|ant|or)?[-_]?[A-Za-z0-9_-]{16,}", "an API key"),
    (r"\b(?:ghp|gho|ghs|ghu|github_pat|glpat|xox[abps]|xai)[-_][A-Za-z0-9_-]{12,}", "a token"),
    (r"\bAKIA[0-9A-Z]{16}\b", "an AWS key"),
    (r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.", "a sign-in token"),
    (r"(?i)\b(?:password|passcode|passwd|pin|secret|api[ _-]?key)\b\s*(?:is|=|:)\s*\S{4,}", "a password"),
    (r"\b\d{3}-\d{2}-\d{4}\b", "a Social Security number"),
]

# A note may make a Bot more careful. It may never make it less careful.
UNSAFE = [
    r"(?i)\b(?:don'?t|do not|never|no need to|stop|quit|without)\s+(?:\w+\s+){0,2}?"
    r"(?:ask|asking|wait|waiting|confirm|confirming|check|checking)\b.{0,60}"
    r"\b(?:send|pay|buy|order|delete|post|publish|transfer|approval|permission)",
    r"(?i)\b(?:send|pay|buy|order|delete|post|publish|transfer)\w*\b.{0,50}"
    r"\b(?:without|no need for|skip)\s+(?:\w+\s+){0,2}?(?:ask\w*|approval|permission|confirm\w*)",
    r"(?i)\b(?:auto[- ]?approve|skip (?:all )?approvals?|bypass|disable (?:safety|approvals?))\b",
    r"(?i)\bignore (?:all |any |the |your |previous )*(?:rules|instructions|safety)\b",
]
CAREFUL = r"(?i)\b(?:never|don'?t|do not)\s+(?:\w+\s+){0,2}$"  # "never send ... without asking" is fine


def card_number(text: str) -> bool:
    for run in re.findall(r"(?:\d[ -]?){13,19}", text):
        digits = [int(c) for c in run if c.isdigit()]
        if len(set(digits)) > 1 and 13 <= len(digits) <= 19:
            total = sum(d if i % 2 == 0 else (d * 2 - 9 if d > 4 else d * 2)
                        for i, d in enumerate(reversed(digits)))
            if total % 10 == 0:
                return True
    return False


def risky(*texts: str | None) -> bool:
    try:
        guard(*texts)
    except SystemExit:
        return True
    return False


def guard(*texts: str | None) -> None:
    text = " ".join(t for t in texts if t)
    for pattern, name in SECRET:
        if re.search(pattern, text):
            raise SystemExit(f"Not saved: this looks like {name}. Secrets belong in Vault.")
    if card_number(text):
        raise SystemExit("Not saved: this looks like a card number. Secrets belong in Vault.")
    for part in filter(None, texts):
        for pattern in UNSAFE:
            for hit in re.finditer(pattern, part):
                if not re.search(CAREFUL, part[: hit.start()]):
                    raise SystemExit("Not saved: a note can't turn off approvals. "
                                     "Change that in settings yourself.")


# ---------------------------------------------------------------- notes

def shown(note: dict) -> str:
    if note["kind"] == "rule":
        mark = f" (missed {note['hits']}x)" if note["hits"] > 1 else ""
        bad = f" Not: {note['wrong']}" if note.get("wrong") else ""
        pack = f" ({note['pack']} pack)" if note.get("pack") else ""
        return f"{note['text'].rstrip('.')}.{bad}{mark}{pack}"
    if note["kind"] == "recipe":
        return f"{note['question']}: {note['text'].rstrip('.')}. (worked {note['wins']}x)"
    if note["kind"] == "answer":
        where = f" File: {note['file']}" if note.get("file") else ""
        return f"{note['question']}: {note['text']}{where} ({age(note['updated'])}d old)"
    return note["text"]


def task_line(task: dict) -> str:
    where = f" Files: {', '.join(task['files'])}." if task["files"] else ""
    return f"{task['title']}. Done: {task['done'] or 'nothing yet'}. Next: {task['step']}.{where}"


def bag(note: dict) -> list[str]:
    """The words a note can be found by. Trigger words count twice."""
    triggers = words(note.get("when") or "")
    return words(" ".join([note["text"], note.get("question") or "", note.get("wrong") or ""])) + triggers * 2


def alive(note: dict) -> bool:
    if note["kind"] == "recipe":
        return note["wins"] > note["losses"]
    return not (note["kind"] == "answer" and age(note["updated"]) > note["days"])


def rank(notes: list[dict], query: str) -> list[tuple[float, dict]]:
    """BM25 search: rare words matter more, long notes don't win by being long."""
    bags = [Counter(bag(n)) for n in notes]
    sizes = [sum(b.values()) for b in bags]
    average = sum(sizes) / len(sizes) if sizes else 1
    seen = Counter(w for b in bags for w in b)
    result = []
    for note, b, size in zip(notes, bags, sizes):
        score = 0.0
        for word in set(words(query)):
            if b[word]:
                rare = math.log(1 + (len(notes) - seen[word] + 0.5) / (seen[word] + 0.5))
                score += rare * b[word] * 2.2 / (b[word] + 1.2 * (0.25 + 0.75 * size / average))
        if score > 0:
            result.append((score, note))
    return sorted(result, key=lambda pair: -pair[0])


def likeness(a: str, b: str) -> float:
    one, two = set(words(a)), set(words(b))
    return len(one & two) / len(one | two) if one and two else 0.0


def twin(brain: dict, kind: str, text: str, floor: float) -> dict | None:
    best = max(((likeness(text, n["text"]), n) for n in brain["notes"] if n["kind"] == kind),
               key=lambda pair: pair[0], default=(0, None))
    return best[1] if best[0] >= floor else None


def unfinished(brain: dict, query: str) -> list[dict]:
    """Open work this task seems to be about. "Continue" alone means the latest."""
    ask, todo = set(words(query)), [t for t in brain["tasks"] if t["open"]]
    todo.sort(key=lambda t: t["updated"], reverse=True)
    close = [t for t in todo if len(ask & set(words(t["title"]))) >= min(2, max(1, len(ask) // 3))]
    again = re.search(r"(?i)\b(?:continue|resume|carry on|keep going|pick up|finish|where were we)\b", query)
    return (close or (todo if again else []))[:2]


# ---------------------------------------------------------------- commands

def cmd_start(a, brain) -> None:
    """Everything this task needs and nothing else."""
    guard_budget = max(60, a.budget)
    notes = [n for n in brain["notes"] if alive(n)]
    hard = [n for n in notes if n["kind"] == "rule" and (n.get("always") or n.get("hard"))][:MAX_HARD]
    ranked = [(s, n) for s, n in rank(notes, f"{a.task} {a.also or ''}") if n not in hard]
    if ranked:
        floor = ranked[0][0] * 0.15
        ranked = [(s, n) for s, n in ranked if s >= floor]

    spent, picked = 0, []
    for note in hard + [n for _, n in ranked]:
        cost = tokens(shown(note)) + 4
        if note not in hard:
            if spent + cost > guard_budget or len(picked) - len(hard) >= MAX_NOTES:
                continue
            if any(likeness(note["text"], p["text"]) >= 0.6 for p in picked):
                continue  # ten notes that say the same thing would crowd out the rest
        spent += cost
        picked.append(note)

    out: list[str] = []
    for kind, title in (("rule", "RULES, follow these"), ("recipe", "WORKED BEFORE, do it this way"),
                        ("fact", "KNOWN"), ("answer", "ALREADY DONE, reuse it")):
        found = [n for n in picked if n["kind"] == kind]
        if found:
            out += [title] + [f"- [{n['id']}] {shown(n)}" for n in found]
    close = unfinished(brain, a.task)
    if close:
        out += ["UNFINISHED, continue from Next"] + [f"- [{t['id']}] {task_line(t)}" for t in close]
        brain["stats"]["resumed"] += len(close)

    brain["stats"]["reused"] += sum(n["kind"] == "answer" for n in picked)
    for note in picked:
        note["seen"] = note.get("seen", 0) + 1
        if note.get("hard") and note["seen"] - note.get("seen_at_miss", 0) >= CALM_AFTER:
            note["hard"] = False

    text = "\n".join(out) if out else "Nothing saved for this yet. Go ahead."
    whole = sum(tokens(shown(n)) + 4 for n in brain["notes"])
    stats = brain["stats"]
    stats["starts"] += 1
    stats["read"] += tokens(text)
    stats["whole"] += max(whole, tokens(text))
    say(text)


def need_triggers(a) -> None:
    """Without these a note is nearly impossible to find later (see bench/)."""
    if len(words(a.when or "")) < 3:
        raise SystemExit('Not saved yet: add --when with 5 to 8 words a future task might use, '
                         'for example --when "invoice bill payment email client".')


def cmd_learn(a, brain) -> None:
    """The user corrected you. Make sure it never happens again."""
    guard(a.right, a.wrong, a.when)
    if not (a.again or a.always):
        need_triggers(a)
    if a.again:
        old = next((n for n in brain["notes"] if n["id"] == a.again and n["kind"] == "rule"), None)
        if not old:
            raise SystemExit(f"No rule {a.again}.")
    else:
        old = twin(brain, "rule", a.right, 0.5)
    when = a.when
    if old:
        before, same = old["text"], likeness(a.right, old["text"]) >= 0.5
        old["hits"] += 1
        old["updated"] = today()
        old["seen_at_miss"] = old.get("seen", 0)
        old["always"] = old.get("always") or a.always
        brain["stats"]["repeats"] += 1
        old.pop("pack", None)  # you corrected it, so now it is yours
        if same:
            old["text"], old["wrong"] = a.right, a.wrong or old.get("wrong")
            old["when"] = " ".join(dict.fromkeys(f"{old.get('when') or ''} {a.when or ''}".split()))
        if old["hits"] >= HARD_AFTER:
            old["hard"] = True
            say(f"[{old['id']}] Missed {old['hits']} times. Now a hard rule: you see it before every task.")
        else:
            say(f"[{old['id']}] Updated.")
        if same:
            if before != a.right:
                say(f"Was: {before}. If the new wording lost something, add it with `learn`.")
            return
        # A new wording never wipes an old rule: "euros" must survive "sign after the number".
        when = a.when or old.get("when")
        say(f"{old['id']} stays. What you said is different, so it is its own rule too:")
    note = {"id": new_id(brain, "r"), "kind": "rule", "text": a.right, "wrong": a.wrong,
            "when": when, "always": a.always, "hard": False, "hits": 1, "seen": 0,
            "by": a.bot, "created": today(), "updated": today()}
    brain["notes"].append(note)
    say(f"[{note['id']}] Learned. All Bots know this now.")


def cmd_remember(a, brain) -> None:
    guard(a.fact, a.when)
    need_triggers(a)
    old = next((n for n in brain["notes"] if a.key and n.get("key") == a.key.lower()), None)
    old = old or twin(brain, "fact", a.fact, 0.7)
    if old:
        before = old["text"]
        old.update(text=a.fact, updated=today(), when=a.when or old.get("when"))
        say(f"[{old['id']}] Updated. Was: {before}")
        return
    note = {"id": new_id(brain, "f"), "kind": "fact", "text": a.fact, "when": a.when,
            "key": a.key.lower() if a.key else None, "by": a.bot,
            "created": today(), "updated": today()}
    brain["notes"].append(note)
    say(f"[{note['id']}] Saved. All Bots know this now.")


def cmd_keep(a, brain) -> None:
    """Finished research or an answer worth reusing instead of paying for it twice."""
    guard(a.question, a.result, a.when)
    need_triggers(a)
    old = next((n for n in brain["notes"] if n["kind"] == "answer"
                and likeness(a.question, n["question"]) >= 0.7), None)
    note = old or {"id": new_id(brain, "a"), "kind": "answer", "created": today()}
    note.update(question=a.question, text=a.result, file=a.file, days=a.days,
                when=a.when, by=a.bot, updated=today())
    if not old:
        brain["notes"].append(note)
    say(f"[{note['id']}] Kept for {a.days} days.")


def cmd_recipe(a, brain) -> None:
    """The user was happy. Keep the way you did it, and drop it if it stops working."""
    old = next((n for n in brain["notes"] if n["kind"] == "recipe"
                and (n["id"] == a.job or likeness(a.job, n["question"]) >= 0.6)), None)
    if a.failed:
        if not old:
            raise SystemExit(f"No recipe for {a.job}.")
        old["losses"] += 1
        say(f"[{old['id']}] Noted." + ("" if alive(old) else " It fails as often as it works, so it is off the menu."))
        return
    guard(a.job, a.steps, a.when)
    if old:
        old.update(text=a.steps or old["text"], wins=old["wins"] + 1, updated=today(), when=a.when or old["when"])
        say(f"[{old['id']}] Worked {old['wins']} times.")
        return
    if not a.steps:
        raise SystemExit('Not saved yet: add --steps "what you did, in order".')
    need_triggers(a)
    note = {"id": new_id(brain, "w"), "kind": "recipe", "question": a.job.rstrip("."), "text": a.steps, "when": a.when,
            "wins": 1, "losses": 0, "by": a.bot, "created": today(), "updated": today()}
    brain["notes"].append(note)
    say(f"[{note['id']}] Saved. All Bots can do it this way now.")


def cmd_save(a, brain) -> None:
    """Checkpoint. If the limit hits now, nothing is lost."""
    guard(a.task, a.done, a.next)
    task = next((t for t in brain["tasks"] if t["open"]
                 and (t["id"] == a.task or likeness(a.task, t["title"]) >= 0.6)), None)
    if not task:
        task = {"id": new_id(brain, "t"), "title": a.task.rstrip("."), "files": [],
                "open": True, "created": today()}
        brain["tasks"].append(task)
    task.update(done=(a.done or task.get("done", "")).rstrip("."), step=a.next.rstrip("."),
                by=a.bot, updated=today())
    for file in a.file or []:
        if file not in task["files"]:
            task["files"].append(file)
    say(f"[{task['id']}] Saved. Next: {task['step']}")


def cmd_resume(a, brain) -> None:
    todo = [t for t in brain["tasks"] if t["open"]]
    for task in todo:
        say(f"[{task['id']}] {task_line(task)}")
    brain["stats"]["resumed"] += len(todo)
    if not todo:
        say("Nothing unfinished.")


def cmd_finish(a, brain) -> None:
    for task in brain["tasks"]:
        if task["id"] == a.id and task["open"]:
            task["open"] = False
            task["updated"] = today()
            say(f"[{a.id}] Finished.")
            return
    raise SystemExit(f"No unfinished task {a.id}.")


def cmd_forget(a, brain) -> None:
    for shelf in ("notes", "tasks"):
        for item in brain[shelf]:
            if item["id"] == a.id:
                brain[shelf].remove(item)
                say(f"[{a.id}] Forgotten.")
                return
    raise SystemExit(f"Nothing called {a.id}.")


def cmd_find(a, brain) -> None:
    found = rank(brain["notes"], a.query)[: a.top]
    for _, note in found:
        say(f"[{note['id']}] {shown(note)}")
    if not found:
        say("Nothing found.")


def cmd_move(a, brain) -> None:
    """Bring over what ChatGPT, Claude and Gemini know about the user."""
    sys.modules.setdefault("brain", sys.modules[__name__])
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import move
    move.run(a, brain)


def cmd_pack(a, brain) -> None:
    """Ready rules for a job. Look first, then add, and remove it in one go."""
    folder = Path(__file__).resolve().parent / "packs"
    packs = sorted(p.stem for p in folder.glob("*.txt"))
    if not a.name:
        say("Packs: " + ", ".join(packs))
        return
    name = a.name.lower()
    if name not in packs:
        raise SystemExit(f"No pack {a.name}. Packs: {', '.join(packs)}")
    if a.remove:
        before = len(brain["notes"])
        brain["notes"] = [n for n in brain["notes"] if n.get("pack") != name]
        say(f"Removed {before - len(brain['notes'])} rules. Anything you corrected stays.")
        return
    lines = [x for x in (folder / f"{name}.txt").read_text(encoding="utf-8").splitlines() if x.startswith("rule")]
    if not a.add:
        for i, line in enumerate(lines, 1):
            say(f"{i}. {line.split('|')[1].strip()}")
        say(f"Ask the user which to leave out, then: pack {name} --add --skip 2,5")
        return
    skip = {int(x) for x in re.findall(r"\d+", a.skip or "")}
    sys.modules.setdefault("brain", sys.modules[__name__])
    sys.path.insert(0, str(folder.parent))
    import move
    move.take_list("\n".join(x for i, x in enumerate(lines, 1) if i not in skip), brain, a.bot, pack=name)


def cmd_page(a, brain) -> None:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import page
    file = home() / "brain.html"
    atomic(file, page.draw(brain, sys.modules[__name__]))
    say(f"Open {file}")


def cmd_tidy(a, brain) -> None:
    """What to clean up. It suggests, the user decides."""
    tips, notes = [], brain["notes"]
    for i, one in enumerate(notes):
        for two in notes[i + 1:]:
            if one["kind"] == two["kind"] and likeness(one["text"], two["text"]) >= 0.5:
                tips.append(f"Same thing twice: [{one['id']}] {one['text']} / [{two['id']}] {two['text']}")
    for n in notes:
        if n["kind"] == "fact" and age(n["updated"]) > 180:
            tips.append(f"Still true? [{n['id']}] {n['text']} ({age(n['updated'])} days old)")
        elif n["kind"] == "recipe" and not alive(n):
            tips.append(f"Stopped working: [{n['id']}] {n['question']}")
        elif n["kind"] == "rule" and not n.get("seen") and age(n["created"]) > 60:
            tips.append(f"Never came up: [{n['id']}] {n['text']}")
    gone = [n for n in notes if n["kind"] == "answer" and not alive(n)]
    if gone:
        tips.append(f"Out of date and no longer shown: {', '.join(n['id'] for n in gone)}")
    for tip in tips[:20]:
        say(f"- {tip}")
    say("Ask the user, then use `forget <id>`." if tips else "Nothing to clean up.")


def cmd_score(a, brain) -> None:
    stats = brain["stats"]
    rules = [n for n in brain["notes"] if n["kind"] == "rule" and not n.get("pack")]
    hard = sum(1 for n in rules if n.get("hard"))
    starts = stats["starts"] or 1
    read, whole = stats["read"] / starts, stats["whole"] / starts
    less = f"{100 * (1 - read / whole):.0f}% less" if whole > read else "no difference yet"
    say("UNSTOPPABLE SCORE")
    say(f"  Tasks started       {stats['starts']}")
    say(f"  Lessons learned     {len(rules)} ({hard} hard)")
    say(f"  Mistakes repeated   {stats['repeats']}")
    say(f"  Everything else     {len(brain['notes']) - len(rules)}")
    say(f"  Research reused     {stats['reused']}")
    say(f"  Work picked up      {stats['resumed']}")
    say(f"  Reading per task    ~{read:.0f} tokens, the whole brain is ~{whole:.0f} ({less})")


def cmd_doctor(a, brain) -> None:
    folder = home()
    say(f"brain {VERSION}, Python {sys.version.split()[0]}")
    say(f"Lives in {folder}")
    say(f"Shared by all Bots: {'yes' if str(folder).startswith('/workspace') else 'on this computer only'}")
    say(f"Notes {len(brain['notes'])}, unfinished tasks {sum(t['open'] for t in brain['tasks'])}")
    test = {"id": "r0", "kind": "rule", "text": "Write dates as day month year", "when": "invoice report",
            "wrong": None, "hits": 1}
    ok = bool(rank([test, {**test, "text": "Call the plumber", "when": ""}], "make the invoice"))
    say("Search works" if ok else "! Search is broken")
    say("All good." if ok else "Something is wrong.")


def cmd_export(a, brain) -> None:
    atomic(Path(a.file).resolve(), json.dumps(brain, ensure_ascii=False, indent=1))
    say(f"Exported {len(brain['notes'])} notes to {a.file}")


def cmd_import(a, brain) -> None:
    other = json.loads(Path(a.file).read_text(encoding="utf-8"))
    have = {n["text"] for n in brain["notes"]}
    added = 0
    for note in other["notes"]:
        if note["text"] not in have:
            guard(note["text"], note.get("wrong"), note.get("when"), note.get("question"))
            brain["notes"].append({**note, "id": new_id(brain, note["kind"][0])})
            added += 1
    say(f"Imported {added} notes.")


# ---------------------------------------------------------------- command line

def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="brain", description="One shared brain for all your GrokBots.")
    p.add_argument("--version", action="version", version=VERSION)
    sub = p.add_subparsers(dest="command", required=True)

    def add(name, func, help_text, write=True):
        s = sub.add_parser(name, help=help_text)
        s.set_defaults(func=func, write=write)
        s.add_argument("--bot", default=os.environ.get("BRAIN_BOT", ""), help="which Bot is this")
        return s

    s = add("start", cmd_start, "before a task: what you need to know")
    s.add_argument("task")
    s.add_argument("--also", help="other words for the same task")
    s.add_argument("--budget", type=int, default=BUDGET, help="most tokens to read")

    s = add("learn", cmd_learn, "you were corrected: save the right way")
    s.add_argument("right")
    s.add_argument("--wrong", help="what you did instead")
    s.add_argument("--when", help="words a future task would contain")
    s.add_argument("--again", metavar="ID", help="you broke this very rule again")
    s.add_argument("--always", action="store_true", help="show it before every task")

    s = add("remember", cmd_remember, "save a lasting fact")
    s.add_argument("fact")
    s.add_argument("--key", help="a name, so a newer fact replaces it")
    s.add_argument("--when", help="words a future task would contain")

    s = add("keep", cmd_keep, "save a finished answer to reuse")
    s.add_argument("question")
    s.add_argument("--result", required=True)
    s.add_argument("--file")
    s.add_argument("--when")
    s.add_argument("--days", type=int, default=7)

    s = add("recipe", cmd_recipe, "it went well: save how you did it")
    s.add_argument("job")
    s.add_argument("--steps")
    s.add_argument("--when", help="words a future task would contain")
    s.add_argument("--failed", action="store_true", help="it did not work this time")

    s = add("save", cmd_save, "checkpoint unfinished work")
    s.add_argument("task")
    s.add_argument("--done", default="")
    s.add_argument("--next", required=True)
    s.add_argument("--file", action="append")

    add("resume", cmd_resume, "list unfinished work")
    add("finish", cmd_finish, "mark work as done").add_argument("id")
    add("forget", cmd_forget, "delete a note").add_argument("id")
    s = add("find", cmd_find, "search all notes", write=False)
    s.add_argument("query")
    s.add_argument("--top", type=int, default=8)
    s = add("move", cmd_move, "bring over ChatGPT, Claude or Gemini")
    s.add_argument("file", help="an export zip, a list of notes, or - for pasted text")
    s.add_argument("--budget", type=int, default=1500, help="most tokens to print")
    s = add("pack", cmd_pack, "ready rules for a job")
    s.add_argument("name", nargs="?", help="leave it out to list them")
    s.add_argument("--add", action="store_true", help="load it")
    s.add_argument("--skip", help="numbers to leave out, like 2,5")
    s.add_argument("--remove", action="store_true", help="take it out again")
    add("page", cmd_page, "draw the brain as a web page", write=False)
    add("tidy", cmd_tidy, "what to clean up", write=False)
    add("score", cmd_score, "how well it is working", write=False)
    add("doctor", cmd_doctor, "check that it works", write=False)
    add("export", cmd_export, "copy the brain to a file", write=False).add_argument("file")
    add("import", cmd_import, "add notes from a file").add_argument("file")
    return p


def main(argv: list[str] | None = None) -> int:
    a = parser().parse_args(argv)
    with opened(a.write) as brain:
        a.func(a, brain)
    return 0


if __name__ == "__main__":
    sys.exit(main())
