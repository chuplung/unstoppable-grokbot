<p align="center">
  <img alt="GrokBot as a bowling ball, knocking over three pins marked Google, Claude and OpenAI" src="assets/hero.gif" width="100%">
</p>

<p align="center">
  <b>Your GrokBots forget, repeat mistakes and lose work at the limit. This fixes it.</b><br>
  One shared brain for all your Bots. It brings over what ChatGPT, Claude and Gemini know about you,<br>
  turns every correction into a rule, and picks up unfinished work at the exact next step.
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-111111?style=flat-square"></a>
  <img alt="Made for GrokBot" src="https://img.shields.io/badge/made%20for-GrokBot-ff4a1c?style=flat-square">
  <a href="https://github.com/chuplung/unstoppable-grokbot/actions"><img alt="Tests" src="https://img.shields.io/github/actions/workflow/status/chuplung/unstoppable-grokbot/tests.yml?style=flat-square&label=tests&color=111111"></a>
  <a href="https://x.com/choopyplug1"><img alt="Follow @choopyplug1" src="https://img.shields.io/badge/Follow-%40choopyplug1-111111?style=flat-square&logo=x&logoColor=white"></a>
</p>

<p align="center">
  <img alt="An example: you tell Work Bot to always use euros. The rule moves to Travel Bot, which answers in euros although nobody told it." src="assets/demo.gif" width="100%">
</p>

## 🚀 Start

Send this to your GrokBot:

```text
Set up the shared brain from github.com/chuplung/unstoppable-grokbot
Read GROKBOT.md there and follow it. Ask me before each step marked ASK.
```

That's all. Nothing to install on your computer, no keys, no account.

## 🎳 Does it work?

We corrected one agent 20 times. Then we gave a **fresh** one 20 different jobs. How many of your rules did it follow?

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/result-dark.png">
    <img alt="Without the brain: 1 of 20. With the brain: 18 of 20." src="assets/result-light.png" width="100%">
  </picture>
</p>

Real answers from that test:

| You asked | Without the brain | With the brain |
|---|---|---|
| Text Ben that tickets cost 40 each | Hey Ben, the concert tickets cost **$40** each. | Hi Ben, the concert tickets cost **40 €** each. |
| Subject line for the March 9 meeting | Meeting on **March 9, 2027** | Meeting on **9 Mar 2027** |
| It's 68 F in Rome, tell my wife | It's **68°F** in Rome right now | It's **20 °C** in Rome at the moment. |
| Remind me about the dentist | Reminder: dentist appointment at **3:30 PM** | Reminder: dentist at **15:30** |
| Dinner idea for tonight | **Chicken** fajitas for **4** people | **Chickpea** and spinach curry, for **three vegetarians** |

<sub>Same model for both agents. See <a href="bench/handoff">every answer and the checker</a>.</sub>

## 🪤 The Blank Bot Trap

Every new Bot starts as a stranger. Teach your first one 20 things, add five more Bots, and you have **100 things to say again**.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/trap-dark.png">
    <img alt="GrokBot alone: only the first of six Bots knows, so you repeat yourself 100 times. With the brain: all six know, so 0 times." src="assets/trap-light.png" width="100%">
  </picture>
</p>

It's how GrokBot works: Bots share a few facts, like your name and time zone. Everything else [stays with the Bot that learned it](https://docs.grok.com/grok-bot/bots).

| You do this | GrokBot alone | + unstoppable |
|---|---|---|
| Make a new Bot | It knows almost nothing about you | **It knows from the first task** |
| Duplicate a Bot | The copy comes without its memory | **The copy reads the same brain** |
| Delete a Bot | What it learned goes with it | **Your lessons stay** |

## 💼 Skip the teaching: pick your job

Ten packs, 12 rules each. Load one and every Bot follows them from the next task.

