#!/usr/bin/env python3
"""Run record for the timed cloud jobs, so two Claude accounts never do the same job twice.

  start <job> [--as backup]   claim this job's slot and push. Prints GO, TAKEOVER or SKIP.
  finish <job> [--as backup]  mark it finished (goes out with the run's final commit). Prints OK or TAKEN.
  backup                      for the second account: what did the first account miss? (waits up to 4 min for new requests)
  selftest
Records: logs/runs/<slot>.json
"""
import argparse, json, os, subprocess, sys, tempfile, time
from datetime import datetime, timedelta, timezone
from pathlib import Path

IST = timezone(timedelta(hours=5, minutes=30))
STUCK = timedelta(minutes=50)          # started this long ago and not finished = the run died (e.g. limit reached)
SHIFTS = ["11:15", "14:15", "17:15", "19:15"]
TIMED = {"office-day": ("09:15", lambda d: True), "content-week": ("10:00", lambda d: d.weekday() == 0),
         "seo-linkedin": ("10:00", lambda d: d.weekday() == 3), "money-month": ("10:00", lambda d: d.day == 1)}
JOBS = [*TIMED, "office-shift"]


def root():
    return Path(os.environ.get("HQ_ROOT") or Path(__file__).resolve().parent.parent)


def now():
    fake = os.environ.get("HQ_NOW")
    return datetime.fromisoformat(fake) if fake else datetime.now(IST)


def git(*a, ok=False):
    r = subprocess.run(["git", "-C", str(root()), *a], capture_output=True, text=True,
                       env={**os.environ, "GIT_EDITOR": "true"})
    if r.returncode and not ok:
        sys.exit(f"git {a[0]} failed: {r.stderr.strip()[-400:]}")
    return r


def at(day, hhmm):
    h, m = map(int, hhmm.split(":"))
    return day.replace(hour=h, minute=m, second=0, microsecond=0)


def slot(job, t):
    """(slot name, planned start). A shift belongs to the latest shift time that has passed (5 min early is fine)."""
    if job != "office-shift":
        return f"{t:%Y-%m-%d}-{job}", at(t, TIMED[job][0])
    past = [s for s in SHIFTS if at(t, s) <= t + timedelta(minutes=5)] or SHIFTS[:1]
    return f"{t:%Y-%m-%d}-{job}-{past[-1].replace(':', '')}", at(t, past[-1])


def read(name):
    p = root() / "logs/runs" / f"{name}.json"
    return json.loads(p.read_text()) if p.exists() else None


def write(name, rec):
    p = root() / "logs/runs" / f"{name}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(rec, indent=1) + "\n")
    return p


def state(name, job, planned, until=None):
    """missing | running | stuck | finished"""
    rec = read(name)
    if rec:
        if rec.get("finished"):
            return "finished"
        return "stuck" if now() - datetime.fromisoformat(rec["started"]) > STUCK else "running"
    # A run that forgot its record still leaves commits named after the job.
    for line in git("log", "-80", "--format=%aI %s", ok=True).stdout.splitlines():
        when, _, subj = line.partition(" ")
        when = datetime.fromisoformat(when)
        if "HQ cloud" in subj and job in subj and when >= planned - timedelta(minutes=5) and (not until or when < until):
            if "claim" not in subj:
                return "finished"
            return "stuck" if now() - when > STUCK else "running"
    return "missing"


def start(job, who):
    git("pull", "--rebase", "origin", "main")
    name, planned = slot(job, now())
    st = state(name, job, planned)
    if st in ("finished", "running"):
        return f"SKIP {name}: already {st} on the other run. Stop here: no work, no commit."
    old = read(name)
    rec = {"job": job, "by": who, "started": now().isoformat(timespec="seconds"), "finished": None}
    if old:
        rec["took_over_from"] = old["by"]
    p = write(name, rec)
    git("add", str(p))
    git("commit", "-q", "-m", f"HQ cloud: claim {name} ({who})", "--", str(p))
    for _ in range(4):
        if git("push", "-q", "origin", "HEAD:main", ok=True).returncode == 0:
            return f"{'TAKEOVER' if st == 'stuck' else 'GO'} {name}"
        if git("pull", "--rebase", "origin", "main", ok=True).returncode:
            git("rebase", "--skip", ok=True)      # same slot claimed by the other run first: drop our claim
        got = read(name)
        if got != rec:
            return f"SKIP {name}: the other run claimed it first. Stop here: no work, no commit."
        time.sleep(2)
    sys.exit("Could not push the claim. Do not start the work.")


