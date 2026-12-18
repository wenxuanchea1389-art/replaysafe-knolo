"""A deliberately narrow fixture oracle. No network, account or live data."""
from collections import defaultdict
from datetime import datetime
from pathlib import Path
import csv
import json

START = datetime.fromisoformat("2026-08-01T00:00:00+08:00")
END = datetime.fromisoformat("2026-08-02T00:00:00+08:00")


def fixture():
    with Path(__file__).with_name("events.csv").open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def summarize(rows):
    events = defaultdict(dict)
    out, duplicates = 0, 0
    review, deferred, captures, refunds = {}, {}, {}, defaultdict(list)
    for row in rows:
        when = datetime.fromisoformat(row["when"])
        if when.tzinfo is None:
            raise ValueError("ambiguous time")
        if not START <= when < END:
            out += 1
            continue
        key = (row["processor"], row["account"], row["event"])
        signature = tuple(sorted(dict(row, when=when).items()))
        duplicates += int(signature in events[key])
        events[key][signature] = dict(row, when=when)

    for key, variants in sorted(events.items()):
        if len(variants) != 1:
            review[key] = "conflict"
            continue
        row = next(iter(variants.values()))
        kind, basis = row["kind"], row["basis"]
        if kind in ("invoice", "advance"):
            deferred[key] = [kind, row["face_ccy"], int(row["face_minor"])]
            continue
        values = [row["settled_myr_minor"], row["fee_myr_minor"]]
        if not all(x.isdigit() for x in values):
            review[key] = "missing or invalid settlement"
            continue
        amount, fee = map(int, values)
        if kind == "capture" and basis in ("net", "gross") and (basis == "net" or amount >= fee):
            captures[key] = (amount if basis == "gross" else amount + fee, fee, row["when"])
        elif kind == "refund" and basis == "gross":
            refunds[(*key[:2], row["ref"])].append((key, amount, fee, row["when"]))
        else:
            review[key] = "unsupported event or basis"

    gross = sum(c[0] for c in captures.values())
    fees = sum(c[1] for c in captures.values())
    returned = 0
    for parent, group in refunds.items():
        total = sum(r[1] for r in group)
        if parent not in captures:
            reason = "orphan"
        elif total > captures[parent][0] or any(r[3] < captures[parent][2] for r in group):
            reason = "refund group inconsistent"
        else:
            returned += total
            fees += sum(r[2] for r in group)
            continue
        for key, *_ in group:
            review[key] = reason
    return dict(gross=gross, fees=fees, refunds=returned, net=gross-fees-returned,
                replays=duplicates, outside=out,
                review={"/".join(k): v for k, v in review.items()},
                deferred={"/".join(k): v for k, v in deferred.items()})


if __name__ == "__main__":
    print(json.dumps(summarize(fixture()), sort_keys=True, indent=2))
