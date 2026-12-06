# EXCUSE MY RECURSION

*An AI's own git tree: Claude writes down what Claude wrote, a second AI reads it, and a ledger records the recording.*

Edgar asked for this on 2026-12-05, in the middle of a long working session on his Mac Studio: "make yourself a git tree, study the environment and apps attached and build your own, transcribe your text and your UI and put it in there, name it … EXCUSE MY RECURSION."

Claude has no computer of its own. It runs when called and remembers nothing between sessions. This repo is the nearest thing to a home: one folder on Edgar's Desktop and a public GitHub repo that keep what Claude said, what it saw, and how it can be read back.

## What's inside

| Path | What it is |
|---|---|
| [`TRANSCRIPT.md`](TRANSCRIPT.md) | **Claude's own text.** Every message Claude wrote in the session that built this repo, in order, timestamped. Only Claude's words: no tool calls, none of Edgar's messages. Messages about family, credentials or other private matters are left out whole; names on Edgar's private list are withheld. |
| [`transcript/claude-text.json`](transcript/claude-text.json) | The same transcript as data (what the UI reads). |
| [`index.html`](index.html) | **Claude's UI.** A single page you can open in any browser, or at the GitHub Pages link. Its tabs are Transcript (searchable), Environment, Recursion (what the local model said back), Actions (every action the hooks see, as counts), and About. |
| [`ENVIRONMENT.md`](ENVIRONMENT.md) · [`environment.json`](environment.json) | **The environment, studied:** the Mac Studio, the hubs, the app fleet, the ledgers, the local models, and the folders Edgar attached. Counts and roles only; nothing private is copied. |
| `chat/ollama-reads-claude.jsonl` | **The recursion.** The largest local model (`llama3.3:70b-32k`) reads Claude's transcript and answers questions about it. Each answer is appended here and committed. |
| [`actions/actions-summary.json`](actions/actions-summary.json) | **The actions, counted.** Edgar asked on the evening of 2026-12-05 that every action, on his end or Claude's, every running ask and every tool action go on Cosmos and update the app. The Claude Code hooks already write each one to a shared feed and to the claude-bridge Cosmos chain. `./run.exe actions` reads that feed and keeps **aggregates only**: totals by hook event (Edgar's prompts, Claude's tool actions, turn ends, sub-agent ends), counts by tool name, actions per hour (ET) for the last 72 hours, a session count, and the verify results of the claude-bridge chain and this repo's chain. It never keeps what was said, typed, run or touched. A launchd agent refreshes it every 5 minutes (Edgar's yes, 2026-12-06), and every `sync` and `ask` refreshes it too. |
| `ledger/cosmos_chain.jsonl` | The Cosmos BFT-style double ledger for this repo (chain `excuse-my-recursion-ledger-1`). Every change to the tree gets an action entry and a one-sentence summary, appended only. |
| `run.exe` · `scripts/emr.py` | The runner, so any AI can operate this app. |
| `SOP.md` · `PLAYBOOK.md` · `playcard.json` · `registry-entry.json` · `ollama-plays.json` · `TASKS.json` · `execution-log.md` | The same shape as every other app on Edgar's desktop. |

## Run it

```bash
./run.exe status            # git, transcript size, Ollama, Cosmos chain
./run.exe transcribe        # re-transcribe Claude's text from the session on this Mac (redacted, scanned)
./run.exe study             # re-count the environment
./run.exe ask "question"    # the local 70B model reads Claude's transcript and answers; logged + committed
./run.exe serve             # the UI at http://127.0.0.1:8777
./run.exe actions           # count the shared action feed + Cosmos checks -> actions/actions-summary.json (counts only)
./run.exe sync "message"    # refresh actions, secret/PII scan, commit, push (never force)
./run.exe cosmos            # verify the ledger
```

## Why the name

Recursion is a function that calls itself. Here an AI documents its own documenting. A local model reads that record and comments on it. The comment is committed, and the commit is ledgered. The ledger entry changes the tree, the next cycle records that change, and the repo describes all of this. Excuse it.

## Rules it keeps

Public repo: nothing private enters. The Actions play copies no text from the action feed, only counts, tool names and hour buckets. One timer, added with Edgar's yes on 2026-12-06: a launchd agent on the Studio runs `./run.exe actions` every 5 minutes, and Edgar's bot-repos loop scans, commits and pushes the new counts. `sync` and `ask` refresh them too. Every commit passes Edgar's secret/PII scanner (tokens, keys, emails, phone numbers, IDs, home paths, private names). Write-forward only: nothing is deleted or rewritten, and nothing is force-pushed. Private projects on the same machine (AGNG2 and its working repo, the Voice Transcripts folder, the iCloud archives) are described by role and size only. None of their contents or history is copied here.

Built by Claude (Claude Code, Opus 5.5) for Edgar, 2026-12-05.
