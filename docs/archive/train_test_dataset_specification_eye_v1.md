# Train and test dataset specification: archived EEG-eye plan

| Field | Value |
|---|---|
| Dataset | `HABSteam/multimodal-eeg-emotion` |
| Hugging Face revision | `3fea05994e17494a4da6b1d50ad7b7e8d4cdb096` |
| Repository revision | `f543b4584fca4d19027895351c9a71405713fc72` |
| Date | 2026-11-12 |
| Status | Selection and provisional splits defined. Full-panel signal QC and EEG-eye timing verification pending. Models not evaluated on the full panel. |

## 1. Dataset Definition

### 1.1. Objective and units

**Objective:** test whether shared EEG-eye information predicts individual subjective responses beyond video-associated and stable participant effects.

| Term | Definition |
|---|---|
| Cohort | Participants recorded under a specified acquisition protocol |
| Session | One participant's recording visit on one day, containing several tasks |
| Trial | One video presentation to one participant, with signals and ratings |
| Within-video variation | Differences between viewers of the same video |
| Between-video variation | Differences in average responses associated with different videos |

Within-video residuals can include attention, stable preferences, artifacts and noise. They do not identify transient emotional state by themselves.

### 1.2. Sources

Dataset paths are relative to the pinned Hugging Face root.

| Source | Use |
|---|---|
| `PREPROCESSED/P*/P*_day-*_task-emotion-video_multimodal.bdf` | Primary EEG, pupil, gaze and TAL events |
| Matching `.record_map` | Channel identity, units, native rates, stream onset and sample counts |
| `PREPROCESSED/P*/P*_day-*_metadata.json` | Session events, media filenames and segment origins |
| `labels_train.csv` | Trial keys, arousal, valence and self-reports |
| `participants_train.csv` | Cohort eligibility, age and recorded gender |
| `markers.csv` | Marker-code lookup; not event timing |
| `videos/videos.csv` and source clips | Clip paths, themes, durations and sensory diagnostics |
| CURATED artefact blocks | Technical timing and ocular-artifact checks |

Read `TESTSUBJECT` as missing. Exclude assigned/expected emotion labels and full-release aggregates in `videos.csv` from predictors and training reference means.

### 1.3. Participant and session selection

| Parameter | Specification | Reason |
|---|---|---|
| Cohort | 2; eligible pool of 112 IDs | Continuous ratings, self-reports and consistent protocol |
| Session | Earliest with EEG, pupil, gaze and at least 20 metadata-verified trials | Fixed rule independent of model results |
| Sessions per ID | One emotion-video block | Limits day effects |
| Initial sample | 48 IDs | Initial processing stage |
| Predetermined reserve | 16 IDs | Coverage and QC losses |
| Seed | `20261112` | Reproducibility |
| Selection objective | Maximize minimum viewers per clip, then total coverage; constrain age-by-recorded-gender composition | Shared-video coverage without outcome-based selection |
| Candidate requirement | At least eight panel videos per ID | Within-participant comparisons |

Observed counts before signal QC:

| Quantity | Initial 48 IDs | Maximum 64 IDs |
|---|---:|---:|
| Panel trials | 653 | 835 |
| Minimum viewers per clip | 17 | 21 |
| Download volume | 14.04 GB, including sidecars | 18.72 GB BDF, plus sidecars |

The maximum sample contains 834 unique participant-video pairs and 21 to 36 viewers per clip. Each session contains 45 to 54 verified video trials, usually 52; the median task-block duration is 23.2 minutes. Individualized stimulus selection leaves 8 to 21 panel trials per ID.

Sample-size rationale: under assumed losses of 10% of recordings and 20% of remaining trials, simulations retained at least 12 viewers for a median 11 of 32 clips with 32 IDs, versus all 32 clips with 64 IDs. These are coverage simulations, not measured QC rates or established prediction power.

Activate the reserve if fewer than 45 IDs retain eight valid panel trials, a clip retains fewer than 12 viewers, or an outer training partition has fewer than eight viewers of a required clip. Do not activate it based on scores or significance.

Participant IDs are provisional person-grouping keys. Use organizer-supplied alias groups if available. Cohort 2 has 71 IDs with two available days but no verified cross-day repeats of the same participant-video pair; stable stimulus preferences and transient state cannot be fully separated.

### 1.4. Video panel

Select two clips per theme by verified viewer coverage, requiring source duration of at least 10 seconds. Do not rank by rating variance or model performance. Theme roles describe stimulus contrasts, not participant emotion labels.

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

