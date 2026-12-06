# Train and test dataset specification

| Field | Value |
|---|---|
| Version | Cardiorespiratory v2 |
| Date | 2026-11-21 |
| Source | `HABSteam/multimodal-eeg-emotion` |
| HF revision | `3fea05994e17494a4da6b1d50ad7b7e8d4cdb096` |
| Modalities | EEG, ECG, respiration |
| Primary target | `rating_arousal`, 1 to 9 |
| Secondary target | `rating_valence`, 1 to 9 |
| Status | Dataset builder version 11 completed on CPU. Parquet, physiological recalculations, split separation and all training references validated. Multimodal modeling version 2 completed separately; dataset and folds unchanged. |

The original EEG-eye plan is retained in `archive/train_test_dataset_specification_eye_v1.md`. This document describes the executed cardiorespiratory dataset. The original mathematical protocol is a prospective working document, not a registered preregistration. Its Equation 18 requires positive residual variance of the added predictor; if that variance is zero, the incremental linear prediction benefit is zero.

## 1. Dataset definition

### 1.1. Question and scope

Test whether shared EEG and cardiorespiratory features predict a viewer's arousal deviation from the training-viewer mean for the same video. Compare CCA with EEG-only, body-only and regularized concatenation on identical trial rows. Prediction gain is not guaranteed.

Eye tracking and pupil diameter are excluded. The organizer clarification supplied on 2026-11-21 attributes eye-stream timing distortion to XDF-to-BDF conversion with variable sampling and missing samples. Pupil diameter shares the glasses stream and is also excluded; the supplied message did not yet contain a separate confirmation about pupil. `alignment_max_residual_s` checks BDF-marker agreement with metadata, not eye alignment.

ECG and respiration preserve the multimodal design. Their association with affective film responses supports testing the hypothesis, not assuming that either is a specific measure of arousal. Cardiac activity can contaminate EEG electrically; breathing can accompany movement. Shared CCA variance alone is insufficient evidence of a neural emotion mechanism.

### 1.2. Selection

| Parameter | Rule |
|---|---|
| Cohort | 2 |
| Unit | One video trial from one participant |
| Session | Preserve the previously frozen day and participant plan |
| Sample | Initial 48 IDs and predetermined reserve of 16 IDs |
| Panel | Preserve the same 32 clips, two per theme |
| Seed | `20261112` |
| Outer folds | Preserve the original five folds: 13/13/13/13/12 IDs before QC |
| Candidate count | 835 trials, 834 participant-video pairs before new QC |
| Selection basis | Original coverage and demographic constraints; no new selection using ratings or model scores |
| Minimum retained trials | Eight joint-quality trials per participant |

Retaining the original plan isolates the modality change. Previous exclusions based on missing eye onset do not apply to v2. Fixed trial/session QC can produce a different accepted sample.

Activate the complete predetermined reserve if the initial stage retains fewer than 45 IDs with eight trials, fewer than 12 viewers for any clip, or fewer than eight viewers for any required clip in an outer training fold. Never activate it based on prediction scores.

### 1.3. Video panel

| Theme | Exact filenames | Role |
|---|---|---|
| Table | `table_1.mp4`, `table_2.mp4` | Object reference |
| Chair | `chaise_3.mp4`, `chaise_2.mp4` | Second object reference |
| Spa | `spa_3.mp4`, `spa_2.mp4` | Pleasant, low activation |
| Cozy environments | `cosy_3.mp4`, `cosy_2.mp4` | Calm indoor context |
| Beautiful landscapes | `beauxpaysages_2.mp4`, `beauxpaysages_1.mp4` | Calm outdoor context |
| Concerts | `concerts_2.mp4`, `concerts_1.mp4` | Pleasant activation with audio |
| Victory | `victoire_3.mp4`, `victoire_2.mp4` | Social positive activation |
| Extreme sports | `sportsextremes_2.mp4`, `sportsextremes_3.mp4` | Activation with mixed appraisal |
| Bullying | `bullying_1.mp4`, `bullying_3.mp4` | Negative social context |
| Exploitation | `exploitation_2.mp4`, `exploitation_1.mp4` | Negative social context; high coverage |
| Homelessness | `sdf_3.mp4`, `sdf_1.mp4` | Additional negative social context |
| Teeth | `dents_3.mp4`, `dents_1.mp4` | Bodily unpleasant content |
| Toilets | `toilettes_3.mp4`, `toilettes_2.mp4` | Everyday visceral-negative context |
| Vomiting | `vomit_3.mp4`, `vomit_2.mp4` | Additional visceral-negative context |
| Broken objects | `objetscasses_2.mp4`, `objetscasses_1.mp4` | Variable personal appraisal |
| Fear of heights | `peurduvide_2.mp4`, `peurduvide_3.mp4` | High activation, variable pleasantness |

