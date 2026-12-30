# Circumstance or Effort? Fairness Auditing Under Declared Worldviews

Code and data for the preprint by Irene C. E. van Blerck, Marco Favier and Toon Calders: [arXiv:2612.46656](https://arxiv.org/abs/2612.46656).

The notebooks reproduce every result, table and figure in it. They are self-contained: the audit engine is defined in `analysis_notebooks/00_audit_engine.ipynb` and needs only standard Python packages.

## Contents

| Folder | Contents |
|---|---|
| `analysis_notebooks/` | The audit engine, six analysis notebooks with the outputs of a complete run, their saved results (`results_*.json`), the figures, and `requirements.txt` |
| `data/` | The factorial survey, the census extract, and the two synthetic data sets. `data/README.md` gives the source and license of each file |

| Notebook | Reproduces |
|---|---|
| `00_audit_engine` | Defines the functions and declarations used by all other notebooks. It computes nothing |
| `01_synthetic_markets` | Section 4.1 and Appendix E (synthetic data with known truth) and the tolerance figure |
| `02_factorial_survey` | Section 4.2 and Appendix F (the factorial survey of recruiters) and the German-pair figure |
| `03_survey_robustness` | The robustness checks of Section 4.2 and Appendix F, and the frontier figure |
| `04_census_acs` | Section 4.3 and Appendix G (the 2022 American Community Survey) |
| `05_decision_rule_simulations` | Power, size and coverage of the decision rule, and the check of the refinement lemma (Appendices B.6, C and F) |
| `06_synthetic_data` | Creates the two synthetic data sets in `data/` |

## Requirements

- Python 3.12 (the results were produced with Python 3.12.14) and the package versions in
  `analysis_notebooks/requirements.txt`.
- macOS or Linux. The notebooks run in parallel with the `fork` start method, which Windows does not offer. On
  Windows, use the Windows Subsystem for Linux.
- Keep the folder layout as it is. The notebooks look for the data in `data/`, next to `analysis_notebooks/`.

## Installation

```
cd analysis_notebooks
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Running the notebooks

Open them in Jupyter:

```
.venv/bin/jupyter notebook
```

Or run them from the command line. The executed copies are written to a new folder `executed/`, so the notebooks themselves stay unchanged:

```
.venv/bin/jupyter nbconvert --to notebook --execute --output-dir executed 01_synthetic_markets.ipynb
```

Every notebook loads the engine itself, so the notebooks can be run in any order with two exceptions.

1. `02_factorial_survey` must run before `03_survey_robustness`, which reads its results.
2. `06_synthetic_data` must run first if the synthetic data sets have been removed from `data/`, because it writes them.

## How the results are checked

Each notebook compares everything it computed with its saved results file in `analysis_notebooks/`.

- If the results file exists, the notebook checks that every value is reproduced and prints
  `OK: reproduces results_….json`. Any difference stops the notebook with an error.
- If the results file is absent, the notebook writes it.

To recompute everything from scratch, move the `results_*.json` files out of the folder and run the notebooks again. The data sets work the same way. `06_synthetic_data` writes a synthetic data set only if it is absent and otherwise checks it byte for byte. `04_census_acs` downloads the census data from the US Census Bureau only if the extract in `data/` is absent. The analyses use fixed seeds, so the results are identical on every run.

The notebooks also check values directly against the numbers printed in the paper. `paper_numbers.csv` lists where each number in the paper comes from, and `check_paper_numbers.py` compares them with the saved results given the paper's LaTeX source. Notebooks 01, 02, 04, and 05 end with a section that prints every value of their part of the paper from the saved results, so these values can be read in the notebook without running anything.

## Data

- **Factorial survey.** `hiring_discrimination_dataset.xlsx`, from Buttler et al., redistributed unchanged under
  CC BY 4.0. https://doi.org/10.17605/OSF.IO/74Q69
- **Census extract.** `acs2022_ca_tx_prime_age_extract.csv.gz`, from the 2022 American Community Survey public-use
  microdata of the US Census Bureau.
- **Synthetic data.** `synthetic_tolerance_example.csv` and `synthetic_selection_demo.csv`, created by
  `06_synthetic_data`.

See `data/README.md` for the full descriptions and the attribution.

## Citation

```bibtex
@misc{vanblerck2026circumstance,
  title         = {Circumstance or Effort? Fairness Auditing Under Declared Worldviews},
  author        = {van Blerck, Irene C. E. and Favier, Marco and Calders, Toon},
  year          = {2026},
  eprint        = {2612.46656},
  archivePrefix = {arXiv}
}
```

## License

Copyright (c) 2026 Irene C. E. van Blerck, Marco Favier, Toon Calders.
All rights reserved.

This code is not open source. You may run it unmodified to verify the results reported in the accompanying paper. Any other use, modification or redistribution requires written permission from the authors. See [LICENSE](https://github.com/irenevanblerck/circumstance-or-effort/blob/main/LICENSE) for the full terms.

The accompanying paper is a preprint. We intend to release the code under a broader license once the paper is formally published.

For permission requests, contact Irene van Blerck at irene.vanblerck@student.uantwerpen.be

### Third-party material

The following are not covered by this license and remain subject to their own terms:

- **Data:** the factorial survey and the census extract (see [Data](#data)).
- **Font:** the figures use Linux Biolinum, included in
  `analysis_notebooks/fonts/` under the SIL Open Font License.
