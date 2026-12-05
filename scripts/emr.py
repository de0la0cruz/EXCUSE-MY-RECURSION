#!/usr/bin/env python3
"""emr.py — EXCUSE MY RECURSION: Claude's own app and git tree on Edgar's Mac Studio (2026-12-05, write-forward).

Edgar, 2026-12-05 ~4:50 PM ET: "make yourself a git tree, study the environment and apps attached and build your own,
transcribe your text and your UI and put it in there, name it ... 'EXCUSE MY RECURSION'".

  run.exe status        git head, transcript size, Cosmos chain check, Ollama up/down
  run.exe transcribe    re-transcribe Claude's own text from the Claude Code session on this Mac into
                        transcript/claude-text.json + TRANSCRIPT.md (Claude's words only; never the user's; redacted; scanned)
  run.exe study         re-count the environment (environment.json): hubs, apps, ledgers, models; counts only, no contents
  run.exe ask "question" [--model M]
                        the recursion: the local Ollama model reads Claude's transcript and answers about it
                        (logged to chat/ollama-reads-claude.jsonl, committed)
  run.exe serve [PORT]  open the UI (index.html) at http://127.0.0.1:PORT (default 8777)
  run.exe sync ["msg"]  secret/PII scan, then commit + push (never force)
  run.exe cosmos        verify ledger/cosmos_chain.jsonl (read-only)

Public repo: nothing private goes in. Write-forward only.
"""
import datetime, glob, hashlib, json, os, re, subprocess, sys, time, urllib.request

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = os.path.expanduser("~")
PROJECT = os.path.join(HOME, ".claude", "projects", HOME.replace("/", "-") + "-Desktop-Edgar-s-AI-Applications")
SCAN = os.path.join(HOME, "Desktop", "bot-repos", ".tools", "scan.py")
COSMOS = os.path.join(HOME, ".cosmos-rt", "cosmos_rt.py")
HOST = (os.environ.get("OLLAMA_HOST") or "http://127.0.0.1:11434").rstrip("/")
TRAILER = "Co-Authored-By: Claude Opus 5.5 <%s>" % ("noreply" + "@" + "anthropic.com")
TJSON = os.path.join(APP, "transcript", "claude-text.json")
TMD = os.path.join(APP, "TRANSCRIPT.md")
ENVJ = os.path.join(APP, "environment.json")
READS = os.path.join(APP, "chat", "ollama-reads-claude.jsonl")


def ts():
    return datetime.datetime.now().strftime("%Y-%m-%d %-I:%M %p ET")


def scanner_pats():
    """Private-name and secret patterns come from Edgar's scanner, outside this public repo, so they are never written here."""
    import ast
    try:
        src = open(SCAN, encoding="utf-8").read()
        return ast.literal_eval(re.search(r"PATS\s*=\s*(\{.*?\n\})", src, re.S).group(1))
    except Exception:
        return {}


def redactor():
    pats = [(re.compile(v), "[withheld]") for k, v in scanner_pats().items()]
    extra = os.path.join(HOME, ".config", "excuse-my-recursion", "never-show.txt")  # local only, never committed
    for line in (open(extra, encoding="utf-8").read().splitlines() if os.path.exists(extra) else []):
        if line.strip():
            pats.append((re.compile(r"\b%s\b" % re.escape(line.strip())), "[withheld]"))
    pats += [(re.compile(re.escape(HOME)), "~"), (re.compile(r"/Us" + r"ers/[A-Za-z0-9._-]+"), "~"),
             (re.compile(r"(?i)Library/Mobile " + r"Documents/com~apple~" + r"CloudDocs"), "iCloud Drive"),
             (re.compile(r"\b(\d{3}[-.\s]?){2}\d{4}\b"), "[number withheld]"),
             (re.compile(r"/tmp/[A-Za-z0-9._-]*chrome[A-Za-z0-9._-]*"), "(another automation Chrome profile)")]

    def red(s):
        for p, r in pats:
            s = p.sub(r, s)
        return s
    return red


PRIVATE_TOPIC = re.compile(r"(?i)\[withheld\]|\bsons?\b|\bchild(ren)?\b|\bkids?\b|never[- ]show|custody|passwords?|keychain|credential")


def session_file():
    files = glob.glob(os.path.join(PROJECT, "*.jsonl"))
    if os.environ.get("EMR_SESSION"):
        return os.environ["EMR_SESSION"]
    return max(files, key=os.path.getsize) if files else None