### 1.4. Sources and timing

| Source | Use |
|---|---|
| `PREPROCESSED/P*/P*_day-*_task-emotion-video_multimodal.bdf` | EEG, ECG, Resp and TAL events |
| Matching `.record_map` | Channel identity, units, rates, shared stream and export provenance |
| Matching `_metadata.json` | Trial identity, segment origin and event timing |
| `labels_train.csv` | Observed ratings and `self_reported_emotion_1` |
| `participants_train.csv` | Original selection audit: cohort, age, recorded gender |
| `videos/videos.csv` | Exact clip paths, themes, duration and dimensions |

Read `TESTSUBJECT` as missing. Exclude expected emotion labels, `final_emotion_label` and release-wide rating aggregates from predictors. No rating imputation.

For every source recording require EEG, ECG and Resp in the same ANTNeuro stream, equal nominal 1,000 Hz rates, matching effective rates and compatible BDF headers. Time is the BDF sample index divided by its header rate, consistent with the loader's `time_s`. Preserve separate sample-time arrays after resampling. ECG header units are mV, but the observed scale is not independently calibrated. Export header-scaled values with `ecg_amplitude_calibration_verified=False`; derive no primary features from absolute ECG amplitude. This validates the common exported sampling grid; it is not independent hardware-timing validation.

Require unique TAL start/end markers, TAL-to-metadata onset error at most 2 ms, actual trial duration at least 9 s, valid signal coverage and five seconds of pre-onset data. Do not interpret `alignment_max_residual_s` as a sensor-to-sensor accuracy estimate.

### 1.5. Windows and processing

| Item | Definition |
|---|---|
| Pre-onset reference | -5 to 0 s |
| Analysis | 1 to 9 s |
| Early cardiac interval | 1 to 4 s |
| Late cardiac interval | 6 to 9 s |
| EEG | Fixed polyphase resampling to 250 Hz |
| ECG | Fixed polyphase resampling to 250 Hz; NeuroKit polarity detection, cleaning and R-peak detection |
| Resp | Fixed polyphase resampling to 25 Hz; 0.05 to 1 Hz Butterworth filtering |
| Continuous processing | Fixed filters and peak detection on the task recording before epoch extraction |
| Learned preprocessing | None during dataset construction |

Cardiac HR is the arithmetic mean of `60 / RR` over valid complete intervals. Assign interval rates to their midpoints for the early/late summaries and slope.

The pre-onset interval measures the preceding state. Its screen content and physiological state are not established as neutral rest. Respiration references may contain less than one complete breath; export cycle counts and retain this limitation in interpretation.

This is an offline pipeline: zero-phase filters can use surrounding samples, including samples across event boundaries. It is not a causal or real-time predictor. Continuous signal processing can use adjacent samples. Primary cardiac features use RR intervals entirely inside the declared baseline or analysis window. Supplementary respiratory rates that use cycles crossing the analysis boundary are explicitly flagged and excluded from the default feature set.

### 1.6. Feature blocks

| Block | Primary features | Interpretation |
|---|---|---|
| EEG, 16 | Regional log10 power in theta 4-8, alpha 8-13, beta 13-30, gamma 30-45 Hz; occipital, left/right parietal and central ROIs | Same posterior/central EEG design as v1 |
| ECG, 4 | Mean HR, HR minus pre-onset mean, late minus early HR, HR slope | Short-window cardiac dynamics |
| Resp, 4 | Log analysis/reference IQR ratio, log variation-per-second ratio, slope divided by reference IQR, fraction of rising samples | Relative belt-waveform descriptors; not tidal volume or respiratory rate |
| Supplementary | Complete-breath counts, within-window rate when estimable, contextual rate and boundary-use flag, reported emotion | Reliability and descriptive annotation |
| Nuisance | EEG-ECG and EEG-Resp correlations, EEG flat/spike fractions, ECG detector agreement and plausible-RR fraction, body flat fractions | Acquisition and artifact diagnostics |

