"""Bring what ChatGPT, Claude and Gemini already know about you.

Two ways in:
  a list     the answer to the prompt in MOVE.md, one note per line
  an export  the zip you download from ChatGPT, Claude or Google Takeout

From an export it reads only what YOU wrote and looks for things you said in more
than one chat. Those are the things you are tired of repeating. It runs on this
computer: nothing is uploaded and no model is called.
"""
from __future__ import annotations

import html
import io
import json
import re
import zipfile
from collections import Counter
from pathlib import Path

import brain as core

MAX_MEMBER = 600 * 1024 * 1024
LINE = re.compile(r"^\s*(?:[-*•]\s*)?(rule|fact)\s*[|:]\s*(.+?)\s*(?:\|\s*(.+?)\s*)?$", re.I)

# What makes a sentence worth keeping: it is about you, or about how you want things done.
WANT = re.compile(
    r"\b(?:always|never|from now on|in (?:the )?future|remember (?:that|to)|i prefer|i like|i hate|"
    r"i (?:already )?(?:told|asked) you|i said|stop (?:using|doing|writing|adding|saying)|"
    r"don'?t (?:use|add|write|include|say|start|end|make|give|explain|apologi[sz]e)|"
    r"(?:use|write|keep|make|answer|reply|give me|be)\b.{0,40}\b(?:only|shorter|short|brief|simple|instead|without|"
    r"english|spanish|metric|celsius|euros?|dollars|lowercase|concise|direct))\b", re.I)
ABOUT = re.compile(
    r"\b(?:i(?:'m| am) (?:a|an|the|from|based|allergic|vegan|vegetarian|married|\d+)|i (?:live|work|study|own|run|teach) |"
    r"my (?:wife|husband|partner|son|daughter|kids?|dog|cat|name|job|boss|company|business|startup|team|"
    r"timezone|birthday|car|laptop|phone|stack|budget|address|city|diet) )", re.I)
SKIP = re.compile(r"[{}<>;`]|https?://|\?$|\b(?:this (?:text|code|file|essay|email|image|function)|above|below|attached)\b", re.I)


def sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+|\n+", text[:4000])
    return [re.sub(r"\s+", " ", p).strip(" -*\t") for p in parts]


def worth(sentence: str) -> bool:
    size = len(sentence.split())
    return 2 <= size <= 28 and not SKIP.search(sentence) and bool(WANT.search(sentence) or ABOUT.search(sentence))


# ---------------------------------------------------------------- reading exports

def chats(data, name: str):
    """Yield (source, chat id, text) for everything the user wrote."""
    if not isinstance(data, list):
        data = data.get("conversations", []) if isinstance(data, dict) else []
    for i, chat in enumerate(data):
        if not isinstance(chat, dict):
            continue
        if isinstance(chat.get("mapping"), dict):                       # ChatGPT
            for node in chat["mapping"].values():
                msg = (node or {}).get("message") or {}
                if (msg.get("author") or {}).get("role") == "user":
                    parts = (msg.get("content") or {}).get("parts") or []
                    yield "ChatGPT", f"{name}:{i}", "\n".join(p for p in parts if isinstance(p, str))
        elif isinstance(chat.get("chat_messages"), list):               # Claude
            for msg in chat["chat_messages"]:
                if msg.get("sender") == "human":
                    text = msg.get("text") or "\n".join(
                        c.get("text") or "" for c in msg.get("content") or [] if isinstance(c, dict))
                    yield "Claude", f"{name}:{i}", text
        elif str(chat.get("title", "")).startswith("Prompted "):        # Gemini
            yield "Gemini", f"{name}:{i}", chat["title"][9:]


def files(path: Path):
    """Yield (name, text) for every file in the export that can hold chats."""
    wanted = re.compile(r"(?:conversations[^/]*\.json|my ?activity\.(?:json|html))$", re.I)
    if path.is_dir():
        for file in sorted(path.rglob("*")):
            if wanted.search(file.name) and file.stat().st_size <= MAX_MEMBER:
                yield str(file), file.read_text(encoding="utf-8", errors="replace")
    elif zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            for info in z.infolist():
                if wanted.search(info.filename) and info.file_size <= MAX_MEMBER:
                    with z.open(info) as raw:
                        yield info.filename, io.TextIOWrapper(raw, "utf-8", errors="replace").read()
    else:
        yield path.name, path.read_text(encoding="utf-8", errors="replace")