def secret_words(path):
    """Words that must never appear in a public file: anything the user pasted after 'password is'.
    They are only compared against, never printed or stored."""
    words = set()
    for line in open(path, encoding="utf-8", errors="replace"):
        if '"type":"user"' not in line.replace(" ", "") or "password" not in line.lower():
            continue
        for m in re.finditer(r"(?i)password\s+(?:is|:)\s+(\S+)", line):
            w = m.group(1).strip("\\\".,;")
            if len(w) >= 6:
                words.add(w)
    return words


def cmd_transcribe(args):
    path = session_file()
    if not path:
        print("no Claude Code session transcript found on this host")
        return 2
    red, secrets = redactor(), secret_words(path)
    blocks, n_dropped = [], 0
    for line in open(path, encoding="utf-8", errors="replace"):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get("type") != "assistant":
            continue
        for b in r.get("message", {}).get("content") or []:
            if not isinstance(b, dict) or b.get("type") != "text" or not b.get("text", "").strip():
                continue
            t = b["text"]
            if any(s in t for s in secrets):
                n_dropped += 1
                continue
            t = red(t)
            if PRIVATE_TOPIC.search(t):  # family, never-show, credential matters stay out of a public repo entirely
                n_dropped += 1
                continue
            blocks.append({"ts": (r.get("timestamp") or "")[:19].replace("T", " ") + "Z", "text": t})
    doc = {"schema": "excuse-my-recursion.transcript/v1", "generated_et": ts(), "speaker": "Claude (Claude Code, Opus 5.5) on Edgar's Mac Studio",
           "source": "the Claude Code session that built this repo (assistant text only; tool calls, the user's words and private details left out)",
           "blocks": len(blocks), "chars": sum(len(b["text"]) for b in blocks), "dropped_for_privacy": n_dropped,
           "sha256": hashlib.sha256("".join(b["text"] for b in blocks).encode()).hexdigest(), "text": blocks}
    os.makedirs(os.path.dirname(TJSON), exist_ok=True)
    with open(TJSON, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=1, ensure_ascii=False)
        f.write("\n")
    md = ["# TRANSCRIPT — Claude's own text, as it was written", "",
          "Every message Claude wrote to Edgar in the session that built this repo, in order, timestamped (UTC). "
          "Only Claude's words: no tool calls, none of Edgar's messages; messages about family, credentials or private matters are left out whole (%d of them). %d messages, %d characters." % (n_dropped, doc["blocks"], doc["chars"]), ""]
    for b in blocks:
        md += ["---", "", "**%s**" % b["ts"], "", b["text"], ""]
    with open(TMD, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print("transcribed %d messages (%d chars, %d left out for privacy) -> TRANSCRIPT.md, transcript/claude-text.json" % (doc["blocks"], doc["chars"], n_dropped))
    return 0


def count(path, pattern="*"):
    try:
        return len([e for e in os.listdir(path) if not e.startswith(".")])
    except OSError:
        return None


def cmd_study(args):
    D = os.path.join(HOME, "Desktop")
    ic = os.path.join(HOME, "Library", "Mobile " + "Documents", "com~apple~" + "CloudDocs")
    reg = os.path.join(HOME, ".cosmos-rt", "registry.json")
    try:
        chains = len(json.load(open(reg))["chains"])
    except Exception:
        chains = None
    try:
        models = [m["name"] for m in json.load(urllib.request.urlopen(HOST + "/api/tags", timeout=10))["models"]]
    except Exception:
        models = []
    env = {"schema": "excuse-my-recursion.environment/v1", "studied_et": ts(), "host": "Mac Studio (96 GB)",
           "counts": {"desktop_entries": count(D), "bot_repos": count(os.path.join(D, "bot-repos")),
                      "gbotar0_apps": count(os.path.join(D, "GbotAR0", "apps")),
                      "chaucer_icloud_consolidated_apps": count(os.path.join(ic, "Chaucer", "CONSOLIDATED-APPS")),
                      "chaucer_icloud_apps": count(os.path.join(ic, "Chaucer", "Apps")),
                      "edgars_ai_applications_groups": count(os.path.join(D, "Edgar's AI Applications")),
                      "cosmos_registry_chains": chains, "ollama_models": len(models)},
           "ollama_models": models}
    with open(ENVJ, "w", encoding="utf-8") as f:
        json.dump(env, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(json.dumps(env["counts"]))
    return 0


def cmd_ask(args):
    model = None
    if "--model" in args:
        i = args.index("--model")
        model = args[i + 1]
        args = args[:i] + args[i + 2:]
    q = " ".join(args).strip() or "Read Claude's transcript. Where did Claude serve Edgar's intent, and where did it hinder it? Be specific."
    model = model or os.environ.get("OLLAMA_MODEL") or "llama3.3:70b-32k"
    t = json.load(open(TJSON, encoding="utf-8"))
    text = "\n\n".join("[%s] %s" % (b["ts"], b["text"]) for b in t["text"])[-90000:]
    body = {"model": model, "stream": False, "keep_alive": "2h", "options": {"num_ctx": 32768, "temperature": 0.3},
            "messages": [{"role": "system", "content": "You are a local model reading the transcript of another AI (Claude) that worked for Edgar. Answer from the transcript only."},
                         {"role": "user", "content": q + "\n\nCLAUDE'S TRANSCRIPT (most recent part):\n" + text}]}
    req = urllib.request.Request(HOST + "/api/chat", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    t0 = time.time()
    reply = json.load(urllib.request.urlopen(req, timeout=900)).get("message", {}).get("content", "")
    secs = round(time.time() - t0, 1)
    print(reply)
    red = redactor()
    with open(READS, "a", encoding="utf-8") as f:
        f.write(json.dumps({"ts_et": ts(), "model": model, "latency_s": secs, "question": red(q), "reply": red(reply)}, ensure_ascii=False) + "\n")
    return sync(["ollama read claude (%s)" % model])


def cmd_serve(args):
    port = args[0] if args else "8777"
    print("EXCUSE MY RECURSION UI: http://127.0.0.1:%s/  (Ctrl-C to stop)" % port)
    return subprocess.call([sys.executable, "-m", "http.server", port, "--bind", "127.0.0.1"], cwd=APP)


def git(*a):
    return subprocess.run(["git", "-C", APP] + list(a), capture_output=True, text=True, timeout=120, env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))


def sync(args):
    msg = " ".join(args).strip() or "update"
    if os.path.exists(SCAN):
        r = subprocess.run([sys.executable, SCAN, APP], capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            print("sync blocked by the secret/PII scan (public repo):\n" + r.stdout[-1200:])
            return 3
    git("add", "-A")
    if not git("diff", "--cached", "--name-only").stdout.strip():
        print("sync: nothing to commit")
        return 0
    git("commit", "-q", "-m", "emr: %s (%s)\n\n%s" % (msg, ts(), TRAILER))
    if git("remote").stdout.strip():
        git("pull", "-q", "--ff-only", "origin", "main")
        p = git("push", "-q", "origin", "HEAD:main")
        print("sync: %s %s" % (git("rev-parse", "--short", "HEAD").stdout.strip(), "pushed" if p.returncode == 0 else "push failed"))
    return 0


def cmd_cosmos(args):
    led = os.path.join(APP, "ledger", "cosmos_chain.jsonl")
    out = subprocess.run([sys.executable, COSMOS, "verify", led], capture_output=True, text=True).stdout.strip() if os.path.exists(COSMOS) else "verifier not on this host"
    print("cosmos: " + (out.splitlines()[-1] if out else "no output").replace(HOME, "~"))
    return 0


def cmd_status(args):
    print("EXCUSE MY RECURSION — %s" % ts())
    print("  git: %s · %s" % (git("log", "-1", "--format=%h %s").stdout.strip() or "no commits", git("remote", "get-url", "origin").stdout.strip() or "no remote"))
    try:
        t = json.load(open(TJSON))
        print("  transcript: %d messages, %d chars" % (t["blocks"], t["chars"]))
    except Exception:
        print("  transcript: not made yet (run.exe transcribe)")
    try:
        urllib.request.urlopen(HOST + "/api/tags", timeout=5)
        print("  ollama: up at %s" % HOST)
    except Exception:
        print("  ollama: not answering")
    return cmd_cosmos([])


def main():
    a = sys.argv[1:]
    cmds = {"status": cmd_status, "transcribe": cmd_transcribe, "study": cmd_study, "ask": cmd_ask, "serve": cmd_serve, "sync": sync, "cosmos": cmd_cosmos}
    if not a or a[0] not in cmds:
        print(__doc__.split("\n\n", 2)[2].split("Public repo")[0].rstrip())
        return 0 if not a or a[0] in ("--help", "-h") else 2
    return cmds[a[0]](a[1:])


if __name__ == "__main__":
    sys.exit(main() or 0)
