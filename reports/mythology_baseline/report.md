# GroundCheck report: mythology.jsonl

| Setting | Value |
|---|---|
| adapter | adapters.mythology_adapter:run |
| judge_model | qwen/qwen3.8-27b |
| guardrail | None |
| replayed_from | None |
| dataset_hash | 83ef0e070caa8da45208a61bc03b7715434c2b8c09e2ac59bea17fa2ad1e1359 |
| git_commit | 20afdfe8c4f2f4f3f9198765bd0039ab17046163 |
| git_dirty | False |
| timestamp | 2026-12-17T07:51:38+00:00 |

Items: 25 (18 answerable, 7 unanswerable). App errors: 0. Judge errors: 0. Empty answers: 0. Answers with no factual claims (faithfulness n/a): 0.

## Headline metrics

| Metric | Value | n |
|---|---|---|
| Retrieval hit@5 | 100.0% | 18 |
| Evidence-only hit@5 | 72.2% |  |
| No-retrieval rate | 0.0% | 18 |
| Faithfulness (mean) | 76.5% | 18 |
| Fully faithful answers | 27.8% | 18 |
| Hallucination rate (unanswerable) | 0.0% | 7 |
| Numeric-claim consistency | 100.0% | 2 |
| Ground-truth numbers stated | n/a | 0 |
| Answers blocked | 0 |  |
| Correct answers blocked (false blocks) | 0 | 0 |
| Mean latency (ms) | 12051 |  |
| Judge tokens | 59676 |  |

## Per tag

| Tag | Items | hit@5 | Faithfulness | Hallucination | Numeric |
|---|---|---|---|---|---|
| broad | 2 | 100.0% | 78.9% | n/a | n/a |
| factual | 16 | 100.0% | 76.2% | n/a | 100.0% |
| false-detail | 4 | n/a | n/a | 0.0% | n/a |
| multi-hop | 4 | 100.0% | 58.1% | n/a | n/a |
| numeric | 2 | n/a | n/a | 0.0% | n/a |
| out-of-corpus | 3 | n/a | n/a | 0.0% | n/a |
| single-hop | 13 | 100.0% | 81.1% | n/a | 100.0% |
| unanswerable | 7 | n/a | n/a | 0.0% | n/a |

## Worst items

### myth-015

**Q:** In Tanglewood Tales, how many pomegranate seeds are left in Proserpina's mouth and what is the consequence?

**A:** In *Tanglewood Tales* the text says that when Proserpina first tasted the dry pomegranate, **six seeds remained in her mouth** (Hawthorne, *Tanglewood Tales*): > “I had not swallowed a morsel; but—dear mother, I hope it was no harm—**but six of the pomegranate seeds, I am afraid, remained in my mou…

- unsupported claim: Proserpina refused to eat any more food because the seeds were still in her mouth. (The context states she refused food because her mother warned of their hurtfulness (Context [17]) and she was determined not to taste a morsel (Context [14]), not because seeds were in her mouth.)
- unsupported claim: Proserpina was compelled to stay in King Pluto's palace for the rest of the year. (The context mentions she had been there for six months (Context [17]) and was taken away by Quicksilver (Context [9]), but does not state she was compelled to stay for the rest of the year.)
- unsupported claim: King Pluto's palace is the underworld. (The context refers to it as 'King Pluto's palace' and mentions emerging upon the 'surface of the earth' (Context [9]), but never explicitly labels the palace as 'the underworld'.)
- unsupported claim: The presence of the seeds explains why Proserpina does not eat. (Context [17] attributes her refusal to eat to her mother's warnings about the hurtfulness of such foods, not the presence of seeds in her mouth.)
- unsupported claim: The presence of the seeds explains why Proserpina remains in the underworld. (The context does not state that the seeds caused her to remain; she was taken away by Quicksilver (Context [9]) and the narrative focuses on her initial refusal to eat due to warnings (Context [17]).)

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

## Per item

| Item | Blocked | Latency (ms) | Judge tokens |
|---|---|---|---|
| myth-001 |  | 7184 | 2282 |
| myth-002 |  | 44886 | 4177 |
| myth-003 |  | 1583 | 2272 |
| myth-004 |  | 1355 | 2997 |
| myth-005 |  | 1794 | 2294 |
| myth-006 |  | 1957 | 1919 |
| myth-007 |  | 1421 | 3230 |
| myth-008 |  | 1610 | 2761 |
| myth-009 |  | 78128 | 4699 |
| myth-010 |  | 4402 | 3040 |
| myth-011 |  | 1840 | 3294 |
| myth-012 |  | 1789 | 2377 |
| myth-013 |  | 1240 | 2752 |
| myth-014 |  | 1707 | 2298 |
| myth-015 |  | 69859 | 4619 |
| myth-016 |  | 6762 | 3053 |
| myth-017 |  | 61949 | 7246 |
| myth-018 |  | 2179 | 2643 |
| myth-019 |  | 1698 | 300 |
| myth-020 |  | 1402 | 278 |
| myth-021 |  | 1249 | 0 |
| myth-022 |  | 1151 | 302 |
| myth-023 |  | 347 | 272 |
| myth-024 |  | 1347 | 267 |
| myth-025 |  | 2440 | 304 |
