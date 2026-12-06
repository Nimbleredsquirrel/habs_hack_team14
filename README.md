# Do heart and breathing signals add to EEG when predicting personal arousal responses to videos?

Team 14 (Multimodal AI), HABS × Université Paris-Saclay Neuro-AI Hackathon 2026

Arina Zamyshevskaya, Sara Imani, Jihane Nhari, Melissa Abider

**Question.** Do heart and breathing features improve prediction of a viewer's arousal deviation from the training-viewer clip mean, in participants unseen during training?

**Result.** No improvement was demonstrated in the tested setup: 714 trials, 57 participants and 32 clips from HABS cohort 2. All twelve primary-model within-person MAE gains were negative, and all conditional 95% bootstrap intervals included zero. The EEG-only reference and four complementary ridge models also showed no improvement beyond their shuffled-training-label controls. These findings do not establish equivalence, absence of physiological information or an unconditional upper bound on model performance.

[Paper](paper/Team14_HABS_paper.pdf) · [Current dataset specification](docs/train_test_dataset_specification.md) · [Historical mathematical protocol](docs/Team14_mathematical_research_protocol.pdf)

![Study design](figures/figure1_study_design.png)

## Repository contents

| Path | Content |
|---|---|
| `paper/Team14_HABS_paper.pdf` | Reviewed paper and three figures |
| `paper/manuscript.json` | Editable paper text, references and captions |
| `docs/train_test_dataset_specification.md` | Executed cardiorespiratory dataset specification |
| `docs/archive/train_test_dataset_specification_eye_v1.md` | Earlier EEG-eye selection plan, retained as historical context |
| `docs/Team14_mathematical_research_protocol.pdf` | Working EEG-eye protocol dated 15 November 2026, with a dated editorial clarification; not a registered preregistration |
| `notebooks/01_creating_the_dataset.ipynb` | Dataset construction, features, QC, references and folds |
| `notebooks/02_multimodal_pipeline.ipynb` | Primary models, sensitivities and coupling controls |
| `notebooks/03_eeg_only.ipynb` | EEG-only ridge and training-label controls |
| `notebooks/04_multimodal_evaluation.ipynb` | Complementary four-feature-set evaluation |
| `notebooks/05_eeg_heart_coupling.ipynb` | Exploratory cohort-1 EEG-heart analysis and optional main-sample mode |
| `results/evaluation_metrics.csv` | Primary and crossed-task aggregate metrics from notebook 2 |
| `results/complementary_analysis_summary.csv` | Four complementary ridge models and their error measures |
| `results/complementary_analysis_by_score.csv` | Observed scores and control-distribution summaries |
| `results/null_distributions.csv`, `results/null_cache_manifest.json` | Recomputed aggregate control draws and cache provenance |
| `results/eeg_heart_*.csv` | Cohort-1 coupling summaries, exact assignment fractions and Holm adjustment |
| `results/rating_variance_components.csv` | Descriptive REML components, with separate sample definitions |
| `figures/` | Three paper figures |
| `scripts/` | Figure generation, paper build and descriptive variance analysis |

The original HABS submission entry point, sample files, starting notebooks and organiser documents are retained. The project paper does not implement a replacement submission job in `process.py`.

## Data and access

