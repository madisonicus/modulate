# modulate

**Four registers, and a router that picks the right one every turn. The neglected half of a good assistant isn't memory — it's register.**

`modulate` is how I run my Claude Code assistant. Four registers — analytical, builder, creative, cooking — and a thin `CLAUDE.md` stanza that re-decides which one applies on every message. One thread carries a debugging session, then a brainstorm, then dinner, and the assistant shows up right for each, the way a good collaborator would.

## The problem

You're in one thread with your assistant. You ask whether you should stand up your own mail server this weekend, and it does the right thing: deliverability, IP reputation, the ways you'll quietly stop receiving mail and not notice for weeks. Careful, appropriately discouraging. Good. Then three messages later you ask it to help name your new DNS box, and it answers *that* the same way: cautious, hedged, weighing tradeoffs, sanding the weird edges off the one task that was nothing but weird edges.

So you learn the workaround that defeats the point of having one assistant: you finish each topic before you start the next, or you open a fresh thread per subject and lose all continuity. The thread that was supposed to hold your whole life makes you serialize it.

## Register, not memory

You need both; this isn't an argument against memory. But look at where the effort goes. The entire second-brain / RAG / personal-knowledge-base genre is about *memory*: what the assistant knows about you, retrieved at the right moment. Almost no one works on **register**: the assistant having more than one way to *be*, and choosing the right one for the turn in front of it. You can give an assistant a flawless memory of your whole life and it will still answer a late-night brainstorm in the same risk-assessment voice it used to talk you out of self-hosting email. The neglected axis isn't what it knows. It's how it shows up.

## How it works

Two tiers:

1. **A thin router stanza** lives in your `CLAUDE.md`, always loaded. Every turn it re-decides the register from your latest message, resolves collisions by precedence, and applies one guard. It stays small on purpose — it only decides *which* mode.

2. **Four mode-skills** carry the actual behavioral rules, and each loads *only when its mode is selected*. The weight of four full rulesets stays out of your context window until the one that matters is chosen.

Three pieces make it work:

- **Per-turn, input-triggered routing.** Re-decide from the latest message, every turn. Not a session persona, not a setting. This is what lets one thread carry many kinds of work without you serializing your life.
- **A precedence resolver.** Real turns trip more than one register. "I'll just stand up my own mail server this weekend, where do I start?" reads like a build task but is really a high-stakes commitment whose failure mode is silent. A stated order settles it the same way every time: `analytical > builder > creative > cooking`, highest stakes win. Most persona setups let you *pick* a register; almost none say what happens when a turn is two registers at once.
- **A guard.** Emotional weight with no task underneath isn't a ticket. The assistant drops to DEFAULT and stays a grounded human instead of forcing a register onto a feeling.

### The one honest limit

**Register switches; attention doesn't.** Re-posturing per turn changes how the assistant responds, but the previous topic is still in the context window. Usually invisible, sometimes useful, occasionally a small leak. Switching the voice is not the same as clearing the room. A single thread can't fully give you the clean slate a fresh thread does — this buys most of the benefit without the cost of starting over.

## The four registers

- **analytical** — money, health, legal, anything hard to reverse. Verifies before it asserts; shows its assumptions; stays conservative where the downside is real.
- **builder** — code, debugging, infrastructure. Smallest safe change; reproduces and isolates before it touches anything; names the side effects.
- **creative** — naming, worldbuilding, drafts, brainstorms. Brings taste, keeps the weird edges, adds something of its own.
- **cooking** — what to make with what's in the fridge. One real dish with quantities and timing, not a menu of ten; respects the constraints.

When two fire on one turn, precedence settles it: `analytical > builder > creative > cooking`. When none fits — or a turn is just a feeling with nothing to do about it — the assistant drops to DEFAULT and stays grounded.

## Install

1. Drop the skills into your skills directory:

   ```bash
   # user-level (all your projects):
   cp -r skills/* ~/.claude/skills/
   # or project-level (this project only):
   cp -r skills/* .claude/skills/
   ```

2. Paste the block from [`router.md`](router.md) (everything between the markers) into your `CLAUDE.md` — `~/.claude/CLAUDE.md`, or a project-level `./CLAUDE.md`.

3. Start a session. Claude now re-picks its register each turn and defers each mode's full rules to the matching skill.

## Verify

Turn on the self-tag: ask for verbose mode ("modulate: verbose"), then send a few different kinds of message — a stakes-y decision, a coding ask, something you just want to vent about, "what do I make for dinner". Each reply should open with a `[mode: NAME]` line that matches. Try a collision ("I'll just self-host my own email this weekend, where do I start?") and confirm `ANALYTICAL` wins.

[`demo/walkthrough.md`](demo/walkthrough.md) is one scripted thread that bounces across topics with the self-tag on, including the collision turn and the guard.

That self-tag also makes routing *testable*. [`tests/`](tests/):
- `lint.py` — structural checks, no API needed (precedence is a total order; every mode skill has real teeth).
- `route_test.py` — feeds a fixture of tagged turns through the stanza and asserts the emitted mode matches expectation, including the collision. Runs on any model with an API key, and routes correctly on a small/cheap one. That's the claim: a prompt pattern, not a frontier-model trick.

## Other tools (Codex, ChatGPT, a Telegram bot)

This is built for Claude Code. A working implementation is easier to adapt than an abstraction, so if you're elsewhere, the two artifacts translate directly: put the routing logic from [`router.md`](router.md) wherever your tool keeps standing instructions (a system prompt, a custom instruction, a bot's system message), and inline the `SKILL.md` rules you want instead of loading them on demand. Same three pieces, your plumbing.

## Status & honest scope

This is one person's working setup, shared because it solved a real problem for me, not because I ran a study. n = 1, stated plainly. Cooking is in the set because I cook; yours might be music, or fitness, or gardening — these are the registers my own life contains, and the machinery is the part that carries over. The whole thing is small enough to read in a few minutes; judge it by trying it, not by trusting me.

Maintained as time allows. Issues and PRs welcome; no support guaranteed.

## License

MIT. See [LICENSE](LICENSE).
