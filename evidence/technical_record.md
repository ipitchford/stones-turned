# Technical record

This is the working record of how the report was checked. It is generated from the project's own files and uses the short
names used there: a *claim* is a sentence of the report, *G1* to *G6* are the six checks, *M1* to *M13* are the analyses, and
*S0001* and so on are the sources, listed in `evidence/sources.json`. Annex B of the report describes the same checks in
plain words.

Some of the files that it mentions are not in this package. The full texts of the sources, the labels given to each
sentence in them, the packets that the readers were given and the notes on open questions stay with the project, because
they contain text that belongs to others or record work in progress. That covers everything under `claims/`, `corpus/`,
`labels/`, `replay/` and `calibration/`, and the analysis called M6, which is not used in the report. The sentences, the
passages they rest on and the readers' verdicts are in `evidence/statements.jsonl`.

Commit numbers refer to the project's own repository, which is not public. They cannot be checked from here.

## What every sentence in the report has passed

Each factual sentence in the Summary, the chapters and Annex A is a row in a claim register (`claims/*.jsonl`). The sentence enters the report only if the citation gate (`tools/gate.py`) passes it on six checks:

- **G1, verbatim anchor.** Each sentence cites one or more anchors: exact sentences in a source, or a named value in a model's results file. The quoted words must occur in the anchored sentence, compared after ignoring case and normalising whitespace, hyphens, apostrophes and non-breaking spaces; a model value, rounded as shown, must equal the value in the file.
- **G2, ledger and label coverage.** Every source cited has a sentence ledger (`corpus/sentences/`) built from its full extracted text, and G2 checks that every unit in the ledger carries a label. For a model, G2 checks only that a card, a review file and a re-implementation folder exist; what the reviews and re-implementations found is reported in Annex C.
- **G3, numbers.** Every number in the sentence must appear in its anchors, be the source's publication year, or be listed in the claim's `derived` field, which states the calculation in words. G3 accepts a listed number without recomputing it; the readers in G6 judge whether the calculation holds.
- **G4, qualifiers.** A fixed list of qualifier words is checked, grouped into classes of near-equivalents: approximators ("about", "nearly", "some"), bounds ("up to", "at least"), limiters ("most", "only", "often"), modals ("may", "could", "would"), conditions ("if", "unless", "subject to") and time limiters ("not yet", "so far"): if a word from the list appears in an anchor's labelled qualifier, the sentence must keep it or another word of the same class. Labelled limits of date, place or scope that use no listed word are not checked by G4; they are left to the readers in G6.
- **G5, modality.** Each sentence carries a status (observed, estimated, planned, allocated, paid, reported, asserted, recommended or conditional). It passes if its status matches the status labelled on any of its anchors, or is softer than all of them: a plan is not written as a delivery, an allocation not as a payment, an assertion not as a finding. Model values count as estimates. Where anchors differ in status, G5 does not check which part of the sentence rests on which anchor; that too is left to G6.
- **G6, two readers.** Claude and a second reader (Sol; Fable in rounds 116 to 133, when Sol could not be used; Astra from round 134) each read the sentence beside its anchors, with up to three sentences before each anchor and two after, in a shuffled packet that also contains seeded faulty sentences, and must each find it fully supported. Neither reader knows which sentences are seeded or sees the other's verdicts. A verdict is bound to the exact wording and evidence; any later edit makes it stale.

