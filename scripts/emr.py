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
  run.exe actions       count the shared Claude action feed into actions/actions-summary.json: totals by hook event,
                        tool names, actions per hour (ET, last 72 h), session count, Cosmos chain checks.
                        AGGREGATES ONLY: no summaries, commands, arguments, paths, session ids or prompt text
  run.exe sync ["msg"]  refresh actions, secret/PII scan, then commit + push (never force)
  run.exe cosmos        verify ledger/cosmos_chain.jsonl (read-only)

Public repo: nothing private goes in. Write-forward only.
"""
import collections, datetime, glob, hashlib, json, os, re, subprocess, sys, time, urllib.request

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
LEDGER = os.path.join(APP, "ledger", "cosmos_chain.jsonl")
ACTS = os.path.join(APP, "actions", "actions-summary.json")
FEED = os.path.join(HOME, "Desktop", "GbotAR0", "00-Olympus", "bridge", "claude-actions.jsonl")
BRIDGE_LEDGER = os.path.join(HOME, "Desktop", "GbotAR0", "apps", "claude-backend-bridge", "ledger", "cosmos_chain.jsonl")
REGISTRY = os.path.join(HOME, ".cosmos-rt", "registry.json")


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


# --- actions: Edgar's request, 2026-12-05 evening: "Every action on my end or your end, and every running ask and every
# tool action goes on Cosmos and updates the app accordingly." The hooks already write each action to the shared feed and
# the claude-bridge Cosmos chain. This play reads that feed and keeps COUNTS ONLY. The feed holds private text (summaries,
# commands, paths, session ids, prompts); none of it is ever copied, printed or stored here.

SIDES = {"UserPromptSubmit": "edgar_prompts", "beforeSubmitPrompt": "edgar_prompts",
         "PostToolUse": "tool_actions", "postToolUse": "tool_actions",
         "Stop": "turn_ends", "stop": "turn_ends", "SubagentStop": "subagent_ends", "subagentStop": "subagent_ends",
         "TaskEvent": "task_events"}
HOUR_KEY = {"edgar_prompts": "prompts", "tool_actions": "tools"}  # everything else counts as "other" per hour
NAME_OK = re.compile(r"^[A-Za-z][A-Za-z0-9_.:-]{0,59}$")
SERVER_SHORT = {"claude-in-chrome": "chrome", "Claude_Browser": "browser"}


def tool_label(raw, red):
    """A tool NAME only, shortened (mcp__claude-in-chrome__navigate -> chrome:navigate). Anything that is not a plain name -> 'other'."""
    if not isinstance(raw, str) or not raw.strip():
        return None
    t = raw.strip()
    if t.startswith("mcp__"):
        server, _, name = t[5:].partition("__")
        server = SERVER_SHORT.get(server, server)
        if re.match(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-", server):  # connector ids are not names
            server = "connector"
        t = server + ":" + name if name else server
    elif t.startswith("cursor__"):
        m = re.match(r"^cursor__user-([A-Za-z]+)-(.+?)(?:___\d+)?$", t)
        t = "%s:%s" % (m.group(1).lower(), m.group(2).replace("_5f", "_")) if m else "cursor:other"
    elif "__" in t:
        server, _, name = t.partition("__")
        t = server + ":" + name
    return t if NAME_OK.match(t) and red(t) == t else "other"


def chain_check(path):
    """Height and verify result of a Cosmos chain; the verifier's own output is reduced to its status word and entry count."""
    out = {"verify": "unavailable", "entries": None, "height": None, "last_entry_utc": None}
    if not os.path.exists(path):
        out["verify"] = "missing"
        return out
    try:
        with open(path, "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 65536))
            last = [l for l in f.read().decode("utf-8", "replace").splitlines() if l.strip()][-1]
        r = json.loads(last)
        out["height"], out["last_entry_utc"] = r.get("height"), r.get("timestamp")
    except Exception:
        pass
    if os.path.exists(COSMOS):
        try:
            words = (subprocess.run([sys.executable, COSMOS, "verify", path], capture_output=True, text=True, timeout=300).stdout.strip().splitlines() or [""])[-1].split()
            if words and re.fullmatch(r"[A-Z-]{3,20}", words[0]):
                out["verify"] = words[0]
            if len(words) > 1 and words[1].isdigit():
                out["entries"] = int(words[1])
        except Exception:
            pass
    return out


def bridge_owner_verify():
    """The claude-bridge chain's own verifier (claude_bridge.py verify, read-only). The strict Cosmos verifier reads
    NOT-VALID because of 6 forks written by concurrent hooks before the append lock existed (2026-12-04/05); the bridge
    froze and audited exactly those forks, so its verifier reads VALID-FORKED while no new fork appears. Only the status
    word and the fork count are kept."""
    out = {"owner_verify": "unavailable", "audited_forks": None}
    script = os.path.join(os.path.dirname(BRIDGE_LEDGER), os.pardir, "claude_bridge.py")
    if not os.path.exists(script):
        return out
    try:
        r = subprocess.run([sys.executable, script, "verify"], capture_output=True, text=True, timeout=300)
        led = json.loads(r.stdout).get("ledger", {})
        if re.fullmatch(r"[A-Z-]{3,20}", str(led.get("status", ""))):
            out["owner_verify"] = led["status"]
        if isinstance(led.get("forks"), int):
            out["audited_forks"] = led["forks"]
    except Exception:
        pass
    return out


def refresh_actions():
    from zoneinfo import ZoneInfo
    et = ZoneInfo("America/New_York")
    red = redactor()
    by_event, by_side, by_tool = collections.Counter(), collections.Counter(), collections.Counter()
    sessions, sessions72 = set(), set()
    now = datetime.datetime.now(datetime.timezone.utc)
    top = now.replace(minute=0, second=0, microsecond=0)
    hours = [top - datetime.timedelta(hours=71 - i) for i in range(72)]
    hourly = {h: collections.Counter() for h in hours}
    first = last = None
    entries = skipped = 0
    if os.path.exists(FEED):
        for line in open(FEED, encoding="utf-8", errors="replace"):
            try:
                r = json.loads(line)
                stamp = datetime.datetime.strptime(str(r.get("timestamp"))[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=datetime.timezone.utc)
            except Exception:
                skipped += 1
                continue
            entries += 1
            ev = r.get("hook_event")
            ev = ev if isinstance(ev, str) and re.fullmatch(r"[A-Za-z]{1,40}", ev) else "other"
            side = SIDES.get(ev, "other")
            by_event[ev] += 1
            by_side[side] += 1
            if side == "tool_actions":
                label = tool_label(r.get("tool_name") or r.get("tool"), red)
                if label:
                    by_tool[label] += 1
            sid = r.get("session_id")
            if sid:
                sessions.add(hashlib.sha256(str(sid).encode()).digest())  # only counted, never kept
            first = stamp if first is None or stamp < first else first
            last = stamp if last is None or stamp > last else last
            h = stamp.replace(minute=0, second=0)
            if h in hourly:
                hourly[h][HOUR_KEY.get(side, "other")] += 1
                if sid:
                    sessions72.add(hashlib.sha256(str(sid).encode()).digest())
    iso = lambda d: d.strftime("%Y-%m-%dT%H:%M:%SZ") if d else None
    etf = lambda d: d.astimezone(et).strftime("%Y-%m-%d %-I:%M %p ET") if d else None
    buckets = [{"hour_et": h.astimezone(et).strftime("%Y-%m-%d %H:00"), "tools": hourly[h]["tools"], "prompts": hourly[h]["prompts"],
                "other": hourly[h]["other"]} for h in hours]
    try:
        chains = len(json.load(open(REGISTRY))["chains"])
    except Exception:
        chains = None
    try:
        reads = sum(1 for l in open(READS, encoding="utf-8") if l.strip())
    except OSError:
        reads = 0
    bridge, own = chain_check(BRIDGE_LEDGER), chain_check(LEDGER)
    bridge["chain_id"], own["chain_id"] = "claude-bridge-ledger-1", "excuse-my-recursion-ledger-1"
    bridge.update(bridge_owner_verify())
    sides = ["edgar_prompts", "tool_actions", "turn_ends", "subagent_ends", "task_events", "other"]
    doc = {"schema": "excuse-my-recursion.actions-summary/v1", "generated_et": ts(), "generated_utc": iso(now),
           "source": "the shared Claude action feed that the Claude Code hooks write on the studio host (GbotAR0 bridge)",
           "privacy": "aggregates only: counts by hook event, tool name and hour, plus a session count. No summaries, commands, arguments, paths, session ids, prompt text or other free text from the feed.",
           "feed": {"entries": entries, "skipped_lines": skipped, "distinct_sessions": len(sessions), "first_utc": iso(first), "last_utc": iso(last),
                    "first_et": etf(first), "last_et": etf(last)},
           "by_side": {k: by_side.get(k, 0) for k in sides},
           "by_hook_event": dict(by_event.most_common()),
           "distinct_tools": len(by_tool),
           "by_tool": [{"tool": k, "count": v} for k, v in sorted(by_tool.items(), key=lambda kv: (-kv[1], kv[0]))],
           "last_72h": {"hours": 72, "timezone": "America/New_York", "window_start_et": buckets[0]["hour_et"], "window_end_et": buckets[-1]["hour_et"],
                        "tools": sum(b["tools"] for b in buckets), "prompts": sum(b["prompts"] for b in buckets),
                        "other": sum(b["other"] for b in buckets), "distinct_sessions": len(sessions72), "buckets": buckets},
           "cosmos": {"claude_bridge": bridge, "this_repo": own, "registry_chains": chains},
           "this_repo": {"ollama_reads": reads, "commits": int(git("rev-list", "--count", "HEAD").stdout.strip() or 0)}}
    os.makedirs(os.path.dirname(ACTS), exist_ok=True)
    with open(ACTS, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=1, ensure_ascii=False)
        f.write("\n")
    s = doc["by_side"]
    return ("actions: %d in the feed (Edgar's prompts %d, tool actions %d, turn ends %d), %d tools, %d sessions; "
            "claude-bridge chain height %s %s (own verifier %s); this chain %s; %s Cosmos chains -> actions/actions-summary.json"
            % (entries, s["edgar_prompts"], s["tool_actions"], s["turn_ends"], len(by_tool), len(sessions),
               bridge["height"], bridge["verify"], bridge.get("owner_verify"), own["verify"], chains))


def cmd_actions(args):
    print(refresh_actions())
    return 0


def git(*a):
    return subprocess.run(["git", "-C", APP] + list(a), capture_output=True, text=True, timeout=120, env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))


def sync(args):
    msg = " ".join(args).strip() or "update"
    try:  # every sync (and so every ask) refreshes the Actions data first
        print(refresh_actions())
    except Exception as e:
        print("actions refresh skipped: %s" % type(e).__name__)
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
    try:
        a = json.load(open(ACTS))
        print("  actions: %d in the feed, last %s (summary from %s; run.exe actions)" % (a["feed"]["entries"], a["feed"]["last_et"], a["generated_et"]))
    except Exception:
        print("  actions: not counted yet (run.exe actions)")
    return cmd_cosmos([])


def main():
    a = sys.argv[1:]
    cmds = {"status": cmd_status, "transcribe": cmd_transcribe, "study": cmd_study, "ask": cmd_ask, "serve": cmd_serve,
            "actions": cmd_actions, "sync": sync, "cosmos": cmd_cosmos}
    if not a or a[0] not in cmds:
        print(__doc__.split("\n\n", 2)[2].split("Public repo")[0].rstrip())
        return 0 if not a or a[0] in ("--help", "-h") else 2
    return cmds[a[0]](a[1:])


if __name__ == "__main__":
    sys.exit(main() or 0)
