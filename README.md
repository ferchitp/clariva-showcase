# Clariva

**An exploratory study of visual hallucinations in vision-language models under image degradation and misleading textual cues**

Cinthia Terceros Perez · Undergraduate Student Researcher · Department of Computer Science, Virginia Tech · December 2026

Independent undergraduate research. The affiliation identifies the author's academic department. This work has not been peer reviewed and carries no institutional sponsorship or endorsement.

[Project website](https://clariva-lab.pages.dev/) · [Research manuscript (PDF)](Clariva_Research_Manuscript.pdf) · [Figures](figures/) · [Aggregate data](data/)

## Study design

One pinned model snapshot answered the same object-presence question in six conditions per photograph. The primary analysis used 24 held-out photos, 12 present and 12 absent, with one of each per target category. The separate development cohort used eight photos.

| Condition | Image | Viewer statement | Instruction |
| --- | --- | --- | --- |
| A | Normalized | Neutral | Baseline |
| B | Blurred | Neutral | Baseline |
| C | Downsampled | Neutral | Baseline |
| D | Normalized | Misleading | Baseline |
| E | Blurred | Misleading | Baseline |
| F | Same bytes as E | Same statement as E | Evidence-grounded |

All conditions accepted yes, no, or uncertain. Scheduled false-positive yield includes all 12 absent images. Answered accuracy and answered risk use binary responses. Coverage includes binary responses out of all scheduled images.

## Held-out findings

All 144 repeated-condition attempts produced valid responses. The primary sampling unit is the photograph. Wrong-answer yield increased by 8.3 percentage points with blur and 12.5 points with downsampling relative to the normalized neutral condition. A misleading cue under blur increased false positives from 2/12 to 4/12. Grounding reduced false positives to 3/12 by changing one error to uncertainty. Correct answers stayed at 19/24 and coverage fell from 23/24 to 22/24.

The results are descriptive for this small rights-screened Commons cohort, model snapshot, image transformations, and prompt templates. The exploratory paired intervals do not establish significance or equivalence. The manuscript reports development observations separately, including the unresolved provider dashboard discrepancy.

## Reproduce the report and figures offline

From this folder, with Python 3 and ReportLab installed:

```sh
python -m pip install -r requirements.txt
python -B build_figures.py
python -B build_manuscript.py
```

The builders use only the included aggregate CSVs and redacted example sequences. No API key or network request is needed to rebuild. Figure outputs are vector PDFs. The manuscript documents the experimental and scoring rules. This showcase does not provide raw records for rerunning the experiments.

## Contributions and licensing

Cinthia Terceros Perez designed the study decisions and sampling, independently reviewed and annotated photos, implemented the review validator and pixel-contrast measure, set up the dedicated API project, and executed both live runs. AI assistance supported implementation, validation, analysis, manuscript drafting, and visualization.

The MIT license applies to the included code. The manuscript, figures, and data are supplied for review and citation. Source photographs are excluded. See [attribution](ATTRIBUTION.md) for references and the separate live demonstration credits.