No LF/HF, respiratory sinus arrhythmia or primary HRV claims from these 8 s windows. Some resting-ECG studies support 10 s RMSSD, but that does not validate event-related HRV estimation in this protocol.

Export a separate 16-feature EEG sensitivity block after per-trial OLS projection of ECG, its derivative and adjacent 4 ms shifts. This label-free operation can remove physiological neural coupling as well as artifact. It is a sensitivity analysis, not validated artifact-free EEG. Export its video residuals using the same training-only rules.

### 1.7. Joint QC

| Check | Rule |
|---|---|
| Source integrity | Pinned revision, HF source hash when available, sidecar hashes and derived-input checksums |
| EEG | Finite samples; median ROI 95th-minus-5th percentile spread above 0.1 µV; 80th percentile channel spread below 500 µV |
| Cardiac intervals | At least four valid analysis RR intervals and two valid reference RR intervals |
| RR plausibility | 0.3 to 2.0 s; at least 90% of analysis intervals plausible |
| Detector agreement | NeuroKit versus Hamilton R-peak F1 at least 0.8, tolerance 50 ms; refine Hamilton QRS candidates to the local ECG maximum within ±100 ms before matching |
| Body flatness | At most 20% exactly repeated adjacent raw samples in either response channel |
| Resp reference | Positive finite excursion and variation; analysis/reference IQR ratio between 0.01 and 100 |
| Features and labels | All default features and both target ratings finite |

These are fixed operational QC screens, not clinically validated thresholds. Preserve every exclusion reason. Do not tune QC using labels or held-out prediction performance.

## 2. Train and test construction

### 2.1. Partitions

| Regime | Train | Test | References |
|---|---|---|---|
| Primary, five folds | Participants outside fold k; known panel clips | Participants in fold k | Training-participant video means |
| Inner validation | Three participant-grouped subdivisions of outer train | Held-out inner participant group | Recomputed within each inner train |
| Crossed, ten tasks | Participants outside fold k; clip half A or B | Fold k participants; opposite clip half | Raw features and ratings; no unseen-clip means |

For primary outer and inner partitions, retain only clips with at least eight unique training viewers. All 32 clips pass in every outer partition; inner partitions retain 29 to 32 clips.

Clip halves each contain one clip per theme. All repeats of a participant remain in the same outer and inner group. Default root `train.parquet` and `test.parquet` are primary fold 0. These are internal CV partitions, not an external untouched evaluation set.

For each video, average repeated trials within each training participant first, then average across training participants. Subtract those training-only references from ratings, default features and the ECG-regressed EEG sensitivity block. Never use one complete-dataset residual target. Pair weights equal the inverse retained repeat count for each participant-video pair.

### 2.2. Modeling contract

1. Use `feature_blocks.json` to select predictors explicitly. Keep IDs, labels, supplementary fields and QC fields out of default predictor matrices.
2. Fit scaling, imputation where applicable, dimensionality reduction, CCA and prediction models inside training partitions. Reduce ECG and Resp blocks separately before combining if reduction is used.
3. Evaluate EEG-only, body-only, EEG-ECG, EEG-Resp, joint CCA and concatenation on identical joint-quality rows.
4. Report artifact sensitivity using the ECG-regressed EEG block and nuisance-only predictors. Shared variance can reflect cardiac electrical contamination or motion.
5. Primary endpoint: participant-averaged within-person arousal prediction gain over the zero-residual/video-mean baseline. Report MAE, residual R-squared and within-person correlation as supporting metrics; valence is secondary.
6. Account for participant and video dependence in uncertainty. CCA correlation alone is not prediction accuracy.

EEG-quality-passed trials are exported separately for auditing body-related attrition. They do not replace the matched joint-quality rows in modality comparisons. Unseen-theme evaluation, sensory video diagnostics and model fitting remain outside this construction notebook.

### 2.3. Execution and artifacts

Local ingestion reads gated HF BDFs using the existing authenticated account and extracts only required channels. A private Kaggle input dataset contains these derived source arrays, selected trial metadata, checksums and source audits. It contains no access tokens. Kaggle performs physiological feature extraction, joint QC, reference construction and final Parquet export. Source BDFs are not uploaded.