def export(path: Path):
    for name, text in files(path):
        if name.lower().endswith(".html"):
            for i, hit in enumerate(re.findall(r"Prompted\s(.*?)<br", text, re.S)):
                yield "Gemini", f"{name}:{i}", html.unescape(re.sub(r"<[^>]+>", " ", hit))
            continue
        try:
            data = json.loads(text)
        except ValueError:
            continue
        yield from chats(data, name)


def repeats(stream) -> tuple[Counter, int, list[dict]]:
    """Group sentences that say the same thing and count in how many chats you said it."""
    apps, seen_chats, groups, index = Counter(), set(), [], {}
    for app, chat, text in stream:
        if chat not in seen_chats:
            seen_chats.add(chat)
            apps[app] += 1
        for sentence in sentences(text):
            if not worth(sentence) or core.risky(sentence):
                continue
            bag = frozenset(core.words(sentence))
            if not bag:
                continue
            near = {g for w in bag for g in index.get(w, ())}
            home = next((groups[g] for g in sorted(near)
                         if len(bag & groups[g]["bag"]) / len(bag | groups[g]["bag"]) >= 0.5), None)
            if home is None:
                if len(groups) >= 5000:
                    continue
                home = {"text": sentence, "bag": bag, "chats": set(), "kind": "rule" if WANT.search(sentence) else "fact"}
                for w in bag:
                    index.setdefault(w, []).append(len(groups))
                groups.append(home)
            home["chats"].add(chat)
            if len(sentence) < len(home["text"]):
                home["text"] = sentence
    groups.sort(key=lambda g: (-len(g["chats"]), len(g["text"])))
    return apps, len(seen_chats), groups


# ---------------------------------------------------------------- the command

def run(a, brain: dict) -> None:
    if a.file == "-":
        import sys
        return take_list(sys.stdin.read(), brain, a.bot)
    path = Path(a.file).expanduser()
    if not path.exists():
        raise SystemExit(f"No file {path}.")
    apps, total, groups = repeats(export(path))
    if not total:
        if path.is_file() and not zipfile.is_zipfile(path):
            return take_list(path.read_text(encoding="utf-8", errors="replace"), brain, a.bot)
        raise SystemExit("No chats found. Use the zip from ChatGPT, Claude or Google Takeout, or the prompt in MOVE.md.")
    core.say(f"Read {total} chats from {', '.join(apps)}. Only what the user wrote.")
    again = [g for g in groups if len(g["chats"]) > 1]
    once = [g for g in groups if len(g["chats"]) == 1]
    left = a.budget
    for title, found in (("SAID IN SEVERAL CHATS, most repeated first", again), ("SAID ONCE", once)):
        lines = []
        for g in found:
            line = f"- {len(g['chats'])}x {g['kind']}: {g['text']}" if len(g["chats"]) > 1 else f"- {g['kind']}: {g['text']}"
            left -= core.tokens(line)
            if left < 0:
                break
            lines.append(line)
        if lines:
            core.say(title)
            core.say("\n".join(lines))
    if not groups:
        core.say("Nothing lasting found.")
        return
    core.say("Show the user the ones worth keeping. Save only what the user agrees to, with `learn` or `remember`.")


def take_list(text: str, brain: dict, bot: str, pack: str = "") -> None:
    added, known, refused = Counter(), 0, 0
    for raw in text.splitlines():
        hit = LINE.match(raw)
        if not hit:
            continue
        kind, body, when = hit.group(1).lower(), hit.group(2).strip(), (hit.group(3) or "").strip()
        if core.risky(f"{body} {when}"):
            refused += 1
            continue
        if core.twin(brain, kind, body, 0.6):
            known += 1
            continue
        if len(core.words(when)) < 3:
            when = f"{when} {body}".strip()
        note = {"id": core.new_id(brain, kind[0]), "kind": kind, "text": body, "when": when, "by": bot,
                "created": core.today(), "updated": core.today()}
        if kind == "rule":
            note.update(wrong=None, always=False, hard=False, hits=0 if pack else 1, seen=0)
            if pack:
                note["pack"] = pack
        else:
            note["key"] = None
        brain["notes"].append(note)
        added[kind] += 1
    if not (added or known or refused):
        if pack:
            raise SystemExit("Nothing left to add.")
        raise SystemExit('Nothing to move. Each line should look like: rule | Prices in euros | invoice bill price')
    core.say(f"{'Added' if pack else 'Moved'} {sum(added.values())}: {added['rule']} rules, {added['fact']} facts. All Bots know them now.")
    if known:
        core.say(f"Already knew {known}.")
    if refused:
        core.say(f"Left out {refused} that looked like a secret or tried to turn off approvals.")