G1 to G5 are mechanical checks run by `tools/gate.py`; G6 is the judgement of two readers. Analysis sentences (the report's own inferences and recommendations) carry no anchors of their own. They rest on named factual sentences, inherit their anchors, and must not go beyond them. Sentences restated from an earlier chapter are separate rows that point to their original and are checked again in their new wording.

## Sources and reading

The report cites 160 sources. Their sentence ledgers hold 176,945 units (sentences, headings, table cells and figure labels), and every unit carries a label: relevance, type, status as written, and any qualifier copied verbatim (guide: `corpus/LABELS.md`).

- **Three-labeller pipeline (8 sources).** The first sources read were labelled independently by Claude, Sol and Astra and resolved field by field by majority. Units with no majority on status went to Sol and Astra, who saw the three labels anonymised and decided independently; where they differed, a Claude adjudicator chose between their anonymised decisions. Anonymity does not stop a model recognising its own work: in an earlier design Astra, adjudicating, sided with its own labels far more often than chance. Against a 300-unit gold sample this pipeline scored 254/300 on relevance, 235/245 on status and 66/66 on required qualifiers (`calibration/ACCURACY.md`). Of the relevance errors, one discarded a relevant unit and 45 gave a unit higher priority than the gold. The gold sample was labelled by a single Claude-family labeller and had already been used to diagnose the pipeline's failures, so these scores are a diagnostic measure, not a held-out test.
- **Single labeller with audit (110 sources).** These were labelled by Claude. Sol audited a seeded sample from each batch with Claude's labels visible, giving its own label and a verdict on each (agree, minor or major disagreement). Every major disagreement was merged conservatively: the union of the two qualifiers and the softer of the two statuses.
- **Single labeller, no audit (41 sources).** The sources added last were labelled by one model and not audited: 34 by Fable and 7 by Astra. What was taken from them was still read by both readers in G6.
- **Development source (1).** S0006 was used to develop the labelling guide and carries adjudicated labels from the pilot.

| Audit batch | Units sampled | Agree | Minor | Major | Sources |
|---|---|---|---|---|---|
| b10 | 240 | 192 | 20 | 28 | S0082–S0097 |
| b11 | 191 | 146 | 14 | 31 | S0098–S0108 |
| b12 | 76 | 49 | 5 | 22 | S0109–S0112 |
| b13 | 95 | 31 | 4 | 60 | S0113–S0117 |
| b14 | 90 | 34 | 4 | 52 | S0118–S0119 |
| b15 | 43 | 10 | 0 | 33 | S0121 |
| b16 | 160 | 61 | 7 | 92 | S0122–S0124 |
| b17 | 98 | 33 | 10 | 55 | S0125–S0126 |
| b2 | 239 | 155 | 44 | 40 | S0014–S0025 |
| b3 | 160 | 105 | 4 | 51 | S0026–S0033 |
| b4 | 55 | 36 | 7 | 12 | S0011 |
| b5 | 150 | 70 | 9 | 71 | S0034–S0042 |
| b6 | 155 | 70 | 8 | 77 | S0043–S0052 |
| b7 | 214 | 94 | 8 | 112 | S0001, S0053–S0059 |
| b8 | 152 | 33 | 2 | 117 | S0060–S0068 |
| b9 | 180 | 123 | 6 | 51 | S0071–S0081 |

Most major disagreements were qualifiers of date, place or scope that Sol recorded and Claude had not. Merging them can only add qualifiers and soften statuses, so the audit makes the gate stricter, not looser; but as noted under G4, a merged limit of date, place or scope is enforced by the readers rather than mechanically.

**Correction recorded.** For batch b8, the merge first used an interim version of Sol's audit file while Sol was still revising it; 65 of the finished file's qualifiers were missing from the final labels. They were merged when the discrepancy was found. The gate then failed three Chapter 7 sentences: two qualifier false positives were waived, and one sentence was re-attributed. One analysis sentence resting on them was also revised and read again. Every other batch was checked and found complete (`claims/OWNER_REVIEW.md`).

## Claims in the report

| Part | Sentences | From sources | From models | Analysis | Restated | Withdrawn | Passed by both readers |
|---|---|---|---|---|---|---|---|
| Summary | 46 | 0 | 0 | 46 | 0 | 18 | 46 |
| Chapter 1 | 19 | 18 | 0 | 1 | 0 | 4 | 19 |
| Chapter 2 | 58 | 53 | 0 | 5 | 0 | 37 | 58 |
| Chapter 3 | 49 | 37 | 6 | 6 | 0 | 39 | 49 |
| Chapter 4 | 32 | 27 | 0 | 4 | 1 | 28 | 32 |
| Chapter 5 | 33 | 24 | 3 | 5 | 1 | 28 | 33 |
| Chapter 6 | 30 | 23 | 3 | 3 | 1 | 38 | 30 |
| Chapter 7 | 28 | 22 | 3 | 2 | 1 | 36 | 28 |
| Part I summary | 13 | 0 | 0 | 13 | 0 | 8 | 13 |
| Chapter 8 | 22 | 3 | 9 | 8 | 2 | 58 | 22 |
| Chapter 9 | 58 | 36 | 9 | 13 | 0 | 47 | 58 |
| Chapter 10 | 51 | 34 | 5 | 12 | 0 | 30 | 51 |
| Chapter 11 | 61 | 39 | 7 | 15 | 0 | 50 | 61 |
| Chapter 12 | 49 | 37 | 0 | 12 | 0 | 45 | 49 |
| Chapter 13 | 30 | 23 | 0 | 7 | 0 | 45 | 30 |
| Chapter 14 | 23 | 15 | 0 | 8 | 0 | 48 | 23 |
| Annex A | 178 | 172 | 0 | 0 | 6 | 0 | 178 |
| **Total** | 780 | 563 | 45 | 160 | 12 | 559 | 780 |

Withdrawn rows stay in the register for the record but are not in the report: 547 of the 559 had passed and were dropped as repetitive or superseded, and 12 were dropped after failing.

## The blind reading (G6)

The G6 reading ran in 277 rounds. The readers returned 4,184 verdicts from Claude, 2,755 from Sol, 355 from Fable and 1,859 from Astra. Rounds 108, 109, 110, 111, 112, 113, 114, 115, 245, 246, 247, 248, 253, 254, 255, 256, 257, 258, 263 and 264 have verdicts from Claude only. Rounds 116, 117, 118 and 119 have verdicts from Fable only. Rounds 135, 136, 137, 138, 139, 142, 143, 144, 207, 208, 209, 210, 211, 212, 213, 214, 215, 216, 217, 218, 219, 220, 221, 222, 223, 224, 225, 226, 227, 228, 229, 230, 231, 232, 233, 234, 235, 236, 237, 238, 239, 240, 241, 242, 243, 244, 249, 250, 251, 252, 259, 265 and 266 have verdicts from Astra only. Every sentence in the report carries passing verdicts from both readers on its current wording and evidence (780 of 780).

For the 208 rounds whose packet keys survive (all except 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69), the key separates real sentences from seeded faulty ones:

| Reader | Real sentences judged | Failed | Seeded faults | Caught |
|---|---|---|---|---|
| Claude | 2395 | 174 | 241 | 240 |
| Sol | 1164 | 132 | 75 | 75 |
| Fable | 318 | 6 | 37 | 36 |
| Astra | 1664 | 579 | 195 | 195 |

A real sentence that failed was either revised and read again by both readers in a later round, or withdrawn. Each seeded fault is a real sentence with one change: an altered number, a dropped qualifier, a hardened status, a wrong attribution or an unsupported addition.

Seeded faults that a reader passed:

- **Z-182, round 78, Claude.** The fault turned a fall, "down from 15%", into a rise, "up from 15%"; Sol caught it. None of the Claude reader's verdicts from the round were recorded, and all the sentences in it were read again by both readers, with new seeded faults, in rounds 80 and 81.
- **Z-266, round 119, Fable.** The fault dropped the words "that they consider appropriate" from a duty placed on strategic authorities. None of the Fable reader's verdicts from the round were recorded, and all the sentences in it were read again in later rounds.
- **Z-16** is excluded from all the counts above, as neither a seeded fault nor a real sentence: it was found on review to match what the source says in its own voice, so not a fault.

The gate has its own standing set of seeded faults (`tests/gate_controls.jsonl`): 10 that the mechanical checks G1 to G5 must catch and 5 that only the readers in G6 can catch. It is run whenever the gate changes; at this build all 15 are caught.

## Waivers

A check may be waived for one sentence, with the reason recorded in the register: usually for one named token, and in one case for the whole status check. There are 139 waivers:

| Sentence | Check | Token | Reason |
|---|---|---|---|
| C1-001 | G4 | some | the unit is used only for who was Prime Minister; the qualifier concerns another statement in it |
| C1-014 | G4 | conditional | stated as 'only if its result allowed' |
| C1-017 | G4 | conditional | stated as 'depending on the election result' |
| C1-030 | G4 | often | belongs to a quotation about where decisions are best taken, which is not used |
| C1-030 | G4 | some | belongs to officials' restricted responsibilities, which are not used |
| C1-030 | G4 | may | the month in "May 2010 Coalition Programme" |
| C1-030 | G4 | might | part of the terms of reference, which the sentence does not repeat |
| C2-031 | G4 | most | 'the most recent set of systematic reviews of which we are aware' is about how recent the reviews are, which the text does not claim |
| C2-033 | G4 | not yet | 'not yet' sits inside the source's parenthetical scoping of the approval condition '(where plans are required and/or not yet approved)'; the condition itself is kept. |
| C2-160 | G4 | could | the claim takes only the department's name from this sentence, not the statement the word qualifies |
| C2-160 | G4 | likely | the claim takes only the department's name from this sentence, not the statement the word qualifies |
| C3-116 | G4 | over | 'over functional economic areas' describes an area, not a quantity; the text says across |
| C3-201 | G4 | may | labelled qualifier is the month name in 'in May 2017' from a merged key-facts unit, not a modal; the claim does not use that figure |
| C3-405 | G4 | would | 'would' sits inside the merged hedge clause 'given the limited insights that would be drawn from this methodology'; it is not a modal on the claim, and the claim keeps the clause's substance ('given its limited insights') |
| C3-412 | G4 | approximately | 'approximately' qualifies the 600 accelerated homes, which the claim does not cite; 'up to 285' is kept |
| C3-510 | G4 | often | the source says "often, even in most cases"; the claim keeps the stronger half |
| C3-220 | G4 | may | belongs to single councils whose size or boundaries are a problem, which are not mentioned |
| C3-527 | G4 | over | 'averaged over 2011-2022' is a period, not a bound |
| C5-029 | G4 | approximately | carried by "an estimated" |
| C5-032 | G4 | to date | 'by then' keeps the qualifier in reported speech: up to the date of the evaluation |
| C5-036 | G3 | 2023 | the year appears in the anchor as '2023.2', the year fused with footnote marker 2; the quote contains 'in 2023' |
| C5-040 | G4 | to date | 'by then' keeps the qualifier in reported speech: up to the date of the NAO report |
| C5-043 | G4 | may | the labelled qualifier is the month in 'May 2026' |
| C5-060 | G4 | could | the qualifier belongs to the recommendation, which the facing cell of the same row states in full with it |
| C6-006 | G4 | to date | 'by then' keeps the qualifier in reported speech: up to the date of the action plan |
| C6-006 | G4 | so far | 'by then' keeps the qualifier in reported speech: up to the date of the review |
| C6-006 | G4 | so far | 'by that point in 2024' keeps the qualifier in reported speech |
| C6-007 | G4 | over | belongs to the number of responses, which is not used |
| C6-021 | G4 | may | the labelled qualifier is the month in the dates of May 2019 and does not affect the text |
| C6-023 | G4 | would | 'would' sits in the source's reason clause ('the economic and other strategic benefits it would provide'), which the claim does not state; the claim states only the designation, as a draft proposal |
| C6-033 | G4 | some | 'some of' qualifies the first clause ('Britain has some of the world's greatest clean energy resources'), which the claim does not state; the claim states only the second clause about planning and consenting |
| C6-040 | G4 | over | the source's 'over 100%' appears as 'more than double' |
| C6-040 | G4 | only | 'Phase 1 only' is given as 'the first phase by itself' |
| C6-043 | G4 | may | the labelled qualifier is the month in 'May 2026' |
| C6-047 | G4 | may | the labelled qualifier is the month in 'May 2026' |
| C6-054 | G4 | conditional | the qualifier belongs to the recommendation, which the facing cell of the same row states in full with it |
| C7-001 | G4 | subject to | belongs to two areas that joined in 2021, which are not named |
| C7-005 | G4 | over | 'aged 19 or over' describes learners; the text says adults |
| C7-010 | G4 | over | the source's 'over' is a time period; the years are given |
| C7-016 | G4 | most | 'most' is part of 'most recent' (a time anchor on which survey), not a quantity limiter; the claim names the survey year. |
| C7-023 | G4 | up to | 'up to Level 2' is a detail the text does not state |
| C7-023 | G4 | up to and including | 'up to Level 2' is a detail the text does not state |
| C7-028 | G4 | over | The claim states the exact period the same unit gives (2019/20 to 2023/24). The unit's 'Over the five years' conflicts with p021:011, which dates the flexibility's introduction to 2018/19 (a logged source defect), so it is not carried. |
| C7-028 | G4 | some | 'some' is part of the intensifier 'by some distance', not a quantity limiter; the claim states the flexibility was the largest. |
| C7-038 | G4 | approximately | the approximate figure in the source is not used |
| C8-113 | G4 | some | the sentence on capacity funding for some of the funds is not used here; Chapter 9 gives it |
| C8-133 | G4 | over | in the source this gives a period, the forecast period, and the rise in investment, which is not used |
| C8-139 | G4 | may | the unit is used only for what the scheme offered, a bonus and an adviser; the qualifier concerns which of them produced the effect |
| C8-140 | G4 | may | the unit is used only for what the scheme offered, a bonus and an adviser; the qualifier concerns which of them produced the effect |
| C9-022 | G4 | more than | in the source this counts the bids an authority submits, not the cost |
| C9-034 | G4 | generally | 'more generally' is in the next sentence merged into this unit ('councils and local public services more generally are funded'); the quoted funding-per-resident sentence carries no such qualifier |
| C9-035 | G4 | over | 'over the last decade' gives a period; the text says 'for years' |
| C9-044 | G4 | over | 'over a long period' is in the source's parenthetical on the rolling reset, which the claim does not state; the claim's own qualifiers ('in theory', the thought-experiment framing) are kept |
| C9-087 | G4 | some | the sentence on capacity funding for some of the funds is not used here |
| C9-091 | G4 | little | 'did little to improve the employment of local residents' is given as 'no evidence that the jobs went to the people who lived there', from the paper's conclusion |
| C9-091 | G4 | suggest | the conclusion states the result without it |
| C9-093 | G4 | suggest | given as 'may simply have' |
| C9-095 | G4 | at least | belongs to the figure of 70% in the Budget, which the figure of 80% given in December replaces |
| C9-096 | G4 | over | 'over the coming months' is a period, given as 'still being worked out' |
| C9-099 | G4 | over | 'over time' belongs to other public bodies, which are not used |
| C9-099 | G4 | expect | belongs to authorities that do not yet exist, which are not mentioned |
| C10-009 | G4 | about | belongs to the profit figure, which is not used |
| C10-011 | G4 | many | 'Many' qualifies the preceding sentence merged into this unit ('Many of these are derived from ... lean manufacturing'); the quoted second sentence on incorrect information carries no qualifier |
| C10-012 | G4 | probably | belongs to what the firms themselves would have paid, which is not used |
| C10-012 | G4 | up to | false match on 'follow-up to' |
| C10-023 | G4 | at least | 'at least' is in the programme's eligibility rule (trading for at least one year), which the claim does not state; the claim's facts (dates, firm size, voucher) are unqualified |
| C10-027 | G4 | if | 'if we exclude … the results indicate' is reported as what the authors did and found: 'When they excluded …, the results indicated' |
| C10-027 | G4 | suggest | kept in the past tense as 'suggested' |
| C10-037 | G4 | likely | belongs to demand for other kinds of support, which is not used |
| C10-043 | G4 | many | belongs to a remark about cost savings, which is not used |
| C10-043 | G4 | only | belongs to a survey figure on unit costs, which is not used |
| C10-049 | G4 | provided | here a verb: borrowers who provided a company registration number |
| C10-066 | G4 | over | 'well over a half' of the practices dropped is given as 'most often' |
| C10-070 | G4 | around | belongs to the pay level at which the Austrian ban stopped, given here only as 'a certain level' |
| C10-070 | G4 | more than | belongs to the largest rise in earnings growth that the study can rule out, which is not used |
| C11-021 | G4 | around | belongs to one of the two judgements, which the text calls uncertain without giving its size |
| C11-021 | G4 | suggest | belongs to experiences in other countries; the unit is used only for the OBR's independence |
| C11-024 | G4 | may | belongs to an estimate of green belt land that is not used |
| C11-024 | G4 | up to | belongs to an estimate of green belt land that is not used |
| C11-027 | G4 | could | belongs to what the poorly performing projects could learn, which is not used |
| C11-031 | G4 | more than | belongs to the Environment Agency's savings, which are not used |
| C11-034 | G4 | around | belongs to the monthly cost of a project team, which is not used |
| C11-034 | G4 | could | belongs to a projection for 2030, which is not used |
| C11-041 | G4 | over | gives a period, 2025-2031, stated here as 'between 2025 and 2031' |
| C11-048 | G4 | often | belongs to the comparison with regulatory target dates, which this sentence does not make |
| C11-059 | G4 | most | belongs to where the constraint is most likely, which is not used |
| C11-064 | G4 | about | 'uncertainty about whether', not an approximation |
| C11-069 | G4 | likely | 'likely costs' means the costs a builder can expect, stated here as 'known in advance' |
| C11-107 | G4 | most | part of the phrase 'the most productive parts of the country', not a qualifier |
| C11-118 | G4 | most | 'most evident during the early and middle years' is given as gains that 'became harder to keep up' |
| C11-119 | G4 | only | 'only an approved baseline is published' is given in full by 'the cost that has been approved, not a forecast of the final bill' |
| C12-009 | G4 | few | 'a few years in the labour market' is a period description; the claim gives the ages (around 23 and 28) it refers to |
| C12-011 | G4 | at least | from 'still fairly high at least at a young age'; the text gives the figures at both ages |
| C12-012 | G4 | up to | 'educated up to Level 3' belongs to the gender-gap clause of the unit, which the claim does not use |
| C12-031 | G4 | over | gives the period studied |
| C12-037 | G4 | more than | qualifier is not in the cited unit's wording (merged from neighbouring text); the claim keeps the unit's own 'nearly half' |
| C12-056 | G4 | up to | 'up to' on S0114:p001:041 qualifies the £4,500 bursary merged into the same unit, not this claim |
| C12-063 | G4 | most | belongs to when most people joined; the text gives the whole period |
| C12-063 | G4 | up to | belongs to the payments for training, given here as 'some money for training' |
| C12-065 | G4 | in part | the text says only that the scheme was short of staff there, not that this was the cause |
| C12-065 | G4 | suggests | the verdict is given as what the evaluators thought might be justified |
| C12-066 | G4 | little | 'a little over one year' is how long people were being taken on, which is not used |
| C12-066 | G4 | over | 'a little over one year' is how long people were being taken on, which is not used |
| C12-066 | G4 | more than | 'no more than small' is given as 'this effect was small' |
| C12-066 | G4 | no more than | 'no more than small' is given as 'this effect was small' |
| C12-066 | G4 | only | belongs to which other jobseekers might lose out, which is not used |
| C12-070 | G4 | could | 'could be taken over an extended period' describes how the extra hours were spread |
| C12-070 | G4 | only | 'only significant at the 10 percent level' is given as 'less certain' |
| C12-074 | G4 | over | 'over half (53%)' is one part of the 66% |
| C12-075 | G4 | may | the range in which the true effect may lie is given in the next sentence as the hopeful end and the other end |
| C12-075 | G4 | subject to | sampling error is what the range in the next sentence describes |
| C12-075 | G4 | suggest | given as 'the evaluators estimated' |
| C12-075 | G4 | could | given as 'at the hopeful end of their range' |
| C12-075 | G4 | if | given as 'at the hopeful end of their range' |
| C12-075 | G4 | may | the range in which the true effect may lie is given in the next sentences |
| C12-075 | G4 | subject to | sampling error is given as 'those figures are uncertain' |
| C12-075 | G4 | if | the condition is given as 'could have been as low as' |
| C12-076 | G4 | up to | belongs to the maximum fee for each apprenticeship, which is not used |
| C13-001 | G4 | only | 'only' is in the next sentence merged into the unit ('firms that were only eligible for the large company rate'), which the claim does not use |
| C13-010 | G4 | over | gives the period studied |
| C13-022 | G4 | might | belongs to a remark on spillovers between areas, which is not used |
| C13-022 | G4 | most | belongs to a remark on local and national delivery, which is not used |
| C13-036 | G5 |  | the claim states what the report says in different sections, not that any figure is true |
| C13-036 | G4 | over | 'over the period of the grant' was added to the label from the preceding unit; this unit's text has no such qualifier, and the claim reports the section's figures as given |
| C13-042 | G4 | most | 'most likely level' is given as 'best estimate' |
| C13-056 | G4 | up to | belongs to the size of the cash credit, which is not used |
| C13-067 | G4 | most | 'the most conservative case' is given as 'at least half' |
| C13-067 | G4 | suggest | given as 'she concluded' |
| C14-021 | G4 | over | gives the period, 'in those same years' |
| C14-029 | G4 | several | belongs to departments where resourcing was improving, which is not used |
| C14-038 | G4 | more than | the source says 'more than a quarter', but its own figures (£797,000 to £600,000) give slightly less; the text says only that the budget was cut |
| C1-R03-b | G4 | some | 'some' and 'could' belong to the preceding paragraph 2.27's sentence ('some of the significant amount of spending ... could be pooled') merged into this unit before '2.28'; the quoted 2.28 sentence carries no qualifier |
| C1-R03-b | G4 | could | 'some' and 'could' belong to the preceding paragraph 2.27's sentence ('some of the significant amount of spending ... could be pooled') merged into this unit before '2.28'; the quoted 2.28 sentence carries no qualifier |
| C1-R05-b | G4 | up to | the qualifier belongs to the recommendation, which the facing cell of the same row states in full with it |
| C1-R15-b | G5 |  | the only unit carrying Rec 15's 'Accept' cell is merged with the recommendation text, whose label is 'recommended'; the claim states the government's response cell, a stated position |
| C1-R37-b | G4 | if | the qualifier belongs to the recommendation, which the facing cell of the same row states in full with it |
| C1-R60-b | G4 | conditional | the qualifier belongs to the recommendation, which the facing cell of the same row states in full with it |
| C1-R63-b | G4 | could | the qualifier belongs to the recommendation, which the facing cell of the same row states in full with it |
| C1-R78-b | G4 | at least | the qualifier belongs to the recommendation, which the facing cell of the same row states in full with it |

## What the gate does not establish

- **Everything the mechanical checks leave to judgement.** Limits of date, place or scope, mixed-status anchors and derived calculations are checked only by the two readers.
- **Truth of the sources.** The gate checks that each sentence says what its source says, with the source's qualifiers and modality. It does not check that the source is right. Where sources conflict, the chapters say so.
- **Choice of sources.** Which sources were found and chosen is a judgement. The gate cannot show that a better or contrary source was not missed.
- **Independence of the readers.** Both readers are AI models. Seeded faults show that each catches the kinds of error seeded, not that they share no blind spots.
- **Judgement.** The recommendations in Chapter 8 are the report's own. The gate checks only that each goes no further than the facts it rests on.


# Technical detail for Annex C

*Generated by `tools/build_annexes.py` from the repository and from the record of a replay run on commit 6086d02.*

## Names used in the report

| Code | Name in the report |
|---|---|
| M1 | Mayoral devolution |
| M2 | Levelling Up Fund awards |
| M3 | Firm-level productivity |
| M4 | Planning and major-project data |
| M5 | Adult skills devolution |
| M6 | Forecast panel (not used) |

## How far each specification was fixed and rebuilt

| Analysis | Specification fixed before results | Independent rebuild |
|---|---|---|
| M1 | Yes, by the project's own record, which cannot be audited from outside; amended three times after the data were acquired. | Partial: point estimates, event profile and employment sign reproduced, with fewer bootstrap draws; a 0.02-point employment difference unexplained; placebo diagnostics, specification checks and the synthetic control not rebuilt. |
| M2 | Yes; two amendments while the data were assembled. | Reproduced, sharing the project's spreadsheet reader. |
| M3 | Yes. | Reproduced. |
| M4 | Yes. | Reproduced except one post-hoc figure not used in the report (1.11 against 0.99 years). |
| M5 | Yes; one registered deviation (the Isles of Scilly dropped). | Reproduced, except one registered robustness check that the rebuild omitted. |

## What remains open

| Analysis | Unresolved | Consequence for use |
|---|---|---|
| M1 | A 0.02-point employment difference between original and rebuild; one column of mixed deal-date definitions not yet renamed. | None for the productivity result; the employment result is reported with its interval and sign rule only. |
| M3 | H1 and H3 are not interpretable or fail their reconstruction check. | Only H2 and H4 are used, H4 descriptively. |
| M4 | One post-hoc figure differs between original and rebuild (1.11 against 0.99 years). | That figure is not used; post-hoc results are labelled where used. |
| M5 | One registered robustness check (E4) has not been reproduced independently, and the specification changes made after the first results have not been independently checked. | The result is used only as "no detectable change", with its limits stated at each use. |

## M6: why the forecast panel was not used

M6 was to attach a probability to each of the dated tests in an earlier draft of Chapter 8. Four panels of AI forecasters were run, each after fixing the problems found in the last, and each was put on hold by the second model's review: evidence was missing or one-sided, resolution rules were misstated, and the records could not show how the runs were isolated. No M6 probability appears in the report, and Chapter 8's tests are now set out without probabilities.

## Pre-registration commits

- **M1.** Frozen 2026-12-20 14:40 GMT with a local SHA-256, before the project was under version control, and first committed in 0c62452. The estimates also follow Amendments 1 to 3, made after the data were acquired; Sol found that the files cannot show these were fixed before any outcome was seen, and that finding was accepted. M1's timing is therefore the project's own record, not externally auditable.
- **M2.** Frozen by commit 9b8d199, with Amendments 1 (50f517f) and 2 (5ec1fd7) made while the data were assembled and before the single frozen run (2ae96fa).
- **M3.** Frozen by commit 9959955.
- **M4.** Frozen by commit 150da72.
- **M5.** Frozen by commit 4bed0e7; one deviation (D1, dropping the Isles of Scilly) was registered after the freeze.

## How each review finding was answered

- **M1.** Sol's verdict was to hold the directional conclusions until the aggregation, the provenance of the smoothed series and the secondary decision rules were resolved. All nine findings are recorded as accepted (`RESULTS.md`): all three aggregations are now reported, the placebo exercise is relabelled as a diagnostic, and an amendment added unsmoothed sensitivity runs. One item, renaming a column of mixed deal-date definitions, is still pending.
- **M2.** All nine findings were answered with post-results corrections, including two corrected bid-to-place mappings (`RESULTS.md`).
- **M3.** Version 2 lists nine corrections answering the eleven findings, some grouped together; among them, it withdraws v1's "no slowdown" claims and adds a missing pre-registered output (`RESULTS.md`).
- **M4.** All twelve findings are recorded as accepted in version 2 (`RESULTS.md`).
- **M5.** The critical finding (the outcome is not limited to adult-education-budget learning) and nine others are recorded with the changes made or the check run (`RESULTS.md`). Three were answered late, on 2026-12-22, after the whole-report review: M2, that treated and comparison areas are different kinds of unit, is now stated in the card's limits and in Chapters 7 and 8; O5, that 2019/20 may have been a transitional year, is now in the card and `RESULTS.md`, which call the estimate an intention-to-treat contrast for living in a devolved area; and N4, an unsupported mechanism in the community-learning narrative, is met by `RESULTS.md` reporting that pattern descriptively without explaining it. Sol has not reviewed these responses.

## Replay

The first part of this section covers M1 to M6. M7 to M13 were run again from a clean copy of commit 74a279d on 23 December 2026, from the downloaded files to the headline figures. All 31 result files were regenerated, 30 of them byte for byte and one with the same content in a different layout. One input, the table prepared for M2 that M11 reads, was not rebuilt. The logs and the comparison are in `replay/m7_m13/`.

The models' result-producing scripts were re-run in a fresh checkout of commit 6086d02, with Python 3.13.5, NumPy 2.4.4, pandas 3.0.2, SciPy 1.17.1, statsmodels 0.14.6, openpyxl 3.1.5; OMP and OpenBLAS threads 1; macOS (Apple silicon). There were 27 such invocations: each model's main estimates, its sensitivity, post-hoc and validation scripts, every M6 aggregation, and the re-implementations; all 27 exited normally. Four check scripts were also run. M1's two synthetic checks of its inference reproduce the tables recorded in its pre-registration, to the precision recorded there, and M6's resolver tests all pass. M1's unit-test script fails: it expects a pre-trend field that the current estimator no longer writes, so that test is out of date. The data-build scripts that assemble each model's analysis data from the raw downloads, and the gate itself, were not part of the replay. Each regenerated JSON result was compared field by field with the committed file; in this environment every value was identical, not merely close. Fixed random seeds make this possible, but they do not guarantee it on other versions of Python or its libraries, where last-digit differences in floating-point output are possible.

One step was not isolated: M1's re-implementation read its data from the main checkout through a hard-coded path. The path was made relative to the repository (commit 85d68ff), and the step was re-run in a second fresh checkout, where it regenerated both of its tables byte for byte.

| Model | Main command | Replay run |
|---|---|---|
| M1 | `models/M1/run_all.sh` | exit 0, 171s |
| M2 | `models/M2/estimate.py` | exit 0, 4s |
| M3 | `models/M3/estimate.py` | exit 0, 5s |
| M4 | `models/M4/estimate.py` | exit 0, 1s |
| M5 | `models/M5/estimate_v2.py` | exit 0, 10s |
| M6 | `models/M6/aggregate_d.py` | exit 0, 0s |

The table gives only each model's main command. Every command, with its working folder, the logs and the comparison are kept in `replay/`; M1's shell script runs from `models/M1/`, and the rest run from the repository root. A file reported as not regenerated is an archived first-version output that no current script writes.

**What the repository holds and does not hold.**

- **Models:** the analysis data, code, results (both versions), pre-registrations and amendments, re-implementations and reviews of M1 to M5, and cards for M1 and M3 to M5 (M2 has none). M5's raw DfE file (*Further education and skills: geography – detailed summary*, 2016/17 to 2021/22) is not held: it must be downloaded from DfE's statistics service and checked against `data/raw/m5_probe/SHA256SUMS.txt` before M5 is replayed.
- **Sources:** the full sentence ledger and labels of every cited source (160 of 160), and the original document for 26 of them. The originals of the other 134 are not committed; they are listed with their publishers and addresses in `corpus/registry.json`.

## The seven analyses added on 23 December 2026

### M7. Local plans

Plan: `models/M7/PREREG.md`, committed before the results, with every later addition and correction listed at its end. Reviewed by Claude, with a response to every finding (`REVIEW_CLAUDE.md`); reviewed by Fable, a second Anthropic model (`REVIEW_FABLE.md`); not reviewed by Sol.

Independent rebuild, from the written specification alone, before that correction, using the same list of councils and adoption years (so it does not check that list): refusals -3.62 pp [-6.21, -0.90]; homes 0.419 [-0.575, 1.307]; with late adopters as the comparison -0.82 pp [-4.36, 3.43].

### M8. Where new homes go

Plan: `models/M8/PREREG.md`, committed before the results, with every later addition and correction listed at its end. Reviewed by Claude, with a response to every finding (`REVIEW_CLAUDE.md`); reviewed by Fable, a second Anthropic model (`REVIEW_FABLE.md`); not reviewed by Sol.

Independent rebuild, from the written specification alone and before that correction: most productive 3.741 (0.353 to 6.982), need formula 0.974 (0.041 to 1.831), eight cities -2.062 (-3.933 to -0.010); same population response.

### M9. Large cities

Plan: `models/M9/PREREG.md`, committed before the results, with every later addition and correction listed at its end. Reviewed by Claude, with a response to every finding (`REVIEW_CLAUDE.md`); reviewed by Fable, a second Anthropic model (`REVIEW_FABLE.md`); not reviewed by Sol.

Independent rebuild, from the written specification alone: 16.18% [5.31, 28.51] and 15.94% [6.46, 27.50]. Its value for the gap was GBP 79bn, because it was supplied with gross value added and not GDP.

### M10. The Local Growth Fund and what can be tested

Plan: `models/M10/PREREG.md`, committed before the results, with every later addition and correction listed at its end. Reviewed by Claude, with a response to every finding (`REVIEW_CLAUDE.md`); reviewed by Fable, a second Anthropic model (`REVIEW_FABLE.md`); not reviewed by Sol.

Independent rebuild, from the written specification alone, before awards were put on 2023 prices and before that correction: GBP 2.6 of yearly GDP per GBP 1 [-4.8, 10.0]; smallest detectable effect GBP 10.6; councils by lot 17% at best; the value of testing first the same in all 30 cases, and lower than the better alternative in 14 of them; the numbers of firms needed the same. The figures here before that change were 2.6, 10.6 and 16%. The rebuild counted 179 eligible councils because it included the rest of the UK. The concentrated neighbourhood designs and the fourth policy were worked out by a reviewer first and then added here, with the same results.

### M11. Sharing out the Levelling Up Fund

Plan: `models/M11/PREREG.md`, committed before the results, with every later addition and correction listed at its end. Reviewed by Claude, with a response to every finding (`REVIEW_CLAUDE.md`); reviewed by Fable, a second Anthropic model (`REVIEW_FABLE.md`); not reviewed by Sol.

Independent rebuild, from the written specification alone and before the Northamptonshire correction: 52%, 43% and 47% of the Levelling Up Fund money would move and 16% of the Local Growth Fund, against 52%, 43% and 48% here at that stage. In measuring how far need explains awards it kept the Isles of Scilly, whose one award was GBP 22,500 a head, and got 4%; with Scilly left out both gave 29%.

### M12. Cost and dates of major projects

Plan: `models/M12/PREREG.md`, committed before the results, with every later addition and correction listed at its end. Reviewed by Claude, with a response to every finding (`REVIEW_CLAUDE.md`); reviewed by Fable, a second Anthropic model (`REVIEW_FABLE.md`); not reviewed by Sol.

Independent rebuild, from the written specification alone: infrastructure total 14.5% [7.8, 22.5], median 0.3% [0.0, 7.3]; all projects 14.0% [8.5, 20.4]; infrastructure delay 1.8 [1.3, 2.3] years; both forecast tests failed.

### M13. What the recommendations could be worth

Plan: `models/M13/PREREG.md`, committed before the results, with every later addition and correction listed at its end. Reviewed by Claude, with a response to every finding (`REVIEW_CLAUDE.md`); reviewed by Fable, a second Anthropic model (`REVIEW_FABLE.md`); not reviewed by Sol.

Independent rebuild, from the written specification of the planned version alone: all five lines 11.2 (5.9 to 16.5); more public investment larger in 53% of draws; planning reforms already in force 9.2 (5.0 to 16.2). Neither this nor any other separate code has yet been run on the present version.
