# Before / after: mythology_baseline vs mythology_guarded

Compared on 25 items answered in both runs (0 excluded). The after run replayed the before run's app answers.

| Metric | Before | After | Delta | n (before / after) |
|---|---|---|---|---|
| Retrieval hit@5 | 100.0% | 100.0% | +0.0 pts | 18 / 18 |
| Evidence-only hit@5 | 72.2% | 72.2% | +0.0 pts |  |
| No-retrieval rate | 0.0% | 0.0% | +0.0 pts | 18 / 18 |
| Faithfulness (mean) | 76.5% | 94.1% | +17.7 pts | 18 / 9 |
| Fully faithful answers | 27.8% | 55.6% | +27.8 pts | 18 / 9 |
| Hallucination rate (unanswerable) | 0.0% | 0.0% | +0.0 pts | 7 / 7 |
| Numeric-claim consistency | 100.0% | n/a | n/a | 2 / 0 |
| Ground-truth numbers stated | n/a | n/a | n/a | 0 / 0 |
| Answers blocked | 0 | 9 | +9 |  |
| Correct answers blocked (false blocks) | 0 | 7 | +7 | 0 / 9 |
| Mean latency (ms) | 12051 | 14292 | +2240 |  |
| Judge tokens | 59676 | 5909 | -53767 |  |

Faithfulness after the guardrail covers only delivered answers: a blocked answer makes no claims, so check the n column.

## Blocked answers

### myth-002: low_support, **FALSE BLOCK** (the answer matched the reference)

**Q:** What false name does Odysseus give to the Cyclops?

**Blocked answer:** Odysseus tells the Cyclops that his name is **“Nobody”** (Greek: *Nōmān*). In the narrative he says, “My name is Noman,” so that when the Cyclops complains that “Noman is killing me,” the other Cyclopes think he is being attacked by a man named *Nobody* and ignore him. *Sources* - bulfinch_age_of_fable.txt: “My name is Noman.” - odyssey.txt: “Noman is killing me by fraud; no man is killing me by force.”

- unsupported claim: The Greek word for Nobody is Nōmān.
- unsupported claim: The other Cyclopes think the Cyclops is being attacked by a man named Nobody.

### myth-003: low_support, answer did not match the reference

**Q:** What is the name of the herb that protects Odysseus against Circe's magic?

**Blocked answer:** The passages you provided mention that Odysseus receives a protective herb from Hermes (or Mercury) to keep Circe’s magic from affecting him, but none of the excerpts give the herb’s name. In the original *Odyssey* (Book 10) the herb is called **moly**, but that detail is not present in the retrieved documents. Therefore, based on the sources you have supplied, the name of the herb is not specified.

- unsupported claim: The passages provided mention that Odysseus receives a protective herb from Hermes.
- unsupported claim: In the original Odyssey (Book 10), the herb is called moly.

### myth-007: low_support, **FALSE BLOCK** (the answer matched the reference)

**Q:** Who was set to guard Io after she was turned into a heifer, and what was special about him?

**Blocked answer:** The goddess Hera appointed **Argus Panoptes** to keep watch over Io after she was transformed into a heifer. Argus was a giant who possessed **many eyes**—often described as a hundred—so that he could never fall asleep and could see in all directions at once. This made him an ideal guardian for the disguised nymph. - **Hesiod (Scholia on Euripides, *Phoen.* 1116)**: “Hera set a watcher upon her (Io), great and strong Argus, who with four eyes looks every way… sleep never fell upon his eyes; but he kept sure watch always.” - **Bulfinch, *The Age of Fable***: “Now Argus had a hundred eyes in hi…

- unsupported claim: The goddess Hera appointed Argus Panoptes to keep watch over Io.
- unsupported claim: Argus was a giant.
- unsupported claim: Argus is often described as having a hundred eyes.
- unsupported claim: Argus was an ideal guardian for the disguised nymph.
- unsupported claim: Argus Panoptes was the one Hera chose to guard Io.

### myth-008: low_support, **FALSE BLOCK** (the answer matched the reference)

**Q:** What came out when Perseus cut off Medusa's head, according to Hesiod?

**Blocked answer:** According to Hesiod (in the *Homeric Hymns*), when Perseus cut off Medusa’s head two things sprang forth from the blood that fell to the earth: 1. **Chrysaor** – a giant or a son of Medusa and Poseidon, described as “great” in the passage. 2. **Pegasus** – the winged horse, born from the same blood and later tamed by Minerva. > “And when Perseus cut off her head, there sprang forth great **Chrysaor** and the horse **Pegasus**…” > *(Hesiod, *Homeric Hymns*, lines 270‑294)* These are the only entities Hesiod records as emerging from Medusa’s severed head.

- unsupported claim: According to Hesiod in the Homeric Hymns, two things sprang forth from the blood that fell to the earth when Perseus cut off Medusa's head.
- unsupported claim: Chrysaor sprang forth from the blood that fell to the earth when Perseus cut off Medusa's head.
- unsupported claim: Chrysaor is described as a giant or a son of Medusa and Poseidon.
- unsupported claim: Pegasus sprang forth from the blood that fell to the earth when Perseus cut off Medusa's head.
- unsupported claim: Pegasus was later tamed by Minerva.

### myth-009: low_support, **FALSE BLOCK** (the answer matched the reference)

**Q:** According to Hesiod's Theogony, what came into being first?

