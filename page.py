"""Draw the brain as one web page a person can open. No scripts, no network."""
from __future__ import annotations

import html

CSS = """
*{box-sizing:border-box;margin:0}body{background:#f4f2ee;color:#111;font:17px/1.5 -apple-system,"Helvetica Neue",Arial,sans-serif;
padding:56px 24px 80px}main{max-width:1040px;margin:auto}h1{font-size:clamp(44px,8vw,84px);line-height:.95;letter-spacing:-.045em;font-weight:800}
.sub{color:#6b6760;margin:14px 0 36px;font-size:19px}.nums{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:2px;margin-bottom:52px}
.n{background:#fff;padding:22px 22px 20px}.n b{display:block;font-size:46px;line-height:1;letter-spacing:-.04em;font-weight:700}.n span{color:#6b6760;font-size:15px}
.n.hot{background:#ff4a1c;color:#fff}.n.hot span{color:#fff}h2{font-size:25px;letter-spacing:-.02em;margin:44px 0 12px}
ul{list-style:none;padding:0}li{background:#fff;padding:15px 20px;margin-bottom:2px;display:flex;gap:16px;align-items:baseline}
li code{color:#a09b92;font:13px ui-monospace,Menlo,monospace;min-width:32px}li p{flex:1}li em{font-style:normal;color:#6b6760}
li.hard{background:#111;color:#fff}li.hard em,li.hard code{color:#b9b4ab}li i{font-style:normal;font-size:14px;color:#ff4a1c;white-space:nowrap;font-weight:600}
footer{margin-top:56px;color:#8b867d;font-size:14px}@media(max-width:560px){li{flex-wrap:wrap}}
"""


def draw(brain: dict, core) -> str:
    e = lambda t: html.escape(str(t or ""))
    notes, stats = brain["notes"], brain["stats"]
    rules = [n for n in notes if n["kind"] == "rule"]
    packs = [n for n in rules if n.get("pack")]
    rules = [n for n in rules if not n.get("pack")]
    hard = [n for n in rules if n.get("hard") or n.get("always")]
    starts = stats["starts"] or 1
    read, whole = stats["read"] / starts, stats["whole"] / starts
    less = f"{100 * (1 - read / whole):.0f}%" if whole > read else "0%"
    nums = [(len(notes), "things they know", ""), (len(rules), "lessons from you", ""),
            (stats["repeats"], "mistakes repeated", ""), (stats["resumed"], "jobs picked up", ""), (less, "less reading per task", " hot")]

    def row(n):
        if n["kind"] == "rule":
            big = n in hard
            bad = f" <em>Not: {e(n['wrong'])}</em>" if n.get("wrong") else ""
            tag = "<i>hard rule</i>" if n.get("hard") else "<i>every task</i>" if n.get("always") else ""
            return f'<li class="{"hard" if big else ""}"><code>{n["id"]}</code><p>{e(n["text"])}{bad}</p>{tag}</li>'
        if n["kind"] in ("answer", "recipe"):
            return f'<li><code>{n["id"]}</code><p>{e(n["question"])} <em>{e(n["text"])}</em></p></li>'
        return f'<li><code>{n["id"]}</code><p>{e(n["text"])}</p></li>'

    out = [f"<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content='width=device-width'>"
           f"<title>What your Bots know</title><style>{CSS}</style><main><h1>What your<br>Bots know</h1>"
           f"<p class=sub>One brain, shared by all of them. Updated {core.today()}.</p><div class=nums>"]
    out += [f'<div class="n{c}"><b>{e(v)}</b><span>{e(t)}</span></div>' for v, t, c in nums]
    out.append("</div>")
    shelves = (("Lessons", hard + [r for r in rules if r not in hard]),
               ("From your packs", packs),
               ("What works", [n for n in notes if n["kind"] == "recipe"]),
               ("About you", [n for n in notes if n["kind"] == "fact"]),
               ("Already researched", [n for n in notes if n["kind"] == "answer" and core.alive(n)]))
    for title, found in shelves:
        if found:
            out.append(f"<h2>{title}</h2><ul>{''.join(row(n) for n in found)}</ul>")
    todo = [t for t in brain["tasks"] if t["open"]]
    if todo:
        rows = "".join(f'<li><code>{t["id"]}</code><p>{e(t["title"])} <em>Next: {e(t["step"])}</em></p></li>' for t in todo)
        out.append(f"<h2>Unfinished</h2><ul>{rows}</ul>")
    out.append("<footer>To change anything, tell any of your Bots.</footer></main></html>")
    return "".join(out)