Source: [`HABSteam/multimodal-eeg-emotion`](https://huggingface.co/datasets/HABSteam/multimodal-eeg-emotion), revision `3fea05994e17494a4da6b1d50ad7b7e8d4cdb096`. Each collaborator needs approved Hugging Face access. Research use remains subject to the source data-use agreement.

The main analysis uses organisers' PREPROCESSED EEG, ECG and respiration. Eye channels are excluded because the organisers confirmed irregular eye-stream misalignment. EEG and body channels share the exported ANTNeuro sampling grid; original hardware timing was not independently validated. ECG voltage and respiration volume are not physically calibrated.

No new raw recordings, per-trial feature tables or per-trial rating tables are added by this study release. Notebook 2's raw three-trial signal image is omitted from its public outputs. The original organiser-provided `sample/` remains unchanged. Notebook 5 includes participant-level eligibility summaries and aggregate plots.

### Upstream archive and EEG export

[Creating the Dataset on Kaggle](https://www.kaggle.com/code/arinazamyshevskaya/creating-the-dataset), builder version 11, starts from the private archive `cardiorespiratory_source.zip`. It contains `ingest_manifest.json`, the frozen 64-participant/32-clip plan and per-participant EEG/body arrays. Local selection and BDF ingestion preceded that notebook; the archive cannot be rebuilt from notebook 1 alone. Request the original ingestion code and frozen manifests from Arina to reproduce this upstream step.

[HABS EEG features and fixed folds v2](https://www.kaggle.com/datasets/arinazamyshevskaya/habs-eeg-features-fixed-folds-v2) is a column-filtered export of the same completed dataset. It uses the original 16 EEG features and the same retained rows, folds and training-only video references; it does not recompute EEG or select a different sample. Private Kaggle inputs require separate sharing permissions.

## Run order

| Notebook | Environment and input | Analysis |
|---|---|---|
| 1 | Kaggle CPU; private source archive | Reserve activation, features, joint QC (835 to 714 trials), training-only clip references and frozen partitions |
| 2 | Kaggle CPU; completed notebook-1 outputs | Twelve models; five outer and three inner folds; ten participant-and-clip-disjoint tasks; artifact sensitivities and descriptive same-clip re-pairing |
| 3 | Kaggle CPU or local Python; EEG export | EEG-only ridge; trial-averaged MAE and participant-macro Spearman correlation; 100 shuffled-training-label controls |
| 4 | Kaggle CPU or local Python; dataset and notebook-2 predictions | Four unweighted ridge models; raw and within-person MAE; 100 controls per feature set; private coupling-table exports |
| 5 | Colab; approved HF access or original private result archives | Exploratory EEG-heart coupling; whole-viewer assignment tests; historical eligibility sensitivities |

Notebooks 3 and 4 accept `HABS_INPUT_ROOT` and `HABS_OUTPUT_ROOT` for local execution. Notebook 2 accepts `HABS_DATA_ROOT` and `HABS_OUTPUT_ROOT`. Do not commit the generated per-trial exports, signal files or private caches.

Notebook 4 reuses a null cache only when its input/configuration fingerprint and CSV hash match. A legacy cache can be explicitly enabled with `HABS_ALLOW_LEGACY_NULL_CACHE=1`, but is then marked unverified. The public aggregate controls were recomputed without a legacy cache during review.

### Different metrics and controls

The primary endpoint is participant-macro within-person MAE gain: centre observed residuals and predictions within each evaluated participant for scoring only, then compare with zero residual. Positive gain is better. The primary models use participant/repeat weights; conditional two-way Poisson bootstrap intervals hold predictions, video references and scoring centring fixed. They do not capture all training uncertainty.

The complementary analysis uses unweighted ridge fitting and trial-averaged raw MAE. Its raw baseline is 1.483, versus 1.495 for the participant-macro raw-MAE baseline in notebook 2. These are different weighting schemes, not conflicting datasets. Its within-person baseline is 1.329.

For each training-label control, residuals are shuffled independently within participants in every inner-training table and the outer-training table. Inner-validation and outer-test outcomes stay unchanged. The reported `p` CSV fields are plus-one upper-tail fractions, labelled **p\*** in the paper. They are exploratory conditional training-label comparisons, not exact permutation-test p-values from one coherent full-dataset permutation. They also do not provide a paired test of incremental improvement over EEG alone.

### Cohort-1 coupling

Notebook 5 screened 24 viewers. The paper uses `EEG_heart_only`: 23 eligible viewers in two disjoint groups (12 and 11). The historical `original_mask`, which also requires eye and respiration features, retains 22 (12 and 10) and must not be mixed with the paper's physiology-only results. No eye feature enters a fitted model.

The four physiology-only whole-viewer assignment p-values are 0.134722, 0.493056, 0.181944 and 0.025000. Their minimum Holm-adjusted value is 0.100. This exact assignment calculation is a different procedure from the training-label controls above. Its exchangeability assumptions and exploratory scope still apply. The aggregate CSVs retain the notebook display's six-decimal precision; exact fractions are recovered from its enumerated assignment counts. Raw HF extraction for notebook 5 was not rerun during repository review.

## Main results

![Primary evaluation](figures/figure2_primary_evaluation.png)

| Feature set | Raw MAE | p* | Within-person MAE | p* |
|---|---:|---:|---:|---:|
| EEG only | 1.482 | 0.78 | 1.328 | 0.74 |
| Heart only | 1.477 | 0.64 | 1.333 | 0.78 |
| Heart + breathing | 1.476 | 0.51 | 1.327 | 0.49 |
| EEG + heart + breathing | 1.481 | 0.70 | 1.328 | 0.66 |

![Complementary analysis](figures/figure3_complementary_analysis.png)

## Descriptive rating variance

The early 30 / 7 / 63% statement refers to a crossed participant/video REML model on **5,751 metadata-eligible cohort-2 trials from 112 participants**, one earliest eligible session per participant. It is not a variance decomposition of the final 714 trials and does not measure decodable emotion. Residual variance includes interactions and noise.

The original code was recovered from the project history and reproduced during the 6 December 2026 review. The calculation and explicit sample construction are in `scripts/rating_variance_components.py`.

| Sample | Trials / participants / clips | Video share | Participant share | Residual share |
|---|---|---:|---:|---:|
| Early metadata-eligible cohort 2 | 5,751 / 112 / 252 | 29.9% | 7.0% | 63.1% |
| Selected candidates before QC | 835 / 64 / 32 | 36.7% | 7.1% | 56.2% |
| Final joint-quality sample | 714 / 57 / 32 | 37.9% | 8.0% | 54.1% |

This is descriptive analysis, not a physiological prediction result or power calculation. The final-sample valence fit required a documented Powell retry after L-BFGS failed to converge; the arousal fits used the original L-BFGS specification.

## Rebuild figures and paper

Use Python 3.11-3.13 for the pinned analysis dependencies. GPU acceleration is unnecessary for these linear models.

```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
python scripts/make_figure1.py
python scripts/make_figure2.py
python scripts/make_figure3.py
python scripts/build_paper.py
```

Figure scripts resolve paths relative to their own location and can be run from any working directory. `paper/manuscript.json` is the editable paper source. Development dependencies also support notebook validation and PDF inspection. The original runtime pins do not claim bit-identical rendering across fonts or platforms.

Only arousal prediction was evaluated; descriptive variance components also include valence. Valence prediction and unseen-theme tests were proposed but not executed. The protocol is retained as a historical plan; its Equation 18 additionally requires positive residual predictor variance, as clarified in its dated editorial note.
