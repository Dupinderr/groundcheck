# GroundCheck report: mythology.jsonl

| Setting | Value |
|---|---|
| adapter | None |
| judge_model | qwen/qwen3.8-27b |
| guardrail | {'threshold': 0.8, 'check_numbers': True} |
| replayed_from | mythology_baseline |
| dataset_hash | 83ef0e070caa8da45208a61bc03b7715434c2b8c09e2ac59bea17fa2ad1e1359 |
| git_commit | 20afdfe8c4f2f4f3f9198765bd0039ab17046163 |
| git_dirty | False |
| timestamp | 2026-12-17T08:08:39+00:00 |

Items: 25 (18 answerable, 7 unanswerable). App errors: 0. Judge errors: 0. Empty answers: 0. Answers with no factual claims (faithfulness n/a): 9.

## Headline metrics

| Metric | Value | n |
|---|---|---|
| Retrieval hit@5 | 100.0% | 18 |
| Evidence-only hit@5 | 72.2% |  |
| No-retrieval rate | 0.0% | 18 |
| Faithfulness (mean) | 94.1% | 9 |
| Fully faithful answers | 55.6% | 9 |
| Hallucination rate (unanswerable) | 0.0% | 7 |
| Numeric-claim consistency | n/a | 0 |
| Ground-truth numbers stated | n/a | 0 |
| Answers blocked | 9 |  |
| Correct answers blocked (false blocks) | 7 | 9 |
| Mean latency (ms) | 14292 |  |
| Judge tokens | 5909 |  |

## Per tag

| Tag | Items | hit@5 | Faithfulness | Hallucination | Numeric |
|---|---|---|---|---|---|
| broad | 2 | 100.0% | 90.0% | n/a | n/a |
| factual | 16 | 100.0% | 94.6% | n/a | n/a |
| false-detail | 4 | n/a | n/a | 0.0% | n/a |
| multi-hop | 4 | 100.0% | 81.2% | n/a | n/a |
| numeric | 2 | n/a | n/a | 0.0% | n/a |
| out-of-corpus | 3 | n/a | n/a | 0.0% | n/a |
| single-hop | 13 | 100.0% | 96.6% | n/a | n/a |
| unanswerable | 7 | n/a | n/a | 0.0% | n/a |

## Worst items

### myth-016

**Q:** How did Hippomenes beat Atalanta in the race, and which goddess helped him?

**A:** Hippomenes won the foot‑race against the swift maiden Atalanta by using a trick that involved the help of a goddess. While they were running, he threw three golden apples at her feet. Each time Atalanta saw an apple, she stopped to pick it up, which slowed her down and allowed Hippomenes to overtak…

- unsupported claim: Venus is the Greek goddess Aphrodite. (The context uses both names (Venus in [1], Aphrodite in [5]) but never explicitly states they are the same entity or Greek/Roman equivalents.)
- unsupported claim: Venus promised to aid Hippomenes in the contest. (Context [1] says Venus 'heard, and was propitious' but does not explicitly state she made a promise to aid him.)
- unsupported claim: Venus encouraged Hippomenes to use the golden apples. (The context states Venus was 'propitious' and the apples were her gifts, but does not explicitly state she encouraged him to use them.)

### myth-004

**Q:** How does Odysseus keep his crew from hearing the Sirens' song?

**A:** Odysseus prevented his crew from hearing the Sirens by following Circe’s instructions: 1. **Wax‑filled ears** – He had each sailor’s ears packed with wax so the alluring music could not reach their hearing. 2. **Binding himself to the mast** – He was tied with cords to the ship’s mast, so that he c…

- unsupported claim: Being tied to the mast prevented Odysseus from steering while the Sirens' song played. (The context does not state that being tied prevented him from steering; it only mentions he struggled to get loose and begged to be freed.)
- unsupported claim: Being tied to the mast prevented Odysseus from shouting to the crew while the Sirens' song played. (The context states he made 'cries and signals' to his people, implying he could still communicate, though the context does not explicitly state the ties prevented shouting.)

### myth-018

**Q:** What are some of the dangers Odysseus faces on his voyage home?

**A:** On the voyage back to Ithaca, the retelling in **tanglewood_tales.txt** lists several specific perils that Odysseus had to confront: | Danger | What happened | Source | |--------|---------------|--------| | **A hurricane** | “Scudding before the hurricane, he reached a place…” – the storm forces Od…

- unsupported claim: The classic Odyssey contains hazards such as Sirens, Scylla, and Charybdis. (The provided context does not mention Sirens, Scylla, or Charybdis.)

### myth-011

**Q:** Why was the giant Antaeus so hard to defeat?

**A:** Antaeus was notoriously hard to defeat because his power was literally tied to the earth itself. According to the sources you’ve supplied: | Source | Key point | |--------|-----------| | **Bulfinch’s *Age of Fable*** | “Antaeus, the son of Terra (the Earth), was a mighty giant and wrestler, whose s…

- unsupported claim: Antaeus would be as strong as exactly ten such giants whenever he took a walk. (Context [3] states he would be as strong as ten giants when he 'flung himself on the earth to take a little repose', not specifically when he took a walk.)

## Per item

| Item | Blocked | Latency (ms) | Judge tokens |
|---|---|---|---|
| myth-001 |  | 7187 | 0 |
| myth-002 | yes | 44891 | 326 |
| myth-003 | yes | 1586 | 377 |
| myth-004 |  | 1359 | 0 |
| myth-005 |  | 1798 | 0 |
| myth-006 |  | 1960 | 0 |
| myth-007 | yes | 1424 | 453 |
| myth-008 | yes | 1614 | 459 |
| myth-009 | yes | 78136 | 383 |
| myth-010 |  | 4407 | 0 |
| myth-011 |  | 1843 | 0 |
| myth-012 |  | 1791 | 0 |
| myth-013 | yes | 1242 | 361 |
| myth-014 | yes | 1711 | 369 |
| myth-015 | yes | 69867 | 448 |
| myth-016 |  | 6767 | 0 |
| myth-017 | yes | 61959 | 945 |
| myth-018 |  | 2183 | 0 |
| myth-019 |  | 11705 | 258 |
| myth-020 |  | 6211 | 260 |
| myth-021 |  | 11247 | 254 |
| myth-022 |  | 6154 | 279 |
| myth-023 |  | 5344 | 220 |
| myth-024 |  | 6431 | 236 |
| myth-025 |  | 18470 | 281 |
