# Speaker notes

Allow about 10–12 minutes for eleven slides. Suggested speaking sections for a group are slides 1–4 [member A], 5–7 [member B], and 8–11 [member C]. Replace these placeholders with actual presenters and redistribute the sections if the group size differs.

1. **Opening.** Ask the audience to imagine rescoring yesterday's transactions after a model update. State the scope up front. This project tests two classifiers on Fraud, a second dataset on Rice, and one real PostgreSQL comparison.
2. **Motivation and related work.** SQL translation must represent each preprocessing step. PostgresML lets a SQL function call a deployed model. Both still perform model inference. A prediction table offers a third option when approximation is acceptable.
3. **Online paths.** Follow the diagram from the same raw input. The baseline scales the transaction and evaluates trees. The index thresholds four values and asks whether that tuple has a stored prediction. A collision can hide a distinction the teacher learned.
4. **Offline algorithm.** The target for binning is normally the teacher's training prediction. Information value rewards bins whose positive and negative class masses differ. The implementation uses a 0.2% improvement threshold. Explain why a Python miss votes over descendant leaves and why a rare leaf gets one vote even if it contains few transactions.
5. **Controls.** The classifier and the index see the same outer training partition. The 85,443-row Fraud test set includes 136 positives. It supplies all accuracy measurements, ten-row standalone timing samples and the full database batch. Five index rebuilds reuse one fitted model. The original sampler does not pair or seed the timing rows.
6. **Accuracy.** Explain macro F1 before reading the chart. Giving both classes equal weight makes rare-class errors visible. For Fraud all six Table 2 numbers per teacher match published rounding. On Rice, 0.9992 rounds to 1.00 whereas Table 2 prints 0.99. The driver's 90/10 split is a reason to report this row separately.
7. **Standalone latency.** Read the log axis. LGBM's first report was 194.85 ms per call; its fifth was 6.48 ms. The ratio of five-report means is about 2,331×, with substantial variance. In a separate test, 32 warm-up rows followed by 640 paired rows gave 12.64 ms and 0.0586 ms, about 216×. Interleaving also changes how quickly the index follows a model call. The two protocols cannot isolate warm-up alone.
8. **Database.** These times are for 85,443 rows, including separate encode and score stages. Five PGML reports averaged 2,337 ms. Five InferDB reports averaged 70.1 ms. Scaling took 891 ms in PGML versus 70 ms published, despite a broadly similar overall speedup. At equal positive-class recall the index generated 21 additional false alarms. PGML trains its own teacher on the training relation.
9. **Sparsity.** The native environment lets us intervene on key width and time hits and misses. With one or two features the test inputs all find a key, but macro F1 is only 0.500. The selected four features capture meaningful distinctions. Eight features increase specificity, yet more than a quarter of requests miss. Explain that a miss is still answered.
10. **Conclusion.** Discuss whether the deployment can tolerate extra false positives and amortize rebuilding after model changes. The width sweep supports a plausible explanation for the paper's Digits result. Digits remains unmeasured here.
11. **Evidence.** Point classmates to the local comparison CSV, source commit and exact scripts. Distinguish the authors' algorithms from our job harness, paired warm timings, measurement audit and width sweep.

## Questions from the audience

|Question|Answer|
|---|---|
|Why use an index?|Many requests share a discretized key. They can reuse a stored aggregate and skip most preprocessing and the entire tree traversal.|
|Does it preserve accuracy?|Fraud/XGB macro F1 changed from 0.9426 to 0.9043. Both match the paper at its printed precision, but the loss matters for fraud decisions.|
|What does the index cost?|Fraud/LGBM construction averaged 13.20 s elapsed. The published table-generation formula adds two nested timers, giving 18.19 s locally. The serialized trie alone uses 24,211 bytes.|
|How does dimensionality matter?|Potential cells multiply across dimensions; empirical miss rate depends on test probability mass. Width eight produced 80,481 occupied keys and 22,285 misses.|
|When can InferDB become slower?|Large fallback subtrees or an expensive embedding can dominate a cheap model. In the authors' Digits database row the index takes about 3.8 s against 2.1 s for PGML. Our Fraud runs show no reversal.|
|Are the machines comparable?|All runs were CPU only. The authors used ten EPYC 7742 cores; our batch used ten EPYC 9655P cores with 96 GiB. Standalone used eight EPYC 7702 cores with 32 GiB. Storage and database settings also differ.|
|What is original here?|The official software supplies binning, selection, inference and timers. Our work supplies independent execution, private PG startup, validation, timing audit, paired warm protocol and width sweep.|

