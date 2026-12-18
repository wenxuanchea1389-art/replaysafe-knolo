# NETMINOR · Which amount belongs in the cash report?

For this synthetic dataset, an earned capture has two monetary views. Keep the order currency and face amount as evidence only. Sum the processor's settled MYR minor units, never an estimated conversion of the face amount. A gross settlement contributes gross minus fee. A net settlement already includes the reported fee. Recover gross as net plus fee for disclosure only, then deduct the fee exactly once. Do not silently infer a missing settlement or invent an exchange rate.

Example A was billed USD 100.00. Its statement reports MYR 418.00 net and MYR 12.00 in fees. Recognize MYR 430.00 gross, MYR 12.00 fees and MYR 418.00 net. Reporting MYR 406.00 deducts the same fee twice. A pending invoice and an unearned advance are separate from earned cash.
