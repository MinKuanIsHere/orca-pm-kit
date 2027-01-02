# Orca PM Kit

English | [繁體中文](README.zh-TW.md)

Turn an [Orca](https://github.com/stablyai/orca) bot into a project PM by saying one sentence to it. The bot merges the PM role into its own `SOUL.md` and installs the skills that role needs.

Two illustrated pages, in English and Traditional Chinese:

1. [Meet Orca](https://minkuanishere.github.io/orca-pm-kit/skills/orca-pm-setup/assets/pages/orca-intro.html#en): how you, a PM bot and its workers fit together, with a real case
2. [Usage and prompts](https://minkuanishere.github.io/orca-pm-kit/skills/orca-pm-setup/assets/pages/orca-usage.html#en): the roles, the workflow, the setup and the full prompts to copy

They also come with the install: ask a bot "how does this PM kit work?" and it gives you the local files.

Background: my [field note](docs/field-note.md) on why I use one PM per project, what it costs, and the projects I built with Orca. [Demo video](https://youtu.be/VuwCp-BazBs).

## Who does what

| Who | Does | Does not |
|---|---|---|
| **You**, the product owner | Give requests, approve plans, merges and releases | Manage agent sessions |
| **Incubator PM** (one for all ideas) | Turns an idea into a `HANDOFF.md` for you to approve | Write code or start workers |
| **Project PM** (one per repository) | Sets the validation standard, plans, dispatches workers, checks evidence | Write product code by default, merge without you |
| **Workers**, started by Orca | Write code and report with test output | Start other workers |

## Install

You need Python 3.9 or later. Install only `orca-pm-setup`; it carries the other three skills and puts them in the right bot.

With `npx` (for Codex bots, add `-a codex`):

```sh
npx skills add MinKuanIsHere/orca-pm-kit --skill orca-pm-setup -g -a claude-code -y
```

Or copy the folder:

```sh
git clone https://github.com/MinKuanIsHere/orca-pm-kit.git
mkdir -p ~/.claude/skills
cp -r orca-pm-kit/skills/orca-pm-setup ~/.claude/skills/
```

Both make the setup skill available to all your Claude Code sessions, so new bots have it too. For one bot only, copy the folder into `~/.orca/bots/<bot>/skills/` instead.

## Say one sentence

Open a new chat with the bot and say:

> Set yourself up as the project PM

or "Set yourself up as the incubator PM". No bot yet? Ask an existing bot to "create a PM bot". Orca shows a card, you press **Create bot**, then say the sentence to the new bot.

**It asks for** the project name and repository path (project PM), or the ideas folder (incubator PM), and what to do if your existing rules contradict the role.

**It changes**, only in that bot's folder and only after you say yes to the diff:

- `SOUL.md`: the role is added. Your title, purpose, "How I work" and `## Never` stay; `## Never` is never edited. A role that was pasted in earlier, even with broken Markdown, is repaired in place.
- `skills/`: `handoff-brief` for both roles, plus `research-experiment` and `legacy-audit` for the project PM. A different version already there is never overwritten without asking.
- `backups/orca-pm-setup/<date>/`: a copy of every file it changed.

The default language is Traditional Chinese. Write in English, or ask for English, to get the English texts.

## Check, update, remove

- **Check**: say "check your PM setup". It reports missing skills, unfilled placeholders and escaped Markdown, and changes nothing.
- **Update**: run the install command again (or pull and copy again), then say "update your PM setup" to each bot. You see a diff first.
- **Remove from a bot**: delete the text between the two `orca-pm-kit` comments in `SOUL.md`, or copy the backup back, and delete the skill folders.
- **Remove the setup skill**: `npx skills remove orca-pm-setup -g`, or delete `~/.claude/skills/orca-pm-setup`.

## The three work skills

They also work without Orca:

| Skill | Use |
|---|---|
| [`handoff-brief`](skills/handoff-brief) | Write or check a `HANDOFF.md` when work changes hands |
| [`research-experiment`](skills/research-experiment) | Run an experiment with thresholds and a stop condition |
| [`legacy-audit`](skills/legacy-audit) | Audit, set a baseline, then optimize in small steps |

`SKILL.md` is in Traditional Chinese and `SKILL.en.md` beside it is the English version. If you copy a folder by hand and want English, replace `SKILL.md` with `SKILL.en.md`. Outside Orca, `orca-pm-setup` offers these three in the language you use.

Avoid installing them globally on a computer with PM bots: Claude Code prefers `~/.claude/skills` over a bot's own copy.

## Tested, and not

Version 0.1, tested on Linux (WSL2) with Python 3.14 and Claude Code 2.1.358:

- Automated tests for the merge, check, backup and refusal rules: `python3 -m unittest discover tests`
- Eight conversations with headless Claude Code in throwaway folders, most of them imitating Orca's bot layout
- The read-only check on three real Orca bots
- A full setup on one real Orca bot, on 2026-12-27: it repaired a project PM role that had been pasted in by hand and added the three work skills
- The two pages, in both languages, in Chromium only: at phone, tablet and desktop width, and printed to PDF
- Installing from GitHub on 2026-12-27, with `npx` and by copying the folder: the installed files were identical to this repository

Not tested: on a real Orca bot, a first setup with no role yet and the incubator PM role; also a setup conversation with Codex or another agent, macOS, Windows, Python versions other than 3.14. Whether the kit improves results has not been measured.

## Limits

- The role is a set of instructions, not a lock. Back up important limits with permissions and branch protection.
- PM bots use more tokens than working in one session.
- The script compares text. Contradictions in meaning are found by the bot, which can miss some; read the diff.

## License

[MIT](LICENSE)

Author: [Min-Kuan Chen](https://minkuanishere.github.io/min-kuan-cv/)
