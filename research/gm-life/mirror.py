"""Bounded gap reflection; never invent evidence."""
def reflect(observed):
    required=("population","comparator","functional_outcomes","adverse_events","followup","external_validation")
    gaps=[k for k in required if not observed.get(k)]
    tasks=[{"missing":k,"action":"seek independent evidence"} for k in gaps]
    return {"gaps":gaps,"tasks":tasks,"clinical_status":"unknown"}
def iterate(observed,limit=8):
    if type(limit)!=int or not 1<=limit<=8: raise ValueError("budget")
    history=[]
    for _ in range(limit):
        r=reflect(observed)
        if history and history[-1]==r: break
        history.append(r)
    return {"history":history,"stop":"external evidence required" if r["gaps"] else "independent review required"}


# This evidence ledger is separate from the compatibility demonstrator above.
# Coverage of a review condition is not a clinical endpoint or a proof.
REVIEW_REQUIREMENTS = ("population", "comparator", "functional_outcomes",
                       "adverse_events", "followup", "external_validation")
REVIEW_STATUSES = ("accepted", "rejected", "withdrawn", "unresolved")
MAX_ROUNDS = 8
MAX_RECORDS = 256


def _provenance(value):
    if (not isinstance(value, str) or not 1 <= len(value) <= 256
            or value != value.strip() or not value.isprintable()):
        raise ValueError("invalid provenance identifier")
    return value


def reconcile(adjudications, discover, *, limit=MAX_ROUNDS):
    """Track explicit eligibility reviews and bounded discovery without inferring efficacy.

    adjudications is a list/tuple of round batches; each batch supplies
    (requirement, provenance_id, status) records from an external reviewer.
    discover(gaps, known_provenance) returns an iterable of provenance IDs, not
    reviews. A ("*", provenance_id, "withdrawn") record masks all accepted
    uses of a retracted source; corrections should use a new provenance ID.
    New discovery is always unadjudicated. The caller owns any I/O,
    timeout, evidence appraisal and verification of the submitted identifiers.
    """
    from itertools import islice

    if type(limit) is not int or not 1 <= limit <= MAX_ROUNDS:
        raise ValueError("invalid round budget")
    if (not isinstance(adjudications, (list, tuple))
            or len(adjudications) > limit or not callable(discover)):
        raise ValueError("invalid review batches or discovery callback")

    batches = []
    events = 0
    for batch in adjudications:
        if not isinstance(batch, (list, tuple)):
            raise ValueError("review batch must be a list or tuple")
        events += len(batch)
        if events > MAX_RECORDS:
            raise ValueError("review event budget exceeded")
        clean = {}
        for row in batch:
            if not isinstance(row, (list, tuple)) or len(row) != 3:
                raise ValueError("invalid review record")
            requirement, provenance, status = row
            key = (requirement, _provenance(provenance))
            valid = ((requirement in REVIEW_REQUIREMENTS and status in REVIEW_STATUSES)
                     or (requirement == "*" and status == "withdrawn"))
            if not valid or key in clean:
                raise ValueError("invalid or duplicate review record")
            clean[key] = status
        batches.append(clean)

    known = set()
    ledger = {}
    history = []
    stop = "round budget exhausted"
    for index in range(limit):
        batch = batches[index] if index < len(batches) else {}
        changed = []
        for (requirement, provenance), status in sorted(batch.items()):
            key = (requirement, provenance)
            previous = ledger.get(key)
            known.add(provenance)
            if previous != status:
                ledger[key] = status
                changed.append({"requirement": requirement, "provenance": provenance,
                                "previous": previous, "status": status})
        if len(known) > MAX_RECORDS:
            raise ValueError("provenance budget exceeded")

        retracted = {source for (requirement, source), status in ledger.items()
                     if requirement == "*" and status == "withdrawn"}
        covered = {requirement for (requirement, source), status in ledger.items()
                   if status == "accepted" and source not in retracted}
        gaps = tuple(k for k in REVIEW_REQUIREMENTS if k not in covered)
        fresh = set()
        if gaps:
            incoming = discover(gaps, tuple(sorted(known)))
            if isinstance(incoming, (str, bytes, dict)):
                raise ValueError("discovery must return an iterable of provenance IDs")
            incoming = list(islice(incoming, MAX_RECORDS + 1))
            if len(incoming) > MAX_RECORDS:
                raise ValueError("discovery batch budget exceeded")
            fresh = {_provenance(p) for p in incoming} - known
            if len(known) + len(fresh) > MAX_RECORDS:
                raise ValueError("provenance budget exceeded")
            known.update(fresh)
        history.append({"round": index + 1, "gaps": list(gaps), "changes": changed,
                        "new_provenance": sorted(fresh)})
        if index + 1 >= len(batches):
            if not gaps:
                stop = "review requirements covered; clinical appraisal separate"
                break
            if not fresh and not changed:
                stop = "no new provenance or reviews"
                break

    return {"history": history,
            "gaps": list(gaps),
            "review_ledger": [{"requirement": k, "provenance": p, "status": s}
                              for (k, p), s in sorted(ledger.items())],
            "unreviewed_provenance": sorted(known - {p for _, p in ledger}),
            "stop": stop,
            "clinical_status": "unknown",
            "clinical_elac": "?", "clinical_elmsc": "?"}
