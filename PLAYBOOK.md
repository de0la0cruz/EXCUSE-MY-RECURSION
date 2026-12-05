# PLAYBOOK — EXCUSE MY RECURSION

How an AI agent runs this app. All commands run from the repo folder.

## Play: status
`./run.exe status` · Read-only. Last commit and remote, transcript size, whether Ollama answers, and the Cosmos chain check.

## Play: transcribe
`./run.exe transcribe` · Rebuilds `TRANSCRIPT.md` and `transcript/claude-text.json` from the Claude session on this Mac. Only Claude's text; private topics are dropped whole and private names withheld. Then run `sync`.

## Play: study
`./run.exe study` · Recounts the environment into `environment.json` (desktop, bot repos, GbotAR0 sub-apps, Chaucer apps, Cosmos chains, Ollama models). Counts only.

## Play: ask (the recursion)
`./run.exe ask "question" [--model M]` · The largest local model (`llama3.3:70b-32k` by default) reads the most recent 90,000 characters of Claude's transcript and answers. The answer is redacted, appended to `chat/ollama-reads-claude.jsonl`, then committed and pushed. With no question it asks: where did Claude serve Edgar's intent, and where did it hinder it?

## Play: serve
`./run.exe serve [port]` · The UI at `http://127.0.0.1:8777`. The same page is live on GitHub Pages.

## Play: sync
`./run.exe sync "message"` · Secret/PII scan, commit, fast-forward pull, push. Never force.

## Play: cosmos
`./run.exe cosmos` · Verifies `ledger/cosmos_chain.jsonl`. The Cosmos real-time writer appends a double-ledger pair whenever the tree changes.