def finish(job, who):
    names = sorted((root() / "logs/runs").glob(f"*-{job}*.json"))
    mine = [p for p in names if (r := json.loads(p.read_text()))["by"] == who and not r["finished"]]
    git("fetch", "-q", "origin", "main")
    if not mine:
        return "TAKEN: no open record of yours; another run may have taken this job over."
    p = mine[-1]
    live = git("show", f"origin/main:logs/runs/{p.name}", ok=True).stdout
    if live and json.loads(live)["by"] != who:
        return "TAKEN: the other account took this job over. Do not push duplicate results; keep only what it lacks."
    rec = json.loads(p.read_text())
    rec["finished"] = now().isoformat(timespec="seconds")
    write(p.stem, rec)
    return f"OK {p.stem}"


def missed():
    t, out = now(), []
    for job, (hhmm, due) in TIMED.items():
        if due(t) and t >= at(t, hhmm) + STUCK:
            name, planned = slot(job, t)
            if state(name, job, planned) in ("missing", "stuck"):
                out.append(job)
    if t >= at(t, SHIFTS[0]) + STUCK:
        name, planned = slot("office-shift", t)
        if t >= planned + STUCK and state(name, "office-shift", planned) in ("missing", "stuck"):
            out.append("office-shift")                      # only the latest shift; older ones are not worth repeating
    return out


def data_repo():
    for c in (os.environ.get("HQ_DATA"), root().parent / "ag-hq-data", Path.home() / "ag-hq-data"):
        if c and Path(c).is_dir():
            return Path(c)
    sys.exit("ag-hq-data checkout not found")


def unclaimed(data):
    subprocess.run(["git", "-C", str(data), "pull", "-q", "--ff-only", "origin", "main"], capture_output=True)
    log = root() / "logs/inbox-processed.txt"
    seen = set(log.read_text().split()) if log.exists() else set()
    return sorted({p.stem for k in ("answers", "tasks") for p in (data / "inbox" / k).glob("*.json")} - seen)


def stuck_desks():
    out = []
    for p in sorted((root() / "status").glob("*.json")):
        s = json.loads(p.read_text())
        try:
            since = datetime.fromisoformat(s["since"])
        except (KeyError, ValueError, TypeError):
            continue
        if s.get("state") == "working" and since.tzinfo and timedelta(0) < now() - since - STUCK < timedelta(hours=20):
            out.append(p.stem)
    return out


def backup(wait=240, step=30):
    git("pull", "--rebase", "origin", "main")
    data, t0 = data_repo(), time.time()
    ids = unclaimed(data)
    while ids and time.time() - t0 < wait:                 # the first account normally claims within a minute or two
        time.sleep(step)
        git("pull", "--rebase", "origin", "main")
        ids = unclaimed(data)
    jobs, desks = missed(), stuck_desks()
    if not (ids or jobs or desks):
        return "NOTHING: the first account is doing its work. Stop here: no work, no commit."
    lines = []
    if ids:
        lines.append("REQUESTS not picked up: " + " ".join(ids))
    if desks:
        lines.append("DESKS stuck as working: " + " ".join(desks))
    if jobs:
        lines.append("JOBS missed: " + " ".join(jobs))
    return "\n".join(lines)


