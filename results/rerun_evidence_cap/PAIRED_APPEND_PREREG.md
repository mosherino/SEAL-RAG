# Pre-registration: paired replace vs append (one SEAL run, two answers) — written before any run

Why: Reviewer 2 asked for "a variant with identical micro-queries that appends instead of replacing".
The earlier replace and append runs were separate runs; micro-queries matched in only 93–95 of 200 questions.

Design: commit 9563435 (b3cfd0e + usage-counter fix for the append call), `scripts/rerun_seal.py --paired-append`. SEAL runs once per question; the replace
answer is the normal SEAL answer (≤ k ranked passages). A second answer is generated from the SAME final state
with the whole accumulated pool (append). Controller not rerun → identical retrieval, micro-queries, ledger and
repair reasoning. Same judge (gpt-4o) for both answers.

Runs (2WikiMultiHopQA, same 200 questions as before, L = 5, controller gpt-4o-mini):
1. k = 1, answer step gpt-4o-mini
2. k = 5, answer step gpt-4o-mini
3. k = 5, answer step gemma3:4b (local)

Primary test (fixed in advance): run 3, exact McNemar replace vs append; "replace wins" if p < 0.05.
Runs 1–2: reported as they come (difference, 95% paired bootstrap CI, McNemar p).
All three results are reported whatever they show; no reruns, no other k, no tuning.
Cost caps: $2 / $3 / $3 (expected total about $4–5).
