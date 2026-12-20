#!/usr/bin/env python3
"""AzanGuru HQ task board CLI (stdlib only). Tasks live in tasks/<id>.json."""
import argparse, json, os, re, sys, tempfile
from datetime import datetime, timezone, timedelta

IST = timezone(timedelta(hours=5, minutes=30))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATUSES = ["open", "doing", "review", "done", "needs-owner", "blocked"]
PRIORITIES = ["high", "normal", "low"]
OWNER_TYPES = ["yesno", "text", "voice", "video", "file"]
MAX_ROUNDS = 2


def tasks_dir():
    return os.environ.get("HQ_TASKS_DIR") or os.path.join(ROOT, "tasks")


def agents_dir():
    return os.path.join(ROOT, ".claude", "agents")


def desks():
    d = agents_dir()
    names = [f[:-3] for f in os.listdir(d) if f.endswith(".md")] if os.path.isdir(d) else []
    return set(names) | {"owner"}


def now():
    return datetime.now(IST).isoformat(timespec="seconds")


def die(msg):
    print("error: " + msg, file=sys.stderr)
    sys.exit(1)


def check_desk(name, label):
    if name not in desks():
        die("unknown %s desk %r (valid: %s)" % (label, name, ", ".join(sorted(desks()))))


def path_for(tid):
    return os.path.join(tasks_dir(), tid + ".json")