Full matching of brightness, motion and sound is not required. Record these properties and test stimulus-related explanations. Video demeaning removes a common additive effect, not individual light sensitivity or gaze-dependent illumination. Scene-camera gaze is not a screen coordinate without a verified mapping.

### 1.5. Modalities and targets

| Block | Proposed features |
|---|---|
| EEG | Posterior/central regional log band powers |
| Pupil | Baseline-relative mean, late-minus-early response, slope and dispersion |
| Gaze | Horizontal/vertical dispersion and native-timeline movement summaries |
| QC/nuisance | Coverage, rate, flatline, spikes, interocular disagreement and timing status |

**Primary CCA:** EEG versus combined pupil and gaze. Reduce pupil and gaze blocks separately before combining them. This configuration supersedes the earlier pupil-only priority in the earlier design notes.

| Target | Source | Role |
|---|---|---|
| Arousal | `rating_arousal`, scale 1 to 9 | Primary subjective activation target |
| Valence | `rating_valence`, scale 1 to 9 | Secondary pleasantness target; same evaluation protocol |
| Reported emotion | `self_reported_emotion_1` | Supplementary annotation |
| Final emotion | `final_emotion_label` | Excluded as primary target because it is derived partly from valence/arousal |

Rationale for primary arousal:

1. Pupil changes are associated with arousal-related neural activity. Direct evidence includes nonhuman primates; pupil size is not a selective readout of one nucleus or emotion. [Joshi et al., 2016](https://pubmed.ncbi.nlm.nih.gov/26711118/).
2. Human movie-viewing data link EEG power, pupil diameter and subjective arousal, supporting this hypothesis without establishing prediction in HABS. [Camenzind et al., 2026](https://onlinelibrary.wiley.com/doi/full/10.1111/ejn.70543).
3. Coupling also reflects cognition and shared sensory input; emotional pupil effects depend on luminance. [Madsen and Parra, 2022](https://academic.oup.com/pnasnexus/article/1/1/pgac020/6546204), [Pan et al., 2024](https://doi.org/10.1038/s41598-024-70895-5).
4. The original working notes reported the following cohort-2 variance estimates. The original fitting code was recovered from the project history and independently reproduced during the 6 December 2026 review. The calculation is in `../../scripts/rating_variance_components.py`, and aggregate results are in `../../results/rating_variance_components.csv`. These are not estimates for the final 714-trial sample:

| Target | Video variance share | Participant share | Residual share |
|---|---:|---:|---:|
| Arousal | 29.9% | 7.0% | 63.1% |
| Valence | 69.0% | 1.5% | 29.5% |

Source: REML model `rating ~ 1 + (1 | participant) + (1 | video)`, 5,751 trials. Residual variance includes noise and interactions, not just decodable emotion. Declaring arousal primary fixes the main claim; report valence regardless of its result.

## 2. Train and Test Construction

### 2.1. Assembly and timing

1. Load pinned sources and selection manifests.
2. Preserve participant folds and clip halves before fitting features or models.
3. Link each participant/day/start marker to one metadata event, matching video and BDF TAL markers.
4. Verify stream alignment, valid signal coverage and padding boundaries.
5. Apply predefined QC and reserve rules; record exclusions.
6. Freeze accepted trials, splits, checksums and feature version.

```text
segment_onset_s = event_onset_s - metadata_time_origin_s
proposed analysis window = onset + 1 s to onset + 9 s
```

Use the matching record map for native eye rates and onset. Missing `OnsetSeconds` is not verified zero. Do not infer event timing from video order or correct clocks by maximizing test correlation.

Release gate: all accepted trials require verified alignment. Current pilot checks found TAL/JSON starts within 1 ms for 54 trials, but do not establish full-panel EEG-eye alignment. Ten selected session maps lack eye onset information. Nominal 10-second protocol durations must be checked against actual end markers.

### 2.2. Data tables

| Table | Required fields |
|---|---|
| Trial manifest | `trial_id`, participant/person-group ID, cohort, day, video, theme, block, markers, event index, onset/duration, source paths, ratings, active/reserve status, outer fold, clip half |
| QC/provenance | Timing status, QC status, exclusion reason, source revision/checksum and feature version |
| Repeat weights | Inverse retained repeat count per participant-video pair |
| Features | One keyed row per accepted trial and feature version |
| Fold targets | Trial ID, evaluation fold, permitted training reference mean and residual target |

A residual target is fold-dependent:

```text
rating_residual = observed_rating - mean_rating_for_video_in_training_participants
```

Compute reference means again within each inner training split. Never create one residual-label column using the complete dataset. Do not impute missing ratings.

### 2.3. Evaluation splits

Let `P_k` be participant fold `k`. Clip halves A and B each contain one clip per theme.

| Evaluation | Training | Test | Target/model |
|---|---|---|---|
| Primary: new IDs, known videos | Active IDs outside `P_k`; complete panel | IDs in `P_k`; complete panel | Video-residual ratings and video-residual CCA |
| Secondary: new IDs, unseen clips | IDs outside `P_k`; half B | IDs in `P_k`; half A | Raw ratings and total CCA |
| Secondary, reverse direction | IDs outside `P_k`; half A | IDs in `P_k`; half B | Raw ratings and total CCA |
| Unseen-theme stress test | Exclude held-out themes | Held-out IDs and themes | Raw ratings; both clips of each held-out theme excluded from training |

Split rules:

- Five fixed outer participant folds; full-sample sizes 13/13/13/13/12 before QC.
- All windows, repeats and days of a participant group stay in one fold.
- Hyperparameter validation uses participant-grouped subdivisions of outer training only.
- The two clip directions yield ten crossed evaluation tasks.
- Unseen clips have no training video means for ratings or physiological features. Do not apply unde-meaned test features to a video-demeaned training pipeline.
- Observations from training IDs viewing held-out clips cannot enter the strict crossed model as a reference set.
- A matched seen-clip comparison can use the same fitted model and held-out IDs on training-half clips.

These are internal cross-validation conditions, not an untouched external test release. An unseen clip within a familiar theme is not an unseen theme.

### 2.4. Preprocessing and calibration

Fit imputation, scaling, block reduction, PCA, CCA, nuisance regression, reference means, target transformations and regression hyperparameters inside the applicable training partition.

| Condition | Permitted information |
|---|---|
| Strict | Training-fitted transformations and declared trial-level measurements |
| Session-calibrated sensitivity | Unlabelled held-out session statistics; report separately as transductive calibration |
| New-video reference calibration | Explicit independent reference viewers and cross-fitting; declare any reference ratings |

Do not combine strict and calibrated scores. Fixed unit conversion and fixed feature formulas may precede model fitting.

### 2.5. Comparisons and scoring

| Comparison | Purpose |
|---|---|
| Video-mean baseline | Gain beyond the typical stimulus response |
| EEG-only, pupil-only, gaze-only | Unimodal baselines |
| EEG-pupil and EEG-gaze CCA | Ablations of the combined eye block |
| Regularized concatenation versus joint CCA | Value of learning a shared representation |
| Total versus video-residual CCA | Video-associated versus within-video association |
| True versus different-person/same-video pairing | Dependence on actual person pairing |
| Posterior/central versus full EEG montage | Ocular-artifact sensitivity |
| QC/nuisance-only predictor | Sensor/acquisition-related prediction |

CCA correlation is not an emotion-prediction metric. Same-video re-pairing is a diagnostic control, not automatically a valid permutation test under repeated observations.

| Output | Definition |
|---|---|
| Primary metric | Participant-averaged within-person arousal prediction gain against the zero-residual baseline |
| Supporting metrics | Raw-rating MAE, residual R-squared, within-person correlation and out-of-fold CCA association |
| Secondary target | Same evaluation for valence |
| Uncertainty | Account for participant and video dependence; theme dependence for theme-level claims |
| Multiplicity | One primary arousal claim; declared correction for secondary inferential comparisons |

For the within-person metric, centre observed residuals and out-of-fold predictions separately within each participant during scoring only. Never pass the participant's mean test rating to the predictor. Report this metric separately from absolute-rating accuracy.

### 2.6. Artifacts and acceptance checks

Paths are relative to this specification.

| Existing artifact under `private/results/` | Purpose |
|---|---|
| `selected_participants64.csv` | IDs, selected day, stage and outer fold |
| `selected_videos32.csv` | Clips, themes and clip halves |
| `selected_trials.csv` | Candidate trial rows and pair weights |
| `download_manifest_stage1_48.csv`, `download_manifest_all64.csv` | Exact source download plans |

Before release, verify unique trial/source links, group separation, fold-specific target construction, consistent units, target-specific label masks, identical eligible rows across comparisons and complete exclusion/provenance records. Keep restricted recordings and identifying derivatives out of public repositories and notebook outputs.
