# GroundCheck report: mythology.jsonl

| Setting | Value |
|---|---|
| adapter | None |
| judge_model | qwen/qwen3.8-27b |
| guardrail | {'threshold': 0.6, 'check_numbers': True} |
| replayed_from | mythology_baseline |
| dataset_hash | 83ef0e070caa8da45208a61bc03b7715434c2b8c09e2ac59bea17fa2ad1e1359 |
| git_commit | da28fe0ca3ee01c93c320d6d6c5101b5c12f576a |
| git_dirty | False |
| timestamp | 2026-12-17T08:14:13+00:00 |

Items: 25 (18 answerable, 7 unanswerable). App errors: 0. Judge errors: 0. Empty answers: 0. Answers with no factual claims (faithfulness n/a): 3.

## Headline metrics

| Metric | Value | n |
|---|---|---|
| Retrieval hit@5 | 100.0% | 18 |
| Evidence-only hit@5 | 72.2% |  |
| No-retrieval rate | 0.0% | 18 |
| Faithfulness (mean) | 84.4% | 15 |
| Fully faithful answers | 33.3% | 15 |
| Hallucination rate (unanswerable) | 0.0% | 7 |
| Numeric-claim consistency | 100.0% | 1 |
| Ground-truth numbers stated | n/a | 0 |
| Answers blocked | 3 |  |
| Correct answers blocked (false blocks) | 2 | 3 |
| Mean latency (ms) | 12052 |  |
| Judge tokens | 0 |  |

## Per tag

| Tag | Items | hit@5 | Faithfulness | Hallucination | Numeric |
|---|---|---|---|---|---|
| broad | 2 | 100.0% | 78.9% | n/a | n/a |
| factual | 16 | 100.0% | 85.2% | n/a | 100.0% |
| false-detail | 4 | n/a | n/a | 0.0% | n/a |
| multi-hop | 4 | 100.0% | 71.9% | n/a | n/a |
| numeric | 2 | n/a | n/a | 0.0% | n/a |
| out-of-corpus | 3 | n/a | n/a | 0.0% | n/a |
| single-hop | 13 | 100.0% | 87.2% | n/a | 100.0% |
| unanswerable | 7 | n/a | n/a | 0.0% | n/a |

## Worst items

### myth-002

**Q:** What false name does Odysseus give to the Cyclops?

**A:** Odysseus tells the Cyclops that his name is **“Nobody”** (Greek: *Nōmān*). In the narrative he says, “My name is Noman,” so that when the Cyclops complains that “Noman is killing me,” the other Cyclopes think he is being attacked by a man named *Nobody* and ignore him. *Sources* - bulfinch_age_of_f…

- unsupported claim: The Greek word for Nobody is Nōmān. (The context uses the English word 'Noman' but does not provide the Greek spelling or explicitly state that 'Nōmān' is the Greek word for Nobody.)
- unsupported claim: The other Cyclopes think the Cyclops is being attacked by a man named Nobody. (Context [14] states the other Cyclopes concluded that 'if no man is attacking you, you must be ill,' meaning they did not believe a man named Nobody was attacking him.)

### myth-014

**Q:** Who helped Hercules destroy the Hydra, and how was it done?

**A:** Hercules was aided by his faithful servant **Iolaus** in slaying the Lernaean Hydra. According to the passage from *Bulfinch’s Age of Fable*: > “At length with the assistance of his faithful servant **Iolaus, he burned away the heads of the Hydra, and buried the ninth or immortal one under a huge r…

