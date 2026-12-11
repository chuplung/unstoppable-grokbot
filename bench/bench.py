#!/usr/bin/env python3
"""Does `brain start` find the right note, and how little does it read?

40 notes you would care about are hidden among 260 everyday ones. Each is then
needed by a task worded differently from the note.

The search words in words.json were written blind by a small language
model: one copy saw only the notes, another saw only the tasks. That is how a
Bot works too: it saves a note long before it sees the task. Running this
benchmark calls no model.

    python3 bench/bench.py
"""
import contextlib
import io
import json
import os
import random
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import brain  # noqa: E402

# kind, the note, a later task that needs it
NOTES = [
    ("rule", "Write dates as 11 Dec 2026", "send Anna the bill for November"),
    ("rule", "Prices in euros", "make a quote for the new client"),
    ("rule", "Start reports with the conclusion", "write up what happened this week"),
    ("rule", "No em dashes", "draft a tweet about the launch"),
    ("rule", "Sign off as Sam", "answer Tom's message"),
    ("rule", "Semicolons in CSV files", "export the customer list"),
    ("rule", "Window seat, never the back rows", "book me a plane to Oslo"),
    ("rule", "No meetings before 10", "find time with Nina tomorrow morning"),
    ("rule", "Run the tests before saying it's done", "fix the login bug"),
    ("rule", "Small commits, one change each", "push the new feature"),
    ("rule", "Ask before contacting a client", "follow up with customers who went quiet"),
    ("rule", "Link a source for every number", "how big is the market for e-bikes"),
    ("rule", "Compare at least three options", "which laptop should I get"),
    ("rule", "Never use stock photos", "make slides for Monday"),
    ("rule", "Tables, not long paragraphs", "compare hosting providers"),
    ("rule", "Total with tax included", "what will the repair cost"),
    ("rule", "British spelling", "write a blog post on gardens"),
    ("rule", "Check stock before ordering", "reorder printer paper"),
    ("rule", "Vegetarian restaurants only", "where should we eat on Friday"),
    ("rule", "Headlines under eight words", "title for the landing page"),
    ("fact", "Anna pays within 14 days", "has Anna paid yet"),
    ("fact", "The server is in Frankfurt", "why is the site slow in Asia"),
    ("fact", "Knee injury, no running", "make me a training plan"),
    ("fact", "Daughter Mia is allergic to nuts", "plan a birthday cake"),
    ("fact", "Car is a 2019 Golf diesel", "find a garage nearby"),
    ("fact", "Newsletter goes out on Tuesdays", "when do subscribers hear from us"),
    ("fact", "Budget for ads is 400 a month", "set up a campaign"),
    ("fact", "Landlord is Mr Olsen", "the heating is broken"),
    ("fact", "Database is Postgres 16", "write a migration"),
    ("fact", "Passport expires in March", "plan a trip to Japan"),
    ("fact", "Accountant needs papers by the 5th", "collect my receipts"),
    ("fact", "Mum's birthday is 2 May", "present ideas for mum"),
    ("fact", "Main rival is Northwind", "what are competitors charging"),
    ("fact", "Logo colour is dark green", "design a banner"),
    ("fact", "Support inbox is checked twice a day", "how fast do we answer tickets"),
    ("fact", "Wifi at the office is slow on Fridays", "host a video call from the office"),
    ("fact", "Home is a third floor flat with no lift", "order a sofa"),
    ("fact", "Dog is called Biscuit and hates trains", "take the dog to Vienna"),
    ("fact", "Contract with Lumen ends in June", "which contracts are ending soon"),
    ("fact", "Sleeps badly after coffee at night", "why am I tired"),
]
WHO = "Nina Tom Petra Igor Lena Marco Yuki Omar Ines Paul".split()
WHAT = [
    ("{w} prefers the blue folder for project {n}", "folder project"),
    ("{w} asked for version {n} of the brochure", "brochure version"),
    ("Room {n} is the quiet one, says {w}", "room quiet office"),
    ("{w} works on sprint {n}", "sprint team"),
    ("Ticket {n} was closed by {w}", "ticket support closed"),
    ("{w} likes short updates on topic {n}", "update message"),
    ("Report {n} was reviewed by {w}", "report review"),
    ("{w} keeps the key for cabinet {n}", "cabinet key office"),
]


BAG = brain.bag
WORDS = json.loads((Path(__file__).parent / "words.json").read_text())


def run(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        brain.main(list(args))
    return out.getvalue()


def trial(skill):
    """skill=True is the brain as the Bots use it. False searches the bare notes."""
    random.seed(7)
    brain.bag = BAG if skill else lambda n: brain.words(n["text"])
    with tempfile.TemporaryDirectory() as folder:
        os.environ["BRAIN_HOME"] = folder
        noise = [(t.format(w=w, n=n), when) for n in range(10, 50) for w in WHO for t, when in WHAT]
        todo = [("fact", text, f"{when} note about people") for text, when in random.sample(noise, 260)]
        todo += [(kind, text, WORDS[str(i)]["when"]) for i, (kind, text, _) in enumerate(NOTES)]
        random.shuffle(todo)
        for i, (kind, text, when) in enumerate(todo):
            if kind == "rule":
                run("learn", text, "--when", when)
            else:
                run("remember", text, "--key", f"k{i}", "--when", when)
        found, read, missed = 0, 0, []
        for i, (_, text, task) in enumerate(NOTES):
            answer = run("start", task, *(["--also", WORDS[str(i)]["also"]] if skill else []))
            read += brain.tokens(answer)
            if text in answer:
                found += 1
            else:
                missed.append(f"{task}  ->  {text}")
        whole = brain.tokens((Path(folder) / "BRAIN.md").read_text(encoding="utf-8"))
        return found, read / len(NOTES), whole, missed


if __name__ == "__main__":
    for label, skill in (("with the skill", True), ("plain search", False)):
        found, read, whole, missed = trial(skill)
        print(f"{label:15} found {found}/{len(NOTES)}   read ~{read:.0f} tokens per task   "
              f"the whole brain is ~{whole}   {100 * (1 - read / whole):.0f}% less")
        if "-v" in sys.argv:
            print("\n".join("    missed: " + m for m in missed))
