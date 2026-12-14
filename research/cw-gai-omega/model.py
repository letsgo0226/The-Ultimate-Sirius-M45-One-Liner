"""Bounded offline research model. No task commands or service adapters."""
import hashlib
import json
import re
from pathlib import Path
import subprocess

CORE = Path(__file__).with_name("CW_GAI_Omega.sh")
ID = re.compile(r"[a-z][a-z0-9-]{0,31}")
PIN = re.compile(r"[a-f0-9]{64}")
MAX_BUDGET = 128


def canonical(x):
    return json.dumps(x, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")


def hash_bytes(b):
    return hashlib.sha256(b).hexdigest()


def need(x, message):
    if not x:
        raise ValueError(message)


def catalog(rows):
    need(type(rows) is list and 1 <= len(rows) <= 32, "catalog size")
    need(len(canonical(rows)) <= 16384, "catalog bytes")
    names, keys, jobs = {}, set(), []
    for row in rows:
        need(type(row) is dict and set(row) == {"id", "pin", "task", "units", "deps"}, "closed schema")
        name, pin, task, units, deps = (row[k] for k in ("id", "pin", "task", "units", "deps"))
        need(type(name) is str and ID.fullmatch(name) and name not in names, "resident id")
        need(type(pin) is str and PIN.fullmatch(pin) and type(task) is str and ID.fullmatch(task), "source/task id")
        need((pin, task) not in keys, "duplicate pinned task")
        need(type(units) is int and 1 <= units <= MAX_BUDGET, "units")
        need(type(deps) is list and len(deps) <= len(names), "deps size")
        need(all(type(d) is str and d in names for d in deps) and len(set(deps)) == len(deps), "dependency must precede task")
        jobs.append([units, sorted(names[d] for d in deps)])
        names[name] = len(jobs) - 1
        keys.add((pin, task))
    return jobs


def oracle(initial, trace):
    """Verify each trace element independently of subprocess/core."""
    jobs = [[v, tuple(deps)] for v, deps in initial]
    n = len(jobs)
    cursor = 0
    for i in trace:
        ready = {k for k, (v, ds) in enumerate(jobs) if v and all(jobs[d][0] == 0 for d in ds)}
        need(type(i) is int and i in ready and all((i-cursor) % n <= (k-cursor) % n for k in ready), "bad trace")
        jobs[i][0] -= 1
        cursor = (i+1) % n
    return cursor, [[v, list(ds)] for v, ds in jobs]


def plan(rows, budget, previous=None, trusted_tip=None, stop=False, *, slice_units=None):
    need(type(stop) is bool, "external stop must be explicit")
    need(type(budget) is int and 0 <= budget <= MAX_BUDGET, "round budget")
    initial = catalog(rows)
    pins = [hash_bytes(canonical(rows)), hash_bytes(CORE.read_bytes()), hash_bytes(Path(__file__).read_bytes())]
    limit, trace, halted, parent = budget, [], False, None
    if previous is not None:
        need(type(previous) is bytes and len(previous) <= 4096, "checkpoint bounds")
        need(type(trusted_tip) is str and hash_bytes(previous) == trusted_tip, "checkpoint tip mismatch")
        c = json.loads(previous)
        need(type(c) is dict and set(c) == {"schema", "pins", "limit", "trace", "stopped", "parent"}, "checkpoint schema")
        need(canonical(c) == previous and type(c["schema"]) is int and c["schema"] == 1 and c["pins"] == pins, "checkpoint version/scope")
        need(type(c["limit"]) is int and 0 <= c["limit"] <= MAX_BUDGET, "checkpoint budget")
        need(type(c["trace"]) is list and len(c["trace"]) <= c["limit"] and type(c["stopped"]) is bool, "checkpoint fields")
        par = c["parent"]
        need(par is None or (type(par) is str and PIN.fullmatch(par)), "checkpoint parent")
        limit, trace, halted, parent = c["limit"], c["trace"], c["stopped"], trusted_tip
    else:
        need(trusted_tip is None, "missing checkpoint")
    cursor, jobs = oracle(initial, trace)
    if slice_units is None:
        slice_units = budget
    need(type(slice_units) is int and 0 <= slice_units <= budget, "slice budget")
    cap = min(slice_units, limit-len(trace))
    request = [cap, cursor, int(stop or halted), jobs]
    data = subprocess.run(["sh", str(CORE), "plan"], input=canonical(request), capture_output=True, timeout=5, check=True).stdout
    rem, u, flag, actual, more = json.loads(data)
    need(type(more) is list and len(more) <= cap and (not (stop or halted) or not more), "cap or stop bypass")
    end, expected = oracle(initial, trace + more)
    ready = any(v and all(expected[d][0] == 0 for d in ds) for v, ds in expected)
    need([rem, u, flag, actual] == [cap-len(more), end, int(stop or halted), expected], "inconsistent output")
    need(not (ready and rem and not flag), "premature stop")
    out = canonical(dict(schema=1, pins=pins, limit=limit, trace=trace+more, stopped=bool(flag), parent=parent))
    return out, hash_bytes(out), more
