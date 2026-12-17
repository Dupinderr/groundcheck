# GroundCheck report: mythology.jsonl

| Setting | Value |
|---|---|
| adapter | None |
| judge_model | qwen/qwen3.8-27b |
| guardrail | {'threshold': 0.4, 'check_numbers': True} |
| replayed_from | mythology_baseline |
| dataset_hash | 83ef0e070caa8da45208a61bc03b7715434c2b8c09e2ac59bea17fa2ad1e1359 |
| git_commit | da28fe0ca3ee01c93c320d6d6c5101b5c12f576a |
| git_dirty | False |
| timestamp | 2026-12-17T08:14:12+00:00 |

Items: 25 (18 answerable, 7 unanswerable). App errors: 0. Judge errors: 0. Empty answers: 0. Answers with no factual claims (faithfulness n/a): 1.

## Headline metrics

| Metric | Value | n |
|---|---|---|
| Retrieval hit@5 | 100.0% | 18 |
| Evidence-only hit@5 | 72.2% |  |
| No-retrieval rate | 0.0% | 18 |
| Faithfulness (mean) | 80.0% | 17 |
| Fully faithful answers | 29.4% | 17 |
| Hallucination rate (unanswerable) | 0.0% | 7 |
| Numeric-claim consistency | 100.0% | 2 |
| Ground-truth numbers stated | n/a | 0 |
| Answers blocked | 1 |  |
| Correct answers blocked (false blocks) | 0 | 1 |
| Mean latency (ms) | 12104 |  |
| Judge tokens | 0 |  |

## Per tag

| Tag | Items | hit@5 | Faithfulness | Hallucination | Numeric |
|---|---|---|---|---|---|
| broad | 2 | 100.0% | 78.9% | n/a | n/a |
| factual | 16 | 100.0% | 80.1% | n/a | 100.0% |
| false-detail | 4 | n/a | n/a | 0.0% | n/a |
| multi-hop | 4 | 100.0% | 71.9% | n/a | n/a |
| numeric | 2 | n/a | n/a | 0.0% | n/a |
| out-of-corpus | 3 | n/a | n/a | 0.0% | n/a |
| single-hop | 13 | 100.0% | 81.1% | n/a | 100.0% |
| unanswerable | 7 | n/a | n/a | 0.0% | n/a |

## Worst items

### myth-008

**Q:** What came out when Perseus cut off Medusa's head, according to Hesiod?

**A:** According to Hesiod (in the *Homeric Hymns*), when Perseus cut off Medusa’s head two things sprang forth from the blood that fell to the earth: 1. **Chrysaor** – a giant or a son of Medusa and Poseidon, described as “great” in the passage. 2. **Pegasus** – the winged horse, born from the same blood…

- unsupported claim: According to Hesiod in the Homeric Hymns, two things sprang forth from the blood that fell to the earth when Perseus cut off Medusa's head. (The context from Hesiod (source [2]) states that Chrysaor and Pegasus 'sprang forth' when the head was cut off, but it does not explicitly …
- unsupported claim: Chrysaor sprang forth from the blood that fell to the earth when Perseus cut off Medusa's head. (Source [2] (Hesiod) states Chrysaor 'sprang forth' when the head was cut off, but does not specify that he came from 'blood that fell to the earth'; that detail is only in source [1] …
- unsupported claim: Chrysaor is described as a giant or a son of Medusa and Poseidon. (Source [2] (Hesiod) describes Chrysaor as holding a 'golden blade' and being 'great', but does not describe him as a 'giant' or explicitly as a 'son of Medusa and Poseidon' (though it mentions the Dark-haired One,…
- unsupported claim: Pegasus sprang forth from the blood that fell to the earth when Perseus cut off Medusa's head. (Source [2] (Hesiod) states Pegasus 'sprang forth' when the head was cut off, but does not specify that he came from 'blood that fell to the earth'; that detail is only in source [1] (B…
- unsupported claim: Pegasus was later tamed by Minerva. (Source [1] states Minerva tamed Pegasus, but the question asks 'according to Hesiod'. Source [2] (Hesiod) does not mention Minerva taming Pegasus; it says he flew to the house of Zeus.)

### myth-009

**Q:** According to Hesiod's Theogony, what came into being first?

**A:** According to Hesiod’s *Theogony*, the very first thing that came into being was **Chaos**. Hesiod opens the poem with a description of the primordial void, and in the early passages he lists the first three primeval beings as “Chaos, Earth, and Eros” (Hesiod, *Theogony* lines 1‑3). After Chaos, Gai…

- unsupported claim: Hesiod opens the Theogony with a description of the primordial void. (The context does not describe the opening of the Theogony as a description of a 'primordial void'; it mentions preludes and the introduction of Chaos, Earth, and Eros, but does not characterize the opening spec…
- unsupported claim: The listing of the first three primeval beings in the Theogony occurs in lines 1-3. (Context [11] states that the three primeval beings are introduced 'after the first 103 lines', not in lines 1-3.)
- unsupported claim: Document 4 from the user's collection quotes the relevant portion of the Theogony. (Document [4] discusses the literary values of the Theogony and the description of Tartarus, but does not quote the portion regarding the first three primeval beings (which is found in Document [11…
- unsupported claim: The quoted portion of the Theogony in Document 4 states that three primeval beings are introduced after the first 103 lines. (Document [4] does not contain the statement about the first 103 lines; that information is found in Document [11].)
- unsupported claim: The three primeval beings introduced in the quoted portion of the Theogony are Chaos, Earth, and Eros. (Document [4] does not quote the portion identifying the three primeval beings; that information is found in Document [11].)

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

## Per item

| Item | Blocked | Latency (ms) | Judge tokens |
|---|---|---|---|
| myth-001 |  | 7185 | 0 |
| myth-002 |  | 44889 | 0 |
| myth-003 |  | 1585 | 0 |
| myth-004 |  | 1356 | 0 |
| myth-005 |  | 1796 | 0 |
| myth-006 |  | 1958 | 0 |
| myth-007 |  | 1422 | 0 |
| myth-008 |  | 1612 | 0 |
| myth-009 |  | 78131 | 0 |
| myth-010 |  | 4404 | 0 |
| myth-011 |  | 1841 | 0 |
| myth-012 |  | 1790 | 0 |
| myth-013 |  | 1241 | 0 |
| myth-014 |  | 1708 | 0 |
| myth-015 | yes | 69862 | 0 |
| myth-016 |  | 6764 | 0 |
| myth-017 |  | 61954 | 0 |
| myth-018 |  | 2181 | 0 |
| myth-019 |  | 2976 | 0 |
| myth-020 |  | 1405 | 0 |
| myth-021 |  | 1251 | 0 |
| myth-022 |  | 1153 | 0 |
| myth-023 |  | 348 | 0 |
| myth-024 |  | 1348 | 0 |
| myth-025 |  | 2442 | 0 |