def load(tid):
    p = path_for(tid)
    if not os.path.exists(p):
        die("task not found: " + tid)
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def save(t):
    os.makedirs(tasks_dir(), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=tasks_dir(), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(t, f, ensure_ascii=False, indent=1)
        f.write("\n")
    os.replace(tmp, path_for(t["id"]))


def slug(s):
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return (s[:40].strip("-")) or "task"


def event(t, by, ev, note=""):
    t["history"].append({"at": now(), "by": by, "event": ev, "note": note})
    t["updated"] = now()


def cmd_new(a):
    check_desk(a.to, "to")
    check_desk(a.frm, "from")
    if a.due and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", a.due):
        die("--due must be YYYY-MM-DD")
    needs = None
    if a.needs_owner_type or a.to == "owner":
        typ = a.needs_owner_type or "text"
        if typ not in OWNER_TYPES:
            die("needs-owner-type must be one of " + "/".join(OWNER_TYPES))
        needs = {"type": typ, "question": a.question or a.title, "options": a.option or []}
    status = "needs-owner" if (a.to == "owner" or needs) else "open"
    ts = datetime.now(IST).strftime("%Y%m%d-%H%M%S")
    tid = ts + "-" + slug(a.title)
    n = 2
    while os.path.exists(path_for(tid)):
        tid = "%s-%s-%d" % (ts, slug(a.title), n)
        n += 1
    t = {"id": tid, "title": a.title, "from": a.frm, "to": a.to, "status": status,
         "priority": a.priority, "brief": a.brief, "inputs": a.input or [], "outputs": [],
         "needs_owner": needs, "due": a.due, "ref": a.ref, "created": now(), "updated": now(), "history": []}
    event(t, a.frm, "created", "status " + status)
    save(t)
    print(tid)


def cmd_list(a):
    d = tasks_dir()
    rows = []
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if f.endswith(".json"):
            with open(os.path.join(d, f), encoding="utf-8") as fh:
                t = json.load(fh)
            if a.to and t["to"] != a.to:
                continue
            if a.status and t["status"] != a.status:
                continue
            rows.append(t)
    order = {"high": 0, "normal": 1, "low": 2}
    rows.sort(key=lambda t: (order.get(t["priority"], 1), t["due"] or "9999", t["created"]))
    for t in rows:
        print("%s | %s | %s->%s | %s | %s | due %s" % (t["id"], t["status"], t["from"], t["to"], t["priority"], t["title"], t["due"] or "-"))
    if not rows:
        print("(none)")


def cmd_show(a):
    print(json.dumps(load(a.id), ensure_ascii=False, indent=1))


def cmd_move(a):
    if a.status not in STATUSES:
        die("status must be one of " + ", ".join(STATUSES))
    check_desk(a.by, "by")
    t = load(a.id)
    old = t["status"]
    t["status"] = a.status
    for o in a.output or []:
        if o not in t["outputs"]:
            t["outputs"].append(o)
    if a.status == "review":
        t["to"] = "guardian" if "guardian" in desks() else t["to"]
        t.setdefault("maker", None)
        t["maker"] = t["maker"] or a.by
    event(t, a.by, "move", "%s -> %s. %s" % (old, a.status, a.note or ""))
    save(t)
    print("%s: %s -> %s" % (t["id"], old, a.status))


def cmd_reopen(a):
    check_desk(a.to, "to")
    check_desk(a.by, "by")
    t = load(a.id)
    rounds = sum(1 for h in t["history"] if h["event"] == "reopen") + 1
    if rounds > MAX_ROUNDS:
        t["status"] = "needs-owner"
        t["to"] = "owner"
        t["needs_owner"] = t.get("needs_owner") or {"type": "text", "question": "Guardian rejected twice: %s. Kya karein?" % t["title"], "options": []}
        event(t, a.by, "escalated", "failed %d rounds. last reason: %s" % (MAX_ROUNDS, a.note))
        save(t)
        print("%s: escalated to owner after %d failed rounds" % (t["id"], MAX_ROUNDS))
        return
    t["status"] = "open"
    t["to"] = a.to
    event(t, a.by, "reopen", "round %d/%d: %s" % (rounds, MAX_ROUNDS, a.note))
    save(t)
    print("%s: reopened to %s (round %d/%d)" % (t["id"], a.to, rounds, MAX_ROUNDS))


def cmd_say(a):
    """Post a message into the HQ team chat (the founder reads it on his phone)."""
    check_desk(a.frm, "from")
    if a.to:
        check_desk(a.to, "to")
    text = a.text.strip()
    if not text or len(text) > 1500:
        die("--text must be 1-1500 characters")
    d = os.path.join(os.environ.get("HQ_CHAT_DIR") or os.path.join(ROOT, "chat"))
    os.makedirs(d, exist_ok=True)
    name = datetime.now(IST).strftime("%Y%m%d-%H%M%S-%f") + "-" + a.frm + ".json"
    with open(os.path.join(d, name), "w", encoding="utf-8") as f:
        json.dump({"from": a.frm, "to": a.to, "text": text, "links": a.link or [], "at": now()}, f, ensure_ascii=False, indent=1)
    print("chat/" + name)


def cmd_desk(a):
    """Show a desk as working / done / waiting / idle on the live office screen."""
    check_desk(a.desk, "desk")
    p = os.path.join(ROOT, "status", a.desk + ".json")
    s = {}
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            s = json.load(f)
    s.update(state=a.state, progress={"working": 50, "done": 100}.get(a.state, 0), since=now(), updated=now()[:10])
    if a.task:
        s["task"] = a.task
    s["needs"] = a.needs or ""
    with open(p, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)
    print(a.desk, a.state)


def build_parser():
    p = argparse.ArgumentParser(prog="task.py", description="HQ task board")
    p.add_argument("--selftest", action="store_true")
    sp = p.add_subparsers(dest="cmd")
    n = sp.add_parser("new")
    n.add_argument("--to", required=True)
    n.add_argument("--from", dest="frm", required=True)
    n.add_argument("--title", required=True)
    n.add_argument("--brief", required=True)
    n.add_argument("--priority", choices=PRIORITIES, default="normal")
    n.add_argument("--due")
    n.add_argument("--input", action="append")
    n.add_argument("--ref", help="inbox id this task came from (founder's chat/phone)")
    n.add_argument("--needs-owner-type")
    n.add_argument("--question")
    n.add_argument("--option", action="append")
    n.set_defaults(fn=cmd_new)
    y = sp.add_parser("say")
    y.add_argument("--from", dest="frm", required=True)
    y.add_argument("--to")
    y.add_argument("--text", required=True)
    y.add_argument("--link", action="append", help="out/... file to open from the chat")
    y.set_defaults(fn=cmd_say)
    k = sp.add_parser("desk")
    k.add_argument("desk")
    k.add_argument("state", choices=["working", "done", "waiting", "idle"])
    k.add_argument("--task")
    k.add_argument("--needs")
    k.set_defaults(fn=cmd_desk)
    l = sp.add_parser("list")
    l.add_argument("--to")
    l.add_argument("--status")
    l.set_defaults(fn=cmd_list)
    s = sp.add_parser("show")
    s.add_argument("id")
    s.set_defaults(fn=cmd_show)
    m = sp.add_parser("move")
    m.add_argument("id")
    m.add_argument("status")
    m.add_argument("--by", required=True)
    m.add_argument("--note")
    m.add_argument("--output", action="append")
    m.set_defaults(fn=cmd_move)
    r = sp.add_parser("reopen")
    r.add_argument("id")
    r.add_argument("--to", required=True)
    r.add_argument("--by", required=True)
    r.add_argument("--note", required=True)
    r.set_defaults(fn=cmd_reopen)
    return p


def selftest():
    with tempfile.TemporaryDirectory() as td:
        os.environ["HQ_TASKS_DIR"] = td
        p = build_parser()

        def run(*argv):
            a = p.parse_args(list(argv))
            a.fn(a)
        import io, contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            run("new", "--to", "image-studio", "--from", "content-strategist", "--title", "Fix logo", "--brief", "b")
            tid = buf.getvalue().strip()
            assert load(tid)["status"] == "open"
            run("new", "--to", "owner", "--from", "chief-of-staff", "--title", "Approve 15 Dec", "--brief", "b", "--needs-owner-type", "yesno", "--option", "Approve")
            run("move", tid, "doing", "--by", "image-studio")
            run("move", tid, "review", "--by", "image-studio", "--output", "out/x.png")
            assert load(tid)["status"] == "review" and load(tid)["outputs"] == ["out/x.png"]
            run("reopen", tid, "--to", "image-studio", "--by", "guardian", "--note", "r1")
            assert load(tid)["status"] == "open"
            run("move", tid, "review", "--by", "image-studio")
            run("reopen", tid, "--to", "image-studio", "--by", "guardian", "--note", "r2")
            run("move", tid, "review", "--by", "image-studio")
            run("reopen", tid, "--to", "image-studio", "--by", "guardian", "--note", "r3")
            t = load(tid)
            assert t["status"] == "needs-owner" and t["to"] == "owner", t["status"]
            run("list", "--to", "owner")
            assert any(x["to"] == "owner" for x in [load(f[:-5]) for f in os.listdir(td)])
        try:
            with contextlib.redirect_stderr(io.StringIO()):
                run("new", "--to", "nobody", "--from", "owner", "--title", "t", "--brief", "b")
            raise AssertionError("bad desk accepted")
        except SystemExit:
            pass
    print("selftest OK")


def main():
    p = build_parser()
    a = p.parse_args()
    if a.selftest:
        return selftest()
    if not a.cmd:
        p.print_help()
        return
    a.fn(a)


if __name__ == "__main__":
    main()
