"""Offline eligibility only. No job is executed and no trust anchor is minted."""
from dataclasses import dataclass
from hashlib import sha256
from hmac import compare_digest
import json
import re

ID = re.compile(r"[a-z][a-z0-9-]{0,31}")
HEX = re.compile(r"[0-9a-f]{64}")
OUTCOME = {"ok", "retry", "failed", "blocked", "stopped", "unknown", "pending"}
LIMIT = 8192


@dataclass(frozen=True)
class Authority:
    scope: str
    job: str
    epoch: int
    registry: str
    verifier: str
    tip: str
    receipt_sha256: str
    prerequisites: tuple[str, ...]


def canonical(record):
    return json.dumps(record, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")


def _ascii_name(value):
    return type(value) is str and ID.fullmatch(value) is not None


def _hex(value):
    return type(value) is str and HEX.fullmatch(value) is not None


def _unique(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError("duplicate field")
        obj[k] = v
    return obj


FIELDS = {"schema", "scope", "job", "epoch", "registry", "verifier", "tip", "status", "tasks"}


def decision(authority, receipt, *, stop):
    """Authority must be current, independently obtained and non-worker-writable."""
    if stop is True:
        return "STOPPED"
    if stop is not False or type(authority) is not Authority:
        return "BLOCK_AUTHORITY"
    a = authority
    if (not _ascii_name(a.scope) or not _ascii_name(a.job)
        or type(a.epoch) is not int or not 0 <= a.epoch < 1 << 63
        or not all(map(_hex, (a.registry, a.verifier, a.tip, a.receipt_sha256)))
        or type(a.prerequisites) is not tuple or not 1 <= len(a.prerequisites) <= 32
        or not all(map(_ascii_name, a.prerequisites))
        or len(set(a.prerequisites)) != len(a.prerequisites)):
        return "BLOCK_AUTHORITY"
    if type(receipt) is not bytes or not 1 <= len(receipt) <= LIMIT:
        return "BLOCK_RECEIPT"
    if not compare_digest(sha256(receipt).hexdigest(), a.receipt_sha256):
        return "BLOCK_DIGEST"
    try:
        r = json.loads(receipt.decode("ascii"), object_pairs_hook=_unique)
        if type(r) is not dict or set(r) != FIELDS or canonical(r) != receipt:
            return "BLOCK_RECEIPT"
    except (ValueError, TypeError, RecursionError):
        return "BLOCK_RECEIPT"
    if (type(r["schema"]) is not int or r["schema"] != 1
        or type(r["epoch"]) is not int
        or [r[k] for k in ("scope", "job", "epoch", "registry", "verifier", "tip")]
           != [a.scope, a.job, a.epoch, a.registry, a.verifier, a.tip]):
        return "BLOCK_SCOPE"
    states = r["tasks"]
    if (type(states) is not dict or not 1 <= len(states) <= 32
        or any(not _ascii_name(k) or type(v) is not str or v not in OUTCOME
               for k, v in states.items())):
        return "BLOCK_RECEIPT"
    if r["status"] != "TERMINAL" or any(states.get(k) != "ok" for k in a.prerequisites):
        return "BLOCK_PREREQUISITE"
    return "ELIGIBLE_OFFLINE"