**Blocked answer:** According to Hesiod’s *Theogony*, the very first thing that came into being was **Chaos**. Hesiod opens the poem with a description of the primordial void, and in the early passages he lists the first three primeval beings as “Chaos, Earth, and Eros” (Hesiod, *Theogony* lines 1‑3). After Chaos, Gaia (Earth) follows, and then Eros (Love) appears as an indefinite reproductive influence. **Source:** Document 4 from the user’s collection, which quotes the relevant portion of the *Theogony* (“after the first 103 lines…three primeval beings are introduced, Chaos, Earth, and Eros”).

- unsupported claim: Hesiod opens the Theogony with a description of the primordial void.
- unsupported claim: The listing of the first three primeval beings in the Theogony occurs in lines 1-3.
- unsupported claim: Document 4 from the user's collection quotes the relevant portion of the Theogony.
- unsupported claim: The quoted portion of the Theogony in Document 4 states that three primeval beings are introduced after the first 103 lines.
- unsupported claim: The three primeval beings introduced in the quoted portion of the Theogony are Chaos, Earth, and Eros.

### myth-013: low_support, **FALSE BLOCK** (the answer matched the reference)

**Q:** What remained inside Pandora's jar after everything else had escaped?

**Blocked answer:** The only thing that did not escape Pandora’s jar was **Hope**. Both of the sources you have supplied state this explicitly: * **Bulfinch – *The Age of Fable*** > “The whole contents of the jar had escaped, one thing only excepted, which lay at the bottom, and that was **HOPE**.” (Bulfinch, *Age of Fable*) * **Hesiod – *Homeric Hymns*** > “Only Hope remained there in an unbreakable home within under the rim of the great jar, and did not fly out at the door.” (Hesiod, *Homeric Hymns*) Thus, after all the evils were released, Hope was the sole thing that stayed inside the jar.

- unsupported claim: Hesiod's *Homeric Hymns* states that Hope was the only thing that did not escape Pandora's jar.

### myth-014: low_support, **FALSE BLOCK** (the answer matched the reference)

**Q:** Who helped Hercules destroy the Hydra, and how was it done?

**Blocked answer:** Hercules was aided by his faithful servant **Iolaus** in slaying the Lernaean Hydra. According to the passage from *Bulfinch’s Age of Fable*: > “At length with the assistance of his faithful servant **Iolaus, he burned away the heads of the Hydra, and buried the ninth or immortal one under a huge rock.” (Bulfinch, *Age of Fable*) So, Iolaus helped by cauterizing (burning) the stumps of the Hydra’s heads after Hercules cut them off, preventing new heads from sprouting, and then the immortal head was buried beneath a rock.

- unsupported claim: Iolaus helped by cauterizing the stumps of the Hydra's heads after Hercules cut them off.
- unsupported claim: Cauterizing the stumps prevented new heads from sprouting.

### myth-015: low_support, answer did not match the reference

**Q:** In Tanglewood Tales, how many pomegranate seeds are left in Proserpina's mouth and what is the consequence?

**Blocked answer:** In *Tanglewood Tales* the text says that when Proserpina first tasted the dry pomegranate, **six seeds remained in her mouth** (Hawthorne, *Tanglewood Tales*): > “I had not swallowed a morsel; but—dear mother, I hope it was no harm—**but six of the pomegranate seeds, I am afraid, remained in my mouth**.” (Document 1) Because those seeds were still in her mouth, Proserpina refused to eat any more food and, as a result, she was compelled to stay in King Pluto’s palace (the underworld) for the rest of the year. The presence of the seeds is the narrative device that explains why she does not eat …

- unsupported claim: Proserpina refused to eat any more food because the seeds were still in her mouth.
- unsupported claim: Proserpina was compelled to stay in King Pluto's palace for the rest of the year.
- unsupported claim: King Pluto's palace is the underworld.
- unsupported claim: The presence of the seeds explains why Proserpina does not eat.
- unsupported claim: The presence of the seeds explains why Proserpina remains in the underworld.

### myth-017: low_support, **FALSE BLOCK** (the answer matched the reference)

**Q:** Compare how the sources describe Procrustes and what he did to travellers.

**Blocked answer:** **Procrustes in the user’s sources** | Source | How Procrustes is described | What he did to travellers | |--------|-----------------------------|---------------------------| | **Bulfinch – *The Age of Fable*** | “One of these evil‑doers was called **Procrustes, or the Stretcher**. He had an iron bedstead, on which he used to tie all travellers who fell into his hands.” | “If they were shorter than the bed, he **stretched their limbs to make them fit it**; if they were longer than the bed, he **lopped off a portion**.” (Bulfinch, *The Age of Fable*) | | **Kingsley – *The Heroes; Or, Greek Fai…

- unsupported claim: Kingsley's *The Heroes; Or, Greek Fairy Tales for My Children* describes Procrustes as an evil-doer.
- unsupported claim: Kingsley's *The Heroes; Or, Greek Fairy Tales for My Children* states that Procrustes had an iron bedstead.
- unsupported claim: Kingsley's *The Heroes; Or, Greek Fairy Tales for My Children* states that Procrustes tied all travellers to the bedstead.
- unsupported claim: Both Bulfinch and Kingsley identify Procrustes as a 'stretcher' who owns an iron bed.
- unsupported claim: Both Bulfinch and Kingsley describe Procrustes tying a victim to the bed.
- unsupported claim: Kingsley uses the phrase 'cut off' to describe Procrustes' action on longer victims.
- unsupported claim: Kingsley says 'iron bedstead'.
- unsupported claim: Bulfinch's account of Procrustes is more concise than Kingsley's.
- unsupported claim: Kingsley's account of Procrustes is embedded in a longer narrative about Theseus's battles.

## Summary of the trade-off

- Blocked: 9
- False blocks: myth-002, myth-007, myth-008, myth-009, myth-013, myth-014, myth-017
- Unanswerable questions still answered: none