def selftest():
    def sh(*a, cwd=None):
        subprocess.run(a, cwd=cwd, check=True, capture_output=True)
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        sh("git", "init", "-q", "--bare", "-b", "main", str(d / "o.git"))
        sh("git", "init", "-q", "--bare", "-b", "main", str(d / "data.git"))
        sh("git", "clone", "-q", str(d / "data.git"), str(d / "ag-hq-data"))
        (d / "ag-hq-data/inbox/tasks").mkdir(parents=True)
        for n in "ab":
            sh("git", "clone", "-q", str(d / "o.git"), str(d / n))
            for k, v in (("user.name", n), ("user.email", f"{n}@x")):
                sh("git", "config", k, v, cwd=d / n)
            if n == "a":
                (d / "a/logs").mkdir(); (d / "a/status").mkdir()
                (d / "a/logs/inbox-processed.txt").write_text("old\n"); (d / "a/status/x.json").write_text('{"state":"idle"}')
                sh("git", "add", "-A", cwd=d / "a"); sh("git", "commit", "-qm", "init", cwd=d / "a")
                sh("git", "push", "-q", "origin", "HEAD:main", cwd=d / "a")

        def on(n, when):
            os.environ.update(HQ_ROOT=str(d / n), HQ_NOW=f"2026-12-{when}:00+05:30", HQ_DATA=str(d / "ag-hq-data"))

        def ship(n):
            sh("git", "add", "-A", cwd=d / n); sh("git", "commit", "-qm", "result", cwd=d / n)
            sh("git", "pull", "-q", "--rebase", "origin", "main", cwd=d / n); sh("git", "push", "-q", "origin", "HEAD:main", cwd=d / n)

        on("a", "22T09:16"); assert start("office-day", "main").startswith("GO")
        on("b", "22T09:40"); assert start("office-day", "backup").startswith("SKIP")
        on("a", "22T09:50"); assert finish("office-day", "main").startswith("OK"); ship("a")
        on("b", "22T10:15"); assert backup(0).startswith("NOTHING")
        on("b", "22T12:15"); assert backup(0) == "JOBS missed: office-shift"
        assert start("office-shift", "backup") == "GO 2026-12-22-office-shift-1115"
        on("a", "22T12:16"); assert start("office-shift", "main").startswith("SKIP")     # first account came late
        on("b", "22T12:40"); assert finish("office-shift", "backup").startswith("OK"); ship("b")
        # the first account dies in the middle, the second takes over, the first wakes up again
        on("a", "22T14:15"); assert start("office-shift", "main").startswith("GO")
        on("b", "22T15:15"); assert "office-shift" in backup(0)
        assert start("office-shift", "backup").startswith("TAKEOVER")
        on("a", "22T15:30"); assert finish("office-shift", "main").startswith("TAKEN")
        on("b", "22T15:40"); assert finish("office-shift", "backup").startswith("OK"); ship("b")
        # both claim at the same moment: the second push loses
        on("a", "22T17:16"); git("pull", "--rebase", "origin", "main"); on("b", "22T17:16")
        real, done = globals()["git"], []

        def racing(*a, ok=False):
            if a[0] == "push" and not done:
                done.append(1); on("a", "22T17:16"); assert start("office-shift", "main").startswith("GO"); on("b", "22T17:16")
            return real(*a, ok=ok)
        globals()["git"] = racing
        try:
            assert start("office-shift", "backup").startswith("SKIP")
        finally:
            globals()["git"] = real
        assert read("2026-12-22-office-shift-1715")["by"] == "main"
        assert not git("status", "--porcelain").stdout and "rebase" not in git("status").stdout
        # a run without a record is still seen through its commit
        on("a", "24T10:20"); env = {"GIT_AUTHOR_DATE": "2026-12-24T10:10:00+05:30"}; os.environ.update(env)
        git("commit", "-q", "--allow-empty", "-m", "HQ cloud: seo-linkedin 2026-12-24"); git("pull", "--rebase", "origin", "main")
        git("push", "-q", "origin", "HEAD:main"); os.environ.pop("GIT_AUTHOR_DATE")
        on("b", "24T11:15"); assert backup(0) == "JOBS missed: office-day"
        (d / "ag-hq-data/inbox/tasks/n1.json").write_text("{}")
        assert "REQUESTS not picked up: n1" in backup(0)
    print("selftest OK")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for c in ("start", "finish"):
        s = sub.add_parser(c)
        s.add_argument("job", choices=JOBS)
        s.add_argument("--as", dest="who", choices=["main", "backup"], default="main")
    sub.add_parser("backup"); sub.add_parser("selftest")
    a = p.parse_args()
    if a.cmd == "selftest":
        return selftest()
    print(backup() if a.cmd == "backup" else start(a.job, a.who) if a.cmd == "start" else finish(a.job, a.who))


if __name__ == "__main__":
    main()
