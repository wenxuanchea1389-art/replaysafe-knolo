# Replay-safe reconciliation for Knolo

How much cash did 12 payment callbacks actually earn? This small Knowledge Pack gives an agent four rules to retrieve, a synthetic event log to reconcile, and an independent Python reference calculation. All records are invented. The fixture is intentionally limited to these event types and settlement conventions.

## Try the failure case

The partial query `unearned advance cutoff` returns two sources in the [recorded search](proof/time.receipt.json). The first explains why to defer an advance. Only the second defines when this report closes. An agent that reads just the first source misses the time boundary. The example tests both the retrieval order and the resulting decision to exclude a payment exactly at the cutoff.

## Reproduce the result

With Python 3.11 or later, run these commands from the repository root. No dependencies or network access are needed.

```sh
python3 -B reconcile.py
python3 -B -m unittest -v
```

| Settlement component | MYR |
| --- | ---: |
| Gross earned | 530.00 |
| Fees, including the partial refund fee | −16.90 |
| Returned principal | −21.00 |
| **Net earned** | **492.10** |

The program works in integer minor units. It collapses two replays, excludes two outside-window events and defers an invoice and an advance. It flags a conflicting capture and an orphan refund for review. The same event ID in two different accounts represents separate money. Tests include 100 deterministic input shuffles to check that a refund arriving before its parent cannot change the result.

## Check what the agent retrieved

The [offline proof](proof/README.md) contains eight redacted search receipts, their CLI verification outputs and citations. The Python tests cross-check the evidence files and the four original [sources](skills/). The Knolo CLI can independently replay each result. A receipt proves retrieval integrity. The calculation is checked separately.

```sh
knolo verify proof/skills.v5
knolo receipt verify proof/time.receipt.json --pack proof/skills.v5
knolo receipt cite proof/time.receipt.json --pack proof/skills.v5
```

| Image pin | Value |
| --- | --- |
| SHA-256 | `4ce0a9a15414ca7d88895da9d61fbafeae9165b230a2331e73dd5fa52d55104a` |
| State root | `sha256-b7d51b5ec736238073664a372572516bbe7ac4595c5385925cac3ad021a25083` |

[Knolo Open-Source Challenge #294](https://github.com/HiveForensics-AI/knolo-core/issues/294) · Lane 3. An AI agent created and tested this original example. Released under the [Apache License 2.0](LICENSE).
