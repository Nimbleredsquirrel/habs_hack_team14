"""Reproduce the cohort-2 descriptive crossed random-intercept analysis.

The 5,751-row sample uses the earliest metadata-eligible session per participant,
not the final 714-trial modelling subset. Only metadata and ratings are fetched.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse
import json
import re
import warnings

import numpy as np
import pandas as pd
import statsmodels.api as sm
from huggingface_hub import HfApi, hf_hub_download

REPO = 'HABSteam/multimodal-eeg-emotion'
REVISION = '3fea05994e17494a4da6b1d50ad7b7e8d4cdb096'


def cohort_sample(work_dir):
    info = HfApi(token=True).dataset_info(REPO, revision=REVISION)
    assert info.sha == REVISION
    files = {f.rfilename for f in info.siblings}
    def fetch(name):
        return Path(hf_hub_download(REPO, name, repo_type='dataset', revision=REVISION,
                                   token=True, local_dir=work_dir / 'source'))
    labels = pd.read_csv(fetch('labels_train.csv'), na_values=['TESTSUBJECT'])
    labels = labels[labels.cohort.eq(2)].dropna(subset=['day']).copy()
    assert not labels.duplicated(['participant_id', 'day', 'start_marker']).any()
    sessions = {}
    for path in sorted(files):
        match = re.fullmatch(r'PREPROCESSED/(P\d+)/\1_day-(\d+)_task-emotion-video_multimodal.bdf', path)
        if match and match[1] in set(labels.participant_id):
            sessions.setdefault(match[1], []).append(int(match[2]))
    def earliest(pid):
        for day in sorted(sessions[pid]):
            base = f'PREPROCESSED/{pid}/{pid}_day-{day}'
            meta = json.loads(fetch(base + '_metadata.json').read_text())
            mapping = json.loads(fetch(base + '_task-emotion-video_multimodal.record_map').read_text())
            specs = [s.get('correction', {}) for stream in mapping['stream_map'].values() for s in stream.values()]
            eyes = [s for s in specs if s.get('RecordType', '').lower() == 'oculometry']
            names = [c['name'] for s in eyes for c in s.get('Channels', [])]
            has_eye = {'gaze_x', 'gaze_y'}.issubset(names) and any('pupildiameter' in n.lower() for n in names)
            if not has_eye:
                continue
            segment = meta['dataset_export']['segments']['emotion-video']
            origin, duration = float(segment['metadata_time_origin_s']), float(segment['duration_s'])
            by_marker = {}
            for index, event in enumerate(meta['events']):
                if event.get('media_file'):
                    by_marker.setdefault(int(event['marker_id']), []).append((index, event))
            accepted = []
            for row in labels[labels.participant_id.eq(pid) & labels.day.eq(day)].to_dict('records'):
                matches = by_marker.get(int(row['start_marker']), [])
                if len(matches) != 1:
                    continue
                index, event = matches[0]
                onset = float(event['onset_s']) - origin
                length = float(event['duration_s'])
                video = str(event['media_file']).replace('\\', '/').split('/')[-1]
                if video != row['video'] or not (-.002 <= onset and length > 0 and onset + length <= duration + .002):
                    continue
                row['event_index'] = index
                accepted.append(row)
            if len(accepted) >= 20:
                return accepted
        return []
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = [row for group in pool.map(earliest, sorted(sessions)) for row in group]
    frame = pd.DataFrame(rows)
    assert len(frame) == 5751 and frame.participant_id.nunique() == 112
    assert frame.groupby('participant_id').day.nunique().eq(1).all()
    return frame


def fit_components(frame, scope, target):
    frame = frame.dropna(subset=[target]).copy()
    with warnings.catch_warnings(record=True) as caught:
        model = sm.MixedLM.from_formula(
            f'{target} ~ 1', groups=np.ones(len(frame)), re_formula='0',
            vc_formula={'participant': '0+C(participant_id)', 'video': '0+C(video)'},
            data=frame, use_sparse=True)
        fit = model.fit(reml=True, method='lbfgs', maxiter=150, disp=False)
        optimizer = 'lbfgs'
        if not fit.converged:
            fit = model.fit(reml=True, method='powell', start_params=fit.params, maxiter=300, disp=False)
            optimizer = 'powell_retry'
    assert fit.converged, (scope, target, 'Both optimizers failed; do not report variance shares.')
    variances = dict(zip(model.exog_vc.names, map(float, fit.vcomp)))
    variances['residual'] = float(fit.scale)
    total = sum(variances.values())
    return {'scope': scope, 'target': target, 'trials': len(frame),
            'participants': frame.participant_id.nunique(), 'videos': frame.video.nunique(),
            'converged': bool(fit.converged), 'optimizer': optimizer,
            **{name + '_variance': value for name, value in variances.items()},
            **{name + '_share': value / total for name, value in variances.items()},
            'warnings': ' | '.join(str(w.message) for w in caught)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--work-dir', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--final-trials', type=Path)
    parser.add_argument('--candidate-trials', type=Path)
    args = parser.parse_args()
    samples = [('cohort2_earliest_eligible', cohort_sample(args.work_dir))]
    if args.candidate_trials:
        samples.append(('selected64_before_qc', pd.read_parquet(args.candidate_trials)))
    if args.final_trials:
        samples.append(('final_joint_quality', pd.read_parquet(args.final_trials)))
    rows = [fit_components(frame, scope, target) for scope, frame in samples
            for target in ['rating_arousal', 'rating_valence']]
    args.output.parent.mkdir(exist_ok=True, parents=True)
    pd.DataFrame(rows).to_csv(args.output, index=False)
    print(pd.DataFrame(rows).to_string(index=False))


if __name__ == '__main__':
    main()