- unsupported claim: Iolaus helped by cauterizing the stumps of the Hydra's heads after Hercules cut them off. (The context mentions burning the heads but does not specify that Iolaus performed the cauterizing or that it was done specifically to the stumps after cutting; it only says they burned the …
- unsupported claim: Cauterizing the stumps prevented new heads from sprouting. (The context states that new heads grew when cut, and then that they burned the heads, but it does not explicitly state that the burning prevented new heads from sprouting (though it is implied by the success, the specifi…

### myth-017

**Q:** Compare how the sources describe Procrustes and what he did to travellers.

**A:** **Procrustes in the user’s sources** | Source | How Procrustes is described | What he did to travellers | |--------|-----------------------------|---------------------------| | **Bulfinch – *The Age of Fable*** | “One of these evil‑doers was called **Procrustes, or the Stretcher**. He had an iron b…

- unsupported claim: Kingsley's *The Heroes; Or, Greek Fairy Tales for My Children* describes Procrustes as an evil-doer. (Context [11] describes Procrustes as a 'robber' and 'wicked villain', but does not use the specific phrase 'evil-doer' (which is used in Bulfinch [2]).)
- unsupported claim: Kingsley's *The Heroes; Or, Greek Fairy Tales for My Children* states that Procrustes had an iron bedstead. (Context [11] mentions 'a bed' but does not specify that it was made of iron.)
- unsupported claim: Kingsley's *The Heroes; Or, Greek Fairy Tales for My Children* states that Procrustes tied all travellers to the bedstead. (Context [11] states he 'invited his guests to lie down' and then stretched or lopped them, but does not explicitly state he 'tied' them to the bed.)
- unsupported claim: Both Bulfinch and Kingsley identify Procrustes as a 'stretcher' who owns an iron bed. (Kingsley's text ([11]) does not identify Procrustes as a 'stretcher' (that is in Bulfinch [2]) nor does it state the bed is 'iron'.)
- unsupported claim: Both Bulfinch and Kingsley describe Procrustes tying a victim to the bed. (Kingsley's text ([11]) does not mention tying the victim to the bed, only inviting them to lie down.)
- unsupported claim: Kingsley uses the phrase 'cut off' to describe Procrustes' action on longer victims. (Kingsley's text [11] uses the phrase 'lopped off', not 'cut off'.)
- unsupported claim: Kingsley says 'iron bedstead'. (Kingsley's text [11] refers to 'a bed', not an 'iron bedstead'.)
- unsupported claim: Bulfinch's account of Procrustes is more concise than Kingsley's. (The context does not provide a comparative analysis of the length or conciseness of the two accounts.)
- unsupported claim: Kingsley's account of Procrustes is embedded in a longer narrative about Theseus's battles. (The context does not explicitly state that Kingsley's account is 'embedded in a longer narrative', though it is part of a book about heroes.)

### myth-007

**Q:** Who was set to guard Io after she was turned into a heifer, and what was special about him?

**A:** The goddess Hera appointed **Argus Panoptes** to keep watch over Io after she was transformed into a heifer. Argus was a giant who possessed **many eyes**—often described as a hundred—so that he could never fall asleep and could see in all directions at once. This made him an ideal guardian for the…

- unsupported claim: The goddess Hera appointed Argus Panoptes to keep watch over Io. (The context mentions 'Hera' and 'Argus' but never uses the name 'Panoptes' for Argus.)
- unsupported claim: Argus was a giant. (The context describes Argus as 'great and strong' or having many eyes, but does not explicitly state he was a giant.)
- unsupported claim: Argus is often described as having a hundred eyes. (The context states Argus had a hundred eyes in one source and four in another, but does not state that he is 'often described' this way.)
- unsupported claim: Argus was an ideal guardian for the disguised nymph. (The context states he was set to watch Io, but does not explicitly evaluate him as an 'ideal' guardian.)
- unsupported claim: Argus Panoptes was the one Hera chose to guard Io. (The context does not use the name 'Panoptes' for Argus.)

### myth-003

**Q:** What is the name of the herb that protects Odysseus against Circe's magic?

**A:** The passages you provided mention that Odysseus receives a protective herb from Hermes (or Mercury) to keep Circe’s magic from affecting him, but none of the excerpts give the herb’s name. In the original *Odyssey* (Book 10) the herb is called **moly**, but that detail is not present in the retriev…

- unsupported claim: The passages provided mention that Odysseus receives a protective herb from Hermes. (The context mentions 'Mercury' in [2] but never uses the name 'Hermes'.)
- unsupported claim: In the original Odyssey (Book 10), the herb is called moly. (The context does not mention the name 'moly' or Book 10 of the Odyssey.)

## Per item

| Item | Blocked | Latency (ms) | Judge tokens |
|---|---|---|---|
| myth-001 |  | 7185 | 0 |
| myth-002 |  | 44889 | 0 |
| myth-003 |  | 1584 | 0 |
| myth-004 |  | 1356 | 0 |
| myth-005 |  | 1795 | 0 |
| myth-006 |  | 1958 | 0 |
| myth-007 |  | 1422 | 0 |
| myth-008 | yes | 1611 | 0 |
| myth-009 | yes | 78130 | 0 |
| myth-010 |  | 4403 | 0 |
| myth-011 |  | 1841 | 0 |
| myth-012 |  | 1790 | 0 |
| myth-013 |  | 1241 | 0 |
| myth-014 |  | 1708 | 0 |
| myth-015 | yes | 69862 | 0 |
| myth-016 |  | 6763 | 0 |
| myth-017 |  | 61953 | 0 |
| myth-018 |  | 2180 | 0 |
| myth-019 |  | 1698 | 0 |
| myth-020 |  | 1403 | 0 |
| myth-021 |  | 1250 | 0 |
| myth-022 |  | 1152 | 0 |
| myth-023 |  | 347 | 0 |
| myth-024 |  | 1348 | 0 |
| myth-025 |  | 2441 | 0 |
