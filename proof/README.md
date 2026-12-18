# Offline checks on the synthetic image

Knolo Box 0.1.2 built the V5 image from only four local skill files. The tests used @knolo/core 6.2.4, @knolo/mcp 0.2.4 and @knolo/cli 6.2.11 on Node 24.24.0. The image, receipts and evidence contain only the synthetic example and its retrieval metadata.

Each query in retrieval.json was sent via knolo_search over stdio with imageIds set to ["skills"]. The search returned one chunk in each case. The CLI exported each audit record with --redact. Verification checked the record and replayed the result. The four corresponding .cite.txt files contain unmodified JSON citations. In a separate negative check, setting the first hit's objectId digest to 64 zeros made each receipt fail verification with a query result root mismatch.

For a reviewer who already has the specified CLI, run the following commands inside this directory.

```sh
knolo verify skills.v5
for key in NETMINOR WINDOWEDGE LINKBACK REPLAYKEY fees time refund duplicate
do
  knolo receipt verify "$key.receipt.json" --pack skills.v5
  knolo receipt cite "$key.receipt.json" --pack skills.v5
done
```

The pinned bytes allow replay without the original machine. Receipts attest to retrieval integrity only. Use the separate Python tests for fixture arithmetic. No real monetary activity is represented.

## Four additional natural-language searches

The time query uses partial matching. The other three use all-term matching. All four use the same image and CLI.
The altered-hit control above was run only on the four original keyword cases.

| File prefix | Search | Matches in rank order |
| --- | --- | --- |
| fees | net settlement fee | settled-value |
| time | unearned advance cutoff | settled-value, cutoff-review |
| refund | orphan refunds | refund-link |
| duplicate | callbacks disagree | replay-control |
