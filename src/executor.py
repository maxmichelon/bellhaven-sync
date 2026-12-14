"""Apply one proposal to the CRM, safely.

apply(proposal, client, dry_run=True):
  1. Re-GET every target account and confirm the proposal's "before" values still hold.
     If anything changed since the proposal was made, mark it STALE and write nothing.
  2. Run the operations in order. A POST's new account_id replaces "$new" in later operations.
     Notes are APPENDED to the account's current note, with <date> filled in with today's date.
  3. Re-GET and verify every "after" value landed (parent_name too, when parent_id changed).
  4. Record the result in the decisions table (when a store is given and it isn't a dry run).

dry_run=True (the default) prints the method, URL and JSON body of every request and writes nothing.
"""
import json
from datetime import date

from src.crm_client import BASE_URL
from src.match import DATE_PLACEHOLDER


def as_text(value):
    return "" if value is None else str(value)


def fill_note(template, today):
    return template.replace(DATE_PLACEHOLDER, today)


def append_note(existing, new_line):
    existing = as_text(existing)
    return f"{existing}\n{new_line}" if existing else new_line


def resolve(value, new_ids):
    """Swap '$new' placeholders for real ids."""
    return new_ids.get(value, value) if isinstance(value, str) else value


def check_before(proposal, client):
    """Return (current accounts by id, list of problems)."""
    current, problems = {}, []
    for aid, fields in proposal["before"].items():
        acct = client.get(f"/accounts/{aid}")
        current[aid] = acct
        for field, expected in fields.items():
            if as_text(acct.get(field)) != as_text(expected):
                problems.append(f"{aid}.{field} is '{as_text(acct.get(field))}', expected '{as_text(expected)}'")
    return current, problems


def verify_after(proposal, client, new_ids, notes_written):
    """Return (problems, verified) where verified = {account_id: {field: value read back}}."""
    problems, verified = [], {}
    for key, fields in proposal["after"].items():
        if key in ("match_override", "review"):  # not CRM fields
            continue
        aid = new_ids.get(key, key)
        acct = client.get(f"/accounts/{aid}")
        verified[aid] = {field: acct.get(field) for field in fields}
        for field, expected in fields.items():
            expected = resolve(expected, new_ids)
            if as_text(acct.get(field)) != as_text(expected):
                problems.append(f"{aid}.{field} is '{as_text(acct.get(field))}', expected '{as_text(expected)}'")
        if aid in notes_written and not as_text(acct.get("note")).endswith(notes_written[aid]):
            problems.append(f"{aid}.note does not end with the note we appended")
    return problems, verified


def apply(proposal, client, dry_run=True, store=None, today=None, verbose=True):
    today = today or date.today().isoformat()
    result = {"proposal_id": proposal["proposal_id"], "type": proposal["type"], "dry_run": dry_run,
              "requests": [], "problems": [], "new_ids": {}, "status": ""}

    # 1. Stale check
    current, problems = check_before(proposal, client)
    if problems:
        result.update(status="stale", problems=problems)
        return _finish(result, store, dry_run, verbose)

    # 2. Operations, in order
    new_ids, notes_written = {}, {}
    for op in proposal["operations"]:
        target = op["path"].rsplit("/", 1)[-1] if op["method"] == "PATCH" else None
        body = {k: resolve(v, new_ids) for k, v in op["body"].items()}
        if op.get("append_note"):
            line = fill_note(op["append_note"], today)
            existing = current.get(target, {}).get("note") if target else ""
            if target and target not in current:  # an account we didn't pre-read: read its note now
                existing = client.get(f"/accounts/{target}").get("note")
            body["note"] = append_note(existing, line)
            notes_written[target or op.get("save_id_as")] = line
        request = {"method": op["method"], "url": BASE_URL + op["path"], "body": body}
        result["requests"].append(request)

        if dry_run:
            if op.get("save_id_as"):
                new_ids[op["save_id_as"]] = "<id from POST response>"
            continue
        try:
            response = client.post(op["path"], body) if op["method"] == "POST" else client.patch(op["path"], body)
        except Exception as exc:  # the API said no: stop here, record it
            result.update(status="failed", problems=[str(exc)])
            return _finish(result, store, dry_run, verbose)
        if op.get("save_id_as"):
            new_ids[op["save_id_as"]] = response["account_id"]
            if op["save_id_as"] in notes_written:
                notes_written[response["account_id"]] = notes_written.pop(op["save_id_as"])

    result["new_ids"] = new_ids
    on_approve = proposal.get("on_approve", {})
    if dry_run:
        if on_approve.get("save_override"):
            result["requests"].append({"method": "LOCAL", "url": "decisions.db match_overrides",
                                       "body": on_approve["save_override"]})
        result["status"] = "dry_run"
        return _finish(result, store, dry_run, verbose)

    # 3. Local side effects (no CRM write)
    if on_approve.get("save_override") and store:
        o = on_approve["save_override"]
        store.save_override(o["website_slug"], o["account_id"])

    # 4. Verify
    problems, verified = verify_after(proposal, client, new_ids, notes_written)
    result.update(status="verify_failed" if problems else "applied", problems=problems, verified=verified)
    return _finish(result, store, dry_run, verbose)


def _finish(result, store, dry_run, verbose):
    if verbose:
        print(f"== {result['type']} {result['proposal_id']}: {result['status']}")
        for req in result["requests"]:
            print(f"   {req['method']} {req['url']}")
            print("   " + json.dumps(req["body"], sort_keys=True))
        for problem in result["problems"]:
            print(f"   ! {problem}")
    if store and not dry_run:
        error = "; ".join(result["problems"]) or None
        store.record_result(result["proposal_id"], result, error)
    return result
