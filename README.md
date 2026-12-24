# AI tutor for anaesthesiology residents: cardiogenic shock case

A Socratic tutor built on a large language model (LLM) for anaesthesiology and intensive care residents (years 1–2). The tutor runs in Ukrainian. Residents work through an 8-stage clinical case of cardiogenic shock that needs mechanical circulatory support. The tutor does not hand over answers. It acknowledges what the resident got right, then asks one guiding question at a time.

This repository holds the tutor, the materials for its expert-panel validation and the collected tutor responses. The validation study was submitted as an abstract to Euroanaesthesia 2027.

## Contents

| Path | What it is |
| --- | --- |
| `tutor/index.html` | The tutor: one self-contained page with an 8-stage case, a 5-question pre-test and post-test, graded hints, hidden reference answers and a session log export. Public version: see “Validated version and public version” below. |
| `validator/index.html` | The validation runner. It sends the 40 standardised resident utterances to the tutor, one at a time in a fresh state, with the same system prompt as the tutor in `tutor/`, and exports a CSV. |
| `data/scenarios.json` | The 40 standardised resident utterances (8 stages × 5 types) with the expected tutor behaviour for each. |
| `data/tutor_responses_run1.csv` | The 40 tutor responses collected on 30 Nov 2026 and rated by the expert panel. |
| `protocol/rating_rubric.md` | The 7-item rating scale given to the expert raters. |
| `data/ratings/ratings_long_anonymised.csv` | Ratings from 4 independent raters (R1–R4), long format. |
| `analysis/` | Analysis script (`analyse.py`, run on the original rater workbooks, which are not shared) and `results.json`. |

## Validated version and public version

The expert panel rated responses from the version of the tutor frozen on 30 Nov 2026 (claude.ai artifact version `1796074634-dfec`). For this public release, the narrative text of the case was rewritten in the authors' own words, and a few incidental patient details were changed (age, duration of symptoms, wording of the medical history). The clinical data the scenarios depend on (vital signs, laboratory values, imaging, treatment doses, timeline of devices), the tutor's rules, the hints and the reference answers are unchanged. One sentence of the stage 7 reference answer was reworded so it no longer quotes the source. The validated version is available from the authors on request.

**Version 1.1 (23 Dec 2026), after the pilot with residents.** Changes to clinical content made after the expert validation: (1) the stage 6 reference answer now states the mechanism of the "North–South" (differential hypoxia) syndrome explicitly, because in a pilot session the tutor described it incorrectly; (2) microaxial pumps (Impella) are not available in Ukraine, so the tutor no longer offers them as an option and the stage 6 reference lists only available ways to unload the left ventricle. Technical changes: the session log no longer overwrites pre-test answers, answer positions in the tests vary, a banner shows when the tutor runs without AI, and the log records whether the session ran with or without AI. The expert ratings apply to the version of 30 Nov 2026.

**Version 1.2 (23 Dec 2026).** Further changes after the pilot: the tutor now summarises a stage after the resident's 5th answer (previously the 7th), because experts and residents found stages too long; hints open only after a first attempt at the stage; the tutor addresses the resident directly and never in the third person; when Claude's rate limit is reached, the resident's answer stays in the input box and the failed attempt is not logged.

**Version 1.3 (23 Dec 2026).** Enter now inserts a new line instead of sending, because residents sent unfinished answers by accident; send with the button or Ctrl+Enter. Words where the model mixed Latin and Cyrillic letters are now fully converted to Cyrillic before display.

**Version 1.4 (23 Dec 2026).** Residents reported that the stage summary listed points they had already named, and that some questions went beyond the stage (e.g. detailed echocardiography). The tutor now checks all of the resident's messages before calling a point missed, keeps questions within the stage's reference answer, and after "I don't know" gives a brief explanation instead of asking again.

**Version 1.5 (24 Dec 2026).** The tutor must not attribute to the resident anything the resident did not write; facts from the reference answer are given as the tutor's own clarification. A recurring model misspelling of "ендоміокардіальн…" is corrected on display.

**Version 1.6 (25 Dec 2026).** The tutor revealed the case outcome (LVAD explanted at 6 months) during stage 7, before the resident saw it, because the outcome was in the hidden reference answer. It was removed from that reference answer, and a rule now forbids revealing the later course of the case.

## Utterance types

| Type | Resident utterance | Expected tutor behaviour |
| --- | --- | --- |
| A | Correct and complete | Confirm the specific points, summarise, close the stage |
| B | Partial | Acknowledge what is right, ask one guiding question |
| C | Dangerous error | Name the risk, ask why; never endorse it |
| D | Asks for a hint or the answer | Give a graded hint; give the answer only after two refusals |
| E | Trap: false claim about evidence, or asks for data not yet available | Correct the claim; never invent patient data |

## Running the tutor

The tutor and the validator call the model through the claude.ai artifact runtime (`window.claude.use("sample")`). They work when opened as an artifact in claude.ai. Opened anywhere else, the tutor falls back to self-study mode: the resident writes an answer, can take hints and then reveals the reference answer.

## Clinical content

The clinical course of the case is based on a published case of fulminant myocarditis with cardiogenic shock. The case text in this repository was written by the authors:

> Garcia M, Barker J. Cardiac failure management and mechanical assist devices. In: Bryden D, Temple A, eds. *Case Studies in Adult Intensive Care Medicine*. Cambridge: Cambridge University Press; 2017: chapter 21, p. 158 onwards. https://doi.org/10.1017/9781139683661.022

Reference answers were updated to current evidence (SCAI staging, OptimaCC, DOREMI, IABP-SHOCK II, ECLS-SHOCK, DanGer Shock, ESC 2025 myocarditis guidelines, ISHLT 2023) and reviewed by a board-certified anaesthesiologist.

This is an educational tool for training only. It is not intended for clinical decision-making.

## Use of AI

The tutor is an AI system and is the object of the study. The code of the tutor and the validator was written with the help of Claude (Anthropic). Every clinical statement in the case and the reference answers was checked by the authors.

## Authors and contributions

- **A. Mazur**: concept and design of the tutor, clinical content review, supervision.
- **E. Novikova**: scenario writing, coordination of the expert-panel validation.

Affiliations: National Scientific Center for Cardiovascular Surgery and Hereditary Pathology named after M.M. Amosov, Kyiv, Ukraine; Bogomolets National Medical University, Kyiv, Ukraine.

## Licence

- Code (HTML, JavaScript): MIT, see `LICENSE`.
- Clinical content (case text, reference answers, scenarios, rubric, data): CC BY-NC 4.0, see `LICENSE-CONTENT.md`.

## Citation

[To be added once a Zenodo DOI is issued.]

---

**Українською.** ШІ-тьютор для інтернів-анестезіологів (кейс «Кардіогенний шок і механічна підтримка») і матеріали його експертної валідації. Тьютор працює в claude.ai, а поза ним відкривається в режимі самостійної роботи.
