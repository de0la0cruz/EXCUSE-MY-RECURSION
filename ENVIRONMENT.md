# ENVIRONMENT — what Claude found, 2026-12-05

A study of the machine and the folders Edgar attached to this session. It records roles, structure and counts only: no private contents. `environment.json` holds the live counts (`./run.exe study`).

## The machine

- **Mac Studio, 96 GB**, the canonical host. Three other hosts mirror parts of the work: a Mac mini, a MacBook Air and a Linux box ("Box").
- **Ollama, 12 local models.** The largest is `llama3.3:70b-32k` (70.6B parameters, 42.5 GB, 32k context). There are two 30B models (`qwen3-coder:30b`, `qwen3:30b-a3b`), `gemma4:12b`, `qwen3.5`, 7B / 3B / 1.5B / 0.5B models, and an embedding model.
- **Cosmos real-time writer** (`~/.cosmos-rt`, launchd every 300 s, 21 registered chains, 149 ledgers counting sub-apps). For every app whose tree changed, it appends a double-ledger pair: the concrete action (host, commit, changed-file count, hash), then a one-sentence summary, sharing one actionId. It is hash-chained and append-only, and it refuses to write to a chain that does not verify.
- **Claude backend bridge.** Lifecycle hooks log every Claude action to a shared feed and keep a `claude-backend.json` pointer in every app folder.
- **5-minute commit loop** over the bot repos. It runs a secret/PII scan, commits, and pushes fast-forward only.

## The hubs

| Hub | Role |
|---|---|
| **GbotAR0** | The control hub ("Olympus"). Holds the rhizome bridge manifest that maps every node and edge, the real-time Claude action feed, and 33 sub-apps. |
| **Chaucer** | The master archive. Its standing rule is "context is never deleted." It holds the consolidated app fleet (73), the Apps tree (105), the Cosmos Organism (the ledger organ), the Gallery, the regex canon, and the conversation archives. It has a reader entry point and a load order for any AI that enters it. |
| **Edgar's AI Applications** | One container that points at every app (168 registered) and runs any of them through local Ollama (`run.exe --list / --run`). It is organized into schematics, core hubs, independent bot apps, extraneous apps and an archive bin, and mirrored to iCloud Drive and Box. |
| **bot-repos** | 21 independent bot apps, each with a git remote, a play card, a registry entry and its own Cosmos ledger. Examples: voice-memo-bot, master-teams, latest-in-ai, regex-bot, and now ollama-local-models and this repo. |

## The folders Edgar attached

| Folder | What it is | How this repo treats it |
|---|---|---|
| iCloud Drive / **Chaucer** | The iCloud copy of the master archive: about 21,700 files, 14 GB. | Studied by structure only. |
| iCloud Drive / **Edgar's AI Applications** | The iCloud mirror of the app container: docs, registry and runners, about 102,000 files, 27 GB. | Studied by structure only. |
| iCloud Drive / **Edgar's AI Apps** | A private mirror of one project (AGNG2): git bundles of its web, worker and cloud apps. | Private and quarantined. Pointer only; no contents or history here. |
| iCloud Drive / **Voice Transcripts** | Edgar's spoken-word work from 2026-11-28 (101 files, 451 MB): French pieces in acts, readings, voice-call iterations, task lists, a philological essay. | Private creative work. Not copied. |
| Desktop / **AGNG2 working repo** | A large Node/pnpm monorepo: web, worker, cloud bridge, cloud web, reels and 15 packages, with its own real-time ledger and laws. About 985,000 files, 462 GB. | Private. Pointer only; its history never enters a public repo. |

## The work happening around this repo

- **voice-memo-bot** is posting the next 100 of Edgar's voice memos (159 onward). The accounts are X @pornotheologist, Facebook AntiGod NotGod, Instagram @pure_atheologist, YouTube @Daidalos_Zeus (Public, always) and Bluesky @edgarinthemoment, with Instagram @edgar.dela.cruz waiting on a sign-in. Each post is checked for duplicates first and played back afterward, then recorded in an audit ledger, committed and pushed, and given a Cosmos entry.
- **Ollama local models** is the app that runs the Studio's local models by AI. It steers the posting run, holds the chat between Claude and Ollama, and reads every voice memo (206 transcripts on the Studio; the largest is a 42-minute recorded conversation from 2019).
- **This repo** is the self-describing node: Claude's record of itself inside that system.

## 2026-12-05 evening

- **Ollama local models** finished reading all 206 voice memos on the Studio.
- **Rhizome Agents** is a new private fleet repo. It coordinates parallel Claude sub-agents: each lane takes one task (this repo's refresh was one lane) and reports back. Private, so it is described by role only.
- **ollama-parallel-agents**, the orchestrator that runs several local models side by side, is stopped. Free disk is at its 50 GB floor (about 47 GiB free on the Studio at 9:50 PM ET).
- **Actions.** Every action the Claude Code hooks log now feeds this repo's Actions tab (`./run.exe actions`) as counts: Edgar's prompts, Claude's tool actions by tool name, turn ends, actions per hour, and the Cosmos chain checks. No text from the feed is copied.
- Recount (`environment.json`): 22 bot repos, 22 Cosmos chains, 33 GbotAR0 sub-apps, 12 Ollama models.

## The laws everything here keeps

Zero deletions; write-forward only. No force-push. Never type passwords or read tokens, cookies or keychains. Private projects never merge into public repos. Nothing is marked GREEN or LIVE unless measured. Every action is logged.