| Artifact | Content |
|---|---|
| `participants.parquet`, `videos.parquet`, `candidate_trials.parquet` | Frozen plan and candidate panel |
| `trials.parquet`, `features.parquet` | Accepted joint rows, targets, features and provenance |
| `signals/P*.parquet` | EEG 1-9 s; raw/clean ECG and Resp -5-9 s; times, R peaks, units and rates |
| `eeg_quality_passed_trials.parquet` | EEG-quality rows before joint body filtering |
| `train.parquet`, `test.parquet`, `reference_means.parquet` | Default primary fold 0 |
| `primary/fold_*/` | Five outer folds, three inner splits each |
| `crossed/fold_*/heldout_*/` | Ten participant-and-clip-disjoint tasks |
| `exclusions.parquet`, `source_audit.json` | QC and source audit |
| `feature_blocks.json`, `dataset_report.json`, `split_manifest.parquet`, `checksums.json` | Column contract, counts, versions, partitions and hashes |

Builder: `../notebooks/01_creating_the_dataset.ipynb`. V1 eye-based notebook and specification are archived separately. V1 outputs are superseded for joint analysis.

### 2.4. Executed build

| Quantity | Result |
|---|---:|
| Source IDs checked | 64 |
| Accepted IDs | 57 |
| Accepted trials | 714 |
| Videos | 32 |
| Minimum viewers per video | 15 |
| Minimum outer-training viewers per video | 10 |
| Default train | 561 trials, 45 IDs |
| Default test | 153 trials, 12 IDs |
| Primary features | 24: EEG 16, ECG 4, Resp 4 |
| EEG artifact-sensitivity features | 16 additional columns |
| Parquet checksums verified | 148 |

Exclusions total 121: ECG peak quality 75, insufficient valid RR intervals 15, fewer than eight joint trials per ID 15, missing pre-onset reference 13, EEG quality 3. No eye-onset exclusion is used.

The median analysis window contains one complete respiratory cycle; 57.4% of reference windows contain no complete cycle. Respiratory-rate fields remain supplementary. Across 586 trials shared with v1, EEG log10-power features differ by at most 3.59e-7 from numerical processing precision.

Full per-trial outputs remain in the private Kaggle dataset and notebook outputs. They are not redistributed in this repository. The public aggregate metrics are in `../results/evaluation_metrics.csv`. Exported unfiltered ECG values are polarity-normalized; `ecg_was_inverted` records the operation. Original source values remain in the private input dataset.

### 2.5. Research basis

- [Respiratory responses associated with affective processing of film stimuli](https://pubmed.ncbi.nlm.nih.gov/15620792/): supports testing respiratory responses to film valence/arousal, not prediction accuracy in HABS.
- [Effects of cardiovascular arousal on emotional experience](https://pubmed.ncbi.nlm.nih.gov/35246936/): cardiovascular and respiratory responses depend on emotional context and physiological state.
- [Validity of ultra-short HRV recordings](https://pubmed.ncbi.nlm.nih.gov/26414314/): duration-dependent reliability; resting 10 s RMSSD findings do not establish validity for this event-related 8 s protocol.
- [NeuroKit event-related analysis](https://neuropsychology.github.io/NeuroKit/examples/bio_eventrelated/bio_eventrelated.html): continuous biosignal processing followed by event extraction.
- [Cardiac field effects on EEG](https://pubmed.ncbi.nlm.nih.gov/9146492/): cardiac electrical activity can generate scalp EEG artifacts.
- [Regression-based cardiac artifact removal](https://pubmed.ncbi.nlm.nih.gov/37149738/): motivates sensitivity controls; the simple OLS branch here is not the validated neural-network method in that study.

Modeling: `../notebooks/02_multimodal_pipeline.ipynb`. Public aggregate results: `../results/evaluation_metrics.csv`. Full validation and model outputs remain in the private Kaggle notebook. Five outer folds, three inner folds and ten crossed tasks completed. EEG-only baseline remains separate.

The later complementary analysis (notebooks 3 and 4) uses unweighted ridge fits and trial-averaged raw MAE. Its independently shuffled training-table controls are exploratory comparisons, not exact full-dataset permutation tests. Their raw-MAE baseline therefore differs from the participant-weighted primary baseline. Valence and unseen-theme evaluations were not executed.

Descriptive rating variance was independently reproduced during the 6 December 2026 repository review. For arousal, video/participant/residual shares were 29.9/7.0/63.1% in the early 5,751-trial sample and 37.9/8.0/54.1% in the final 714-trial sample. See `../scripts/rating_variance_components.py` and `../results/rating_variance_components.csv`. These are random-intercept variance components, not proportions of decodable emotion. Valence components are descriptive only; no valence predictor was evaluated.