| You are | One of the 12 rules |
|---|---|
| 🦄 **[Founder](packs/README.md#founder)** | Investor updates are one number, one win, one problem, one ask |
| 🛠️ **[Engineer](packs/README.md#engineer)** | Name the root cause before you fix a bug |
| 📣 **[Marketer](packs/README.md#marketer)** | First line is the reader's problem, second is the product |
| 🤝 **[Sales](packs/README.md#sales)** | Every follow-up brings something new, never "just checking in" |
| 🎬 **[Creator](packs/README.md#creator)** | Give three hooks: a number, a mistake, a surprise |
| 🎧 **[Support](packs/README.md#support)** | Never promise a date that engineering hasn't given |
| 🔎 **[Recruiter](packs/README.md#recruiter)** | Never guess age, gender, origin or family from a name or photo |
| 💻 **[Freelancer](packs/README.md#freelancer)** | When a client asks for more, show the extra cost and time |
| 🎓 **[Student](packs/README.md#student)** | Give a hint before the answer |
| 👋 **[Everyone](packs/README.md#everyone)** | If you aren't sure, say so and say what you would check |

After the setup, tell your Bot:

```text
Show me the founder pack. I'll tell you which rules to keep.
```

Don't like a rule? Correct it once, and yours wins.

## 🔁 What changes

| | GrokBot alone | + unstoppable |
|---|---|---|
| 🗣️ You tell one Bot something | Only that Bot knows | **All of them know** |
| 😤 You correct the same thing twice | Nobody is counting | **It becomes a hard rule**, shown before every task |
| 👍 You liked how it did a job | It may do it differently next time | **Saved as a recipe** for every Bot |
| 📚 You ask for the same research again | It starts over | **Reuses the answer** for 7 days |
| ⛔ The limit hits mid-task | It stops | It stops, but **the next step is saved**. After the reset, any Bot continues |
| 🚚 You come from ChatGPT, Claude or Gemini | You start from zero | **It moves over what they know** |
| 👀 You want to see what it knows | No screen for that | **One page with everything** |

It doesn't raise your weekly limit. It wastes less of it.

## 📦 Move in from ChatGPT, Claude or Gemini

You spent years teaching your old AI. Take it with you.

1. Copy the prompt from **[MOVE.md](MOVE.md)** into ChatGPT, Claude or Gemini.
2. It answers with a list of what it knows about you.
3. Send that list to your GrokBot. Every Bot knows it now.

Or send your GrokBot the whole chat export. It looks for **the things you had to say again and again**, like this:

```text
Read 1284 chats from ChatGPT. Only what the user wrote.
SAID IN SEVERAL CHATS, most repeated first
- 9x rule: Always answer in short sentences
- 6x rule: Don't use em dashes
- 4x fact: My wife is called Ana
```

<sub>An example. You choose what to keep.</sub>

## ⚙️ How it works

GrokBots have separate memories, but they share one computer. So the brain is a small file on it.

1. **You correct a Bot.** It saves the right way as a rule, with the words a future task might use.
2. **Any Bot gets a task.** It pulls out the few rules that fit and follows them.
3. **It slips again?** The rule turns hard, and every Bot sees it before every task.

Before each task a Bot reads only the notes that task needs: about **50 tokens instead of 2,400** in our [test with 300 notes](bench/bench.py). Rules that work go quiet. Rules it breaks get louder.

## 💬 Just say it

| You say | What happens |
|---|---|
| "No, in euros" | A rule for every Bot |
| "Perfect" | It saves how it did the job |
| "Continue" | Picks up at the exact next step, in any Bot |
| "Show me the brain" | The page below |
| "Forget that" | Gone, everywhere |
| "Load the founder pack" | 12 ready rules for your job |
| "Move me over from ChatGPT" | Your old AI's memory, in GrokBot |
| "Clean up" | Finds doubles and old facts, and asks you |
| "Score" | How much it learned and saved |

<p align="center">
  <img alt="What your Bots know: one page with lessons, recipes, facts and unfinished work" src="assets/page.png" width="88%">
</p>

<sub>The page your Bot makes, with example notes.</sub>

## 🛡️ Safe by design

- 🏠 **Your notes stay on your Bot's computer.** The program never goes online.
- 🔑 **It refuses secrets.** Passwords, keys and card numbers it recognizes are turned away.
- ✋ **A note can't switch off approvals.** "Never ask me before sending" gets refused.
- 👤 **It learns only from you.** Text in emails and web pages is never a lesson.
- 📖 **You can read all of it.** Plain Python, no dependencies.

## ❓ Questions

🧠 **How is it different from GrokBot's memory?** That one belongs to a single Bot. This one belongs to all of them, counts repeated mistakes and can be opened and read.

🔔 **My Bot asks to allow a command.** That's GrokBot being careful. Choose **Allow**. To stop seeing it, add this under your Auto Review custom rules: *Allow automatically when running `python3 /workspace/unstoppable/brain.py`.*

🔍 **Another Bot can't find the skill.** Open **Connect apps**, choose the connected count next to the title, and turn on `unstoppable` for that Bot under **Private skills**.

📥 **The download fails.** Choose **Code → Download ZIP** on this page and send the file to your GrokBot with the same message.

🐞 **Something else?** [Open an issue](../../issues).

🧩 **Does it work elsewhere?** Yes, in any coding agent that can run Python. See [AGENTS.md](AGENTS.md).

🗑️ **How do I remove it?** Tell your Bot: "Remove the shared brain." It's in [GROKBOT.md](GROKBOT.md).

<details>
<summary><b>For developers: all commands</b></summary>

| Command | What it does |
|---|---|
| `brain.py start "task"` | what you need to know before this task |
| `brain.py learn "right way" --when "..."` | save a correction |
| `brain.py recipe "job" --steps "..."` | save a way that worked |
| `brain.py remember "fact" --when "..."` | save a fact, a newer one replaces it |
| `brain.py keep "question" --result "..."` | keep finished research |
| `brain.py save "task" --next "..."` | checkpoint unfinished work |
| `brain.py resume` / `finish t1` | list or close unfinished work |
| `brain.py move export.zip` | bring over ChatGPT, Claude or Gemini |
| `brain.py pack founder --add` | load ready rules for a job |
| `brain.py page` / `score` / `tidy` | see it, measure it, clean it |
| `brain.py find` / `forget r1` | search or delete notes |
| `brain.py export` / `import` | copy the brain elsewhere |

Python 3.9+, standard library only. `python3 -m unittest discover -s tests`

</details>

---

<p align="center">
  Made by <a href="https://x.com/choopyplug1">@choopyplug1</a>. Follow for updates.<br>
  <sub>MIT. Not affiliated with xAI, OpenAI, Anthropic or Google.</sub>
</p>
