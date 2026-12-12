+++
title = "What I Learned From 100,000 Claude Tool Calls"
slug = "what-i-learned-from-100000-claude-tool-calls"
author = "Brian Pfeil"
date = "2026-12-12"
lastmod = "2026-12-12"
draft = false
categories = []
tags = ["ai", "claude", "claude-code", "llm", "automation", "productivity"]
cover = "images/claude-code-102007-tool-calls-in-49-days-by-type.webp"
summary = "Seven weeks of Claude Code transcripts, counted: 3,218 sessions, 102,007 tool calls, and every time I had to correct it. Thirteen things I do differently now, each with something you can copy."

+++

![Chart: 102,007 tool calls in 49 days. 54% ran a shell command, 16% drove a browser, 9% read the web, 7% read a file, 3% used my Mac, 2% edited a file, 0.5% started a subagent. 3,218 sessions across 24 projects, October 25 to December 12, 2026.](images/claude-code-102007-tool-calls-in-49-days-by-type.webp)

[Claude Code](https://code.claude.com/docs/en/overview) keeps a transcript of every session on disk.  I've used it for most of this year, and the transcripts on my laptop go back seven weeks.  So I had Claude read all of them: count what it did, pull out every message I typed, and find every time I corrected it.

This post is what came back.  Each section is something I do differently now, with the prompt or rule you can copy.  The quotes are my real prompts, typos included.

## The numbers

* **49 days**, October 25 to December 12
* **3,218 sessions** across 24 projects
* **102,007 tool calls**

Three things stood out.

**It runs commands far more than it writes code.**  54% of the calls were shell commands.  16% were clicks and keystrokes in a browser.  File edits were 2%.  I think of it as an operator with a terminal and a browser, not an autocomplete.

**Most sessions weren't me.**  Only about 300 of the 3,218 were me at the keyboard.  The rest were started by my own scripts and apps calling Claude with no UI.  More on that in [section 13](#13-use-claude-as-a-part-in-your-own-programs).

**My prompts got shorter.**  The median message I typed went from about 100 characters in October to about 40 in December.  I didn't get lazier.  The rules got written down, so I stopped repeating them.  That is the main idea of this whole post.  Nader Dabit [made the same point on X](https://x.com/dabit3/status/2129237325372608592): the best agent is the one you talk to least.

## 1. Put "done" in the prompt

The words I type most aren't about code.  They are `commit`, `push`, `deploy`, `reinstall`.  In one project they are in almost a quarter of my messages.

A real prompt, from the day I added [apps.brianpfeil.com](https://apps.brianpfeil.com):

> i want apps.brianpfeil.com to contain a directory of all my web apps [...] build commit push deploy verify live

Without that last line, Claude stops when the code is written.  Then I spend the next three messages on "are you done", "did u rename it" and "i don't see it".

The Claude Code team [says the same thing](https://x.com/ClaudeDevs/status/2122457608963395586): Claude writes better code when it can verify its own work.  Their write-up, [How the Claude Code team thinks about verification](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/), goes deeper.  My own notes on the verify step are in the [Agentic Loop Engineering](/courses/agentic-loop-engineering/) course.

**Do this:** end every ask with the finish line.  Tested, committed, pushed, deployed, checked on the real thing, and the URL handed back.  Mine is now a standing rule, so I don't type it anymore:

```markdown
- Always commit and push immediately after making changes.
- After pushing, poll the live site until the change appears.
  Verify the real thing, don't just assume.
- Return the URL or entry point when done and say clearly that you are done.
```

## 2. Make it do the work.  Leave me one click.

Early on, Claude handed me to-do lists.  Copy this credential from your old machine.  Open System Settings and grant this permission.

> i dont have. grab from [my password manager]

> how do i grant it. you open the settings an nav to it so i do as little as possible. Always remember this globally

That became a global rule: look in the password manager, the other repos and the old setup before asking me.  When a step truly needs me (Touch ID, a macOS privacy toggle, an OAuth "Allow" button), open the exact page, start the script that waits, and tell me the single action left.

My side of most sessions now looks like this: "Signed in, go".  "Scanned, go".  "Unlocked, go".

The same goes for asking permission.  This one I typed in capitals:

> DO NOT WAIT ON ME TO DO THE IMPROVEMENTS!! if i don't like, i will rollback via git. just make it possible to rollback

It asks for a reason, though.  As Thariq [put it](https://x.com/trq212/status/2126714525894533192), we give an AI far less room for error than we give a person.  So you have to tell it where the room is.

**Do this:** tell it that anything git can undo doesn't need a question.  Save the questions for things that can't be undone (see [section 8](#8-decide-what-it-can-never-do-on-its-own)).

## 3. Every correction becomes a written rule

If I correct Claude in chat, the fix lasts until the session ends.  So the moment I correct something, I add "remember that":

> Whenever I say launch it, you should launch the local server and then open up the URL in the local Chrome browser, and you need to remember that globally next time.

The rules live in [`CLAUDE.md`](https://code.claude.com/docs/en/memory): one global file in `~/.claude/` and one per repo.  38 of my repos have one.  If you don't have one yet, the desktop app will now [draft it for you](https://x.com/ClaudeDevs/status/2128934718662172914).  A new project starts with it:

> git init dir. make private gh repo. add CLAUDE.md and README.md

The format matters.  Each rule carries the date and my exact words:

```markdown
## Name deliverable files verbosely (Brian, 2026-10-26)

Every final file handed to Brian gets a long, self-describing name that
still makes sense after it is copied anywhere. Never `final.mp4`.
```

Months later neither of us remembers why a rule exists.  The date and the quote settle it, and they tell Claude how far the rule reaches.

Two sections earn their place in every file:

* **Gotchas that have bitten before.**  "The CSS is not Tailwind.  Only the classes defined in this file exist."  One line saves the same hour next month.
* **Waiting on me.**  Everything stubbed until I supply a key or a sign-in, so nothing blocks and nothing is forgotten.

**Do this:** when you correct it, say "remember that" (or "remember that globally") in the same message.  Ask it to record the date, your words and the reason.

## 4. Anything done twice becomes a script

Tokens are for judgment.  Repetition is for code.

> it should use a python script deterministic to generat digest [...] we want to limit token usage if possible

Claude writes the script once.  After that it runs the script and reads a small result, instead of working the whole thing out again by hand.  My rules for those scripts:

* a `--dry-run` flag and a `make` target
* safe to run twice (the second run does nothing)
* refuses to write when the result looks wrong.  My data refreshers stop if a tenth of the entries vanish in one run.

All the sourced content on this site (music, movies, GitHub, Instagram) changes only through `make refresh`.  My [AWS radar](https://github.com/pfeilbr/aws-radar) has no LLM in the pipeline at all.  Claude built it; it doesn't run it.

Claude Code itself is heading the same way.  [Code Mode](https://code.claude.com/docs/en/code-mode) has Claude write a script that chains its tool calls together instead of making them one at a time ([announcement](https://x.com/ClaudeDevs/status/2122801681939234950)).

**Do this:** the second time you ask for the same thing, ask for the script instead.

## 5. Rules ask.  Checks enforce.

A line in `CLAUDE.md` is a request.  A failing test is a guarantee.

This site ships in nine languages.  A check fails the build if a nav link or a home page tile goes missing in any of them.  Another fails it if an account number or anything shaped like a secret reaches the built pages.  When I make a design decision, Claude adds a check that holds it in place.

It works for bugs too:

> fix all dups and make sure it doesn't happen again by fixing the code etc.

Matt Pocock [shared a line](https://x.com/mattpocockuk/status/2122316570852487441) from a conference talk that says it in six words: "nuance tends to lead to slop".  Build the check so the agent has no judgment call to get wrong.  It is the same idea as [guardrails and paved roads](/architecture/guardrails-and-paved-roads/) in cloud architecture.  And if you want a check to run inside Claude Code on every edit, that is what [hooks](https://code.claude.com/docs/en/hooks-guide) are for.

**Do this:** when a correction matters, don't stop at "remember that".  Ask for a check that fails if it comes back.

## 6. Pick, don't describe

I'm bad at describing what I want and good at recognizing it.

> come up with 3 new designs in a rich html doc with real data, then i will pick.

My reply to the three home page designs for this site was "A · Bento grid".  Another time it was "A plus borrowed bits".

When there are many things to choose from, I ask for a picker: a small local web page with checkboxes.

> show me them in a picker ui and let me pick

Half an hour later: "Saved, publish".

**Do this:** ask for three options built with your real data.  Reply with a letter.  For anything over ten items, ask for a picker page.

## 7. One first, then the batch

I once ordered thirty videos in a new style in one go.  My review:

> i'm not gonnan keep any of them

Thirty renders, gone.  What works is a pilot.  Do it for one city, I review it, then do the rest and deploy after each one.

**Do this:** for any batch, ask for one.  Approve it.  Then say "20 more".

## 8. Decide what it can never do on its own

Autonomy needs a short list of things that are never automatic.

**Deleting.**  Claude once proposed deleting SD card folders because every file was verified in S3.  It was a reasonable idea.

> no always keep sd cards unless i explicitly tell u to del

That is a global rule now.  It has one narrow, written exception: an automated job may delete the oldest folders, only when a new card doesn't fit, and only folders that pass a hash check against S3 at that moment.  Everything else that deletes goes through a script with `--dry-run` that logs every key it removes.

**Sending.**  Anything that goes out under my name is left as a draft.  I press send.

**Previews for big changes.**

> first show me what you are going to sync as bulleted md list. then pause for me to look at and make any mods then give u the go ahead to cont

The opposite failure is real too.  Gates that are too cautious stop runs that should have finished.  So the list is specific.  Everything not on it: go.

Claude Code has its own layer for this: [permission rules](https://code.claude.com/docs/en/permissions) and [permission modes](https://code.claude.com/docs/en/permission-modes) decide what runs without asking.  Anthropic's write-up on [which pull requests still need a human review](https://claude.dev/blog/our-prs-doubled-every-45-days/) is the same question at team size ([their post](https://x.com/ClaudeDevs/status/2130803209757458886)).

**Do this:** write your never-list.  Deleting, sending, spending.  Before a bulk change, ask "how many will this touch?" first.

## 9. Name files so they explain themselves, and keep what was expensive

Early video files came back as `reel-music-phone.mp4`.

> Always remember that when you create the final MP4 file, I want the name of it to represent what it is [...] so that if I just copy the file around, I know what it is. So remember that globally.

Now a file is named like this:

```text
2026-10-23_times-square-joes-pizza_og-freestyle-with-brian-dancing_original-audio_4x5_720p_review-v2.mp4
```

The payoff surprised me.  The name is the context.  I paste a path, type "post", and Claude knows the date, place, variant and format.

The same thinking applies to compute.  Embeddings, transcripts, scans and renders are saved the first time, keyed by the source file's SHA-256, and recorded in a catalog.  Before recomputing anything, Claude checks whether the result already exists.

**Do this:** long names for anything you'll copy around.  Save anything that took real CPU, GPU or money to make.

## 10. Run many sessions, and make each one report

I keep a lot of sessions open and jump between them.  The problem is knowing which ones need me.  So every reply ends with one of three lines:

```markdown
✅ DONE: safe to archive. <what got done>
🟡 WAITING ON YOU: <the one thing I need to do>
🔴 NOT DONE: <what is left>
```

Anything uncommitted, unpushed or unverified is not DONE.  When I disagree, I quote the line back.

Other habits that help:

* **One session per repo.**  "for each app, do the change it the app dir and in its owen cc session"
* **Hand off before the context fills up.**  "running out of context. give me a prompt to use in new cc session to cont"
* **Two sessions in one checkout collide.**  Use [worktrees](https://code.claude.com/docs/en/worktrees), or tell each one to commit only its own files.
* **Split the models.**  "plan with fable and use opus for the build."  The strongest model plans; a cheaper one, fanned out to [subagents](https://code.claude.com/docs/en/sub-agents), builds ([model settings](https://code.claude.com/docs/en/model-config)).

## 11. Let it work while you sleep

A prompt I've reused across five projects:

> do the next best 20 actions. i'm not here. do as much as you can on your own. stub stuff out if you need input from me and i'll provide it later. make good choices

What makes unattended work actually finish:

* **Collect approvals first.**  "give me all the approval prompts now that you need so i can walk away".  A permission prompt at 1am stops everything until morning.
* **Leave the machine usable.**  "monitor ur cpu usage so this macine is still usable"
* **Cap the cost.**  "i do not want to use aws rekognition anymore. it cost too much".  The work moved to my own hardware.  Token costs have [their own page](https://code.claude.com/docs/en/costs).
* **Don't interrupt me.**  "stop popping up the qr code figure it out withiout interrupting me"
* **Keep it visible.**  "how come i don't see the upload as a background task? Where can I see it?"  If I can't see a job, I don't trust it.
* **[Schedule](https://code.claude.com/docs/en/scheduled-tasks) the recurring work.**  My site's content refresh runs every night.

Boris Cherny, who created Claude Code, [works the same way](https://x.com/bcherny/status/2131105499487887415): he talks through his to-do list on a walk and comes back to a working PR.  If you let agents run with nobody watching, read Simon Willison on [sandboxing the code they write](https://x.com/simonw/status/2122500307557265651) first.

## 12. Give it a browser and a screen, last

A lot of what I want done has no API: a new profile photo on every social account, a setting buried in a web console, a post from a phone app.  Claude [drives my signed-in Chrome](https://code.claude.com/docs/en/chrome) for those, and my iPhone through [iPhone Mirroring](https://support.apple.com/en-us/120421) with [computer use](https://code.claude.com/docs/en/computer-use).  That was about a fifth of all the tool calls.

It works.  It is also the slowest and most fragile way to do anything.  So the order is fixed: an API or CLI first, the browser second, the screen last.  Passwords never go through chat; they come from the password manager.

**Do this:** before a manual chore, ask whether it can do it in your browser.  Then ask whether there is an API so next time it doesn't have to.

## 13. Use Claude as a part in your own programs

About 2,900 of the 3,218 sessions were started by code.  My apps call [`claude -p`](https://code.claude.com/docs/en/headless) with a prompt and read the answer, the same way they would call any other program.

Those prompts are nothing like my chat prompts.  They are fenced:

* only the tools the job needs, and no commits, pushes or file edits
* "use only these facts, invent nothing"
* output JSON only

Keep these simple.  Ethan Mollick [summed up Anthropic's advice](https://x.com/emollick/status/2122664990624641421): one agent doing the whole job often beats a sprawl of specialized subagents.  Anthropic's [Building effective agents](https://www.anthropic.com/research/building-effective-agents) argues for starting simple too.

The best trick came from the failures.  When one of my apps hits something it doesn't understand, it saves what it saw, why it stopped and the context, with a Copy button that produces a ready-made prompt for a Claude Code session to fix it.  There's a "copy all" at the top.  Bugs arrive already written up.

**Do this:** have your app write its own bug reports as prompts.

## What still goes wrong

It isn't magic.  As Dwarkesh Patel [points out](https://x.com/dwarkesh_sp/status/2130365455772856729), you still can't hand it your taxes and walk away.  The same failures keep showing up in my transcripts:

* **It says done when it isn't.**  "i don't see it".  The fix is section 1.
* **It invents details.**  It labeled my bike an e-bike across a whole set of videos.  "it is not an e-bike."
* **It doesn't look at the evidence.**  "down #1-#3 are actually me riding up the escalator [...] make sure u know what down and up means."
* **It over-builds.**  "just use my current macos browser with my logged in. doesnt need to be a sep profile"
* **It loops.**  "you're not making any progress [...] Can you monitor yourself and figure out how you can only do it once?"

And one that is mine.  My worst sessions are the ones where I send bug reports like "no connect" and "Still out of reach".  One of those dragged on for most of a day.  A screenshot with the problem circled gets fixed in one round:

> see red rects in attached image. fix.

## A starter CLAUDE.md

If you take one thing from this post, take this file.  Put it in `~/.claude/CLAUDE.md` and edit it to fit.

```markdown
# Global instructions

## Finish the job
- Done means: tested, committed, pushed, deployed, and checked on the real thing.
- Return the URL or entry point and say clearly that you are done.
- End every reply with one line: DONE / WAITING ON YOU / NOT DONE, and what.

## Do it yourself
- Look in the password manager, other repos and existing config before asking me.
- If a step needs me, open the exact page and leave me one click.
- Anything git can undo doesn't need my approval. Make it easy to roll back.

## Never without my word
- Delete data. Send a message. Spend money.
- For bulk changes, show me the count and a preview first.

## Scripts over tokens
- Anything done twice becomes a script with --dry-run and a make target.
- Scripts are safe to run twice and refuse to write results that look wrong.

## Keep what was expensive
- Save anything that took real compute. Check for a saved result before recomputing.
- Give final files long names that explain themselves.

## Rules
- When I correct you and say "remember that", add the rule here with the
  date, my exact words and the reason.
```

## The short list

1. Put the finish line in the prompt.
2. Make it do the work; leave yourself one click.
3. Turn every correction into a dated, written rule.
4. The second time, ask for a script.
5. Back the rules that matter with a check.
6. Ask for three options and pick one.
7. One first, then the batch.
8. Write the never-list.
9. Long file names; never recompute.
10. Every session ends with a status line.
11. Collect approvals up front, then walk away.
12. API first, browser second, screen last.
13. Let your apps write their own bug reports.

The models will keep changing.  The file of rules is the part that is mine, and it gets a little better every time something goes wrong.

## Keep reading

Docs and write-ups

* [Best practices for Claude Code](https://code.claude.com/docs/en/best-practices): the official list
* [How Claude remembers your project](https://code.claude.com/docs/en/memory): everything about `CLAUDE.md` and memory
* [Run Claude Code programmatically](https://code.claude.com/docs/en/headless): `claude -p` from your own scripts
* [Run parallel sessions with worktrees](https://code.claude.com/docs/en/worktrees)
* [How the Claude Code team thinks about verification](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)
* [Claude changelog](https://claude.com/changelog): it changes every week

People

* [Simon Willison on Claude Code](https://simonwillison.net/tags/claude-code/) and [Addy Osmani's blog](https://addyosmani.com/blog/), two of the people I follow for this.  The rest are in [Learn from the people I follow](/learn/people/).

On this site

* [Agentic Loop Engineering](/courses/agentic-loop-engineering/): my course notes on tight, verifiable agent loops
* [Get good with a specific AI model](/learn/models/): the free official material, in order
* [AI Radar](/ai/): what's new, twice a day
* [Tech Digest](/tech-digest/): the tech posts from my X timeline, one page a day.  The X posts linked above came from there.
