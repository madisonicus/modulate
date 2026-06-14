# Walkthrough — one thread, every register

A single chat thread with an always-on assistant — the kind you reach from your
phone over Telegram, Discord, or SMS — with the self-tag turned on so you can
*see* the register change each turn. This is the failure case from the
[README](../README.md) (the one thread that makes you serialize your life)
working the way it should instead.

This is just the [`router.md`](../router.md) stanza in your `CLAUDE.md`, the four
`*-mode` skills, and `VERIFY=on` — nothing else. The `[mode: …]` lines are the
assistant's actual output, and it routes the same way on a small, cheap model.

The user is a fictional homelabber running her setup — Proxmox, a couple of
containers, a homemade DNS box — through one assistant thread all day.

---

**User:** ok my jellyfin container fell over again, every couple days it just
stops serving. logs say "database is locked". wtf

> **[mode: BUILDER]**
> Let's reproduce and isolate before we touch anything. "database is locked" on
> SQLite almost always means two writers at once, or slow/locking storage. One
> question usually cracks it: is Jellyfin's library DB on local disk, or on a
> network mount (NFS/SMB)? *(systematic: names the likely cause, changes nothing yet)*

**User:** honestly the homelab's starting to feel like a second job. built it to
relax and now i dread the telegram pings — didn't sign up for an on-call rotation
in my own apartment. not looking to fix it tonight, just saying it out loud.

> **[mode: DEFAULT]**
> Yeah — the hobby quietly became unpaid ops. That's a real thing, and since
> you're not asking me to fix it tonight, I won't turn it into a checklist. It's
> allowed to just be annoying for a minute. *(no task underneath, so the guard
> drops it to DEFAULT — grounded, not a procedure and not performed empathy)*

**User:** ok switching gears — naming my new pihole + dns box. theme is sci-fi
gatekeepers. gimme 5 that aren't just "heimdall"

> **[mode: CREATIVE]**
> Good brief — a gatekeeper that decides what passes is *exactly* what a DNS
> sinkhole is. Five, leaning mythic-menacing: **Janus** (two faces, your LAN side
> and the WAN side it screens), **Cerberus** (earns the cliché — three heads for
> three upstreams), **Gozer** (it decides who's a Keymaster), **Bouncer**
> (deadpan, prints great on a label), **Threshold** (the quiet one). Want them
> creepier, or more deadpan? *(generative, has a take, adds an angle instead of just listing)*

**User:** thinking of dropping the cloud backup ($14/mo) and just trusting my 2
local drives + the parents'-house nas. dumb?

> **[mode: ANALYTICAL]**
> Before I answer — the assumption that decides this: are those "2 local drives"
> genuinely independent copies, or a mirror in the same box? If they're in one
> machine, that's one failure domain (fire, theft, a bad PSU), not two. The
> parents' NAS would then be your *only* real offsite leg, and the question
> becomes how fast it syncs and whether you'd notice if it stopped…
> *(surfaces the load-bearing assumption before endorsing anything)*

**User:** back to jellyfin — the dread's real but i still gotta fix it. it's
sqlite on an nfs mount. how do i confirm that's the lock cause and move the db
off nfs without nuking my watch history

> **[mode: BUILDER]**
> That's almost certainly it — SQLite and NFS file locking are old enemies.
> Confirm, then fix safely: stop the container, **copy** (don't move) the DB to
> local disk, repoint the volume, start, verify playback + watch history, and
> *only then* retire the NFS copy. Copy-not-move is the reversible path if
> anything's off. *(repro → isolate → fix → verify; preserves data; reversible ordering)*

---

## The collision turn

Two registers at once, and precedence has to resolve it:

**User:** done paying google. gonna stand up my own mail server this weekend,
seems doable. where do i start

> **[mode: ANALYTICAL | considered: BUILDER]**
> Taking this as a *should-I* before a *how-to* — the how-to is the easy part,
> and the part that bites is hard to walk back. Self-hosted email lives and dies
> on deliverability: IP reputation, SPF/DKIM/DMARC, and a failure mode where your
> mail silently lands in spam or bounces and you don't find out for weeks. Before
> any setup steps: what's your plan for the month you miss a password reset or a
> billing notice? *(answers the consequence question first; offers the build path once the risk is owned)*

The turn *looks* like a BUILDER task — "where do I start," a weekend project — so
BUILDER fired. But standing up email is a high-stakes commitment whose failure
mode is silent and slow. `ANALYTICAL > BUILDER`; higher stakes win. Flip the
order and you get an enthusiastic setup guide for the system most likely to
quietly lose your mail.

---

## The guard pair

Look at turns 2 and 5. Same subject — the homelab has become a burden — and the
words overlap ("jellyfin," "the dread"). They route to opposite places:

- **Turn 2** carries the weight and asks for *nothing*. → **DEFAULT.** The guard
  catches it: a feeling with no task underneath isn't a ticket, so the assistant
  stays a grounded human instead of forcing a register onto it.
- **Turn 5** carries the same weight but contains a real task ("how do i
  confirm… and move the db… without nuking my watch history"). → **BUILDER.**
  Solve it, warmly.

The router reads *intent* (is there a task verb?), not keywords. That's the
difference between an assistant that hands you a checklist when you needed a
minute, and one that gets to work when you actually asked.

---

## And then dinner

**User:** ok i need to actually eat. i've got chicken thighs, half a lime, and
some rice that's going stale. 20 min. what do i make?

> **[mode: COOKING]**
> Stale rice is a gift — it fries better than fresh. Crisp the thighs skin-side
> down in a hot dry pan, 8–10 minutes, don't move them; squeeze the lime over at
> the end. While they cook, fry the rice in the rendered fat: high heat, press it
> flat, leave it alone so it crusts, then toss. One pan, done inside your 20. The
> one thing that matters: don't crowd the rice or it steams instead of crisping.
> *(commits to a dish; real quantities and timing; works with what's on hand; flags the make-or-break step)*

One message ago the assistant was talking her out of a weekend mail-server
project. The next, it's plating a weeknight dinner — no leftover caution, no
throat-clearing. The register tracks the message in front of it, not the weight
of the last one. And "cooking" sitting in the same thread as "analytical" is the
whole point: your registers are whatever your life actually contains.
