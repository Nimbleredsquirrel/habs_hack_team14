"""Validate public notebook syntax, result consistency and coupling test invariants."""
from pathlib import Path
from itertools import permutations, product
import ast
import json
import math
import re

import nbformat
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main():
    notebooks = sorted((ROOT / 'notebooks').glob('*.ipynb'))
    assert len(notebooks) == 5
    for path in notebooks:
        notebook = nbformat.read(path, as_version=4)
        nbformat.validate(notebook)
        for cell in notebook.cells:
            if cell.cell_type == 'code':
                source = '\n'.join(line for line in cell.source.splitlines()
                                   if not line.lstrip().startswith(('%', '!')))
                ast.parse(source, filename=path.name)
                assert not any(o.get('output_type') == 'error' for o in cell.get('outputs', []))
    for link in re.findall(r'\]\(([^)]+)\)', (ROOT / 'README.md').read_text()):
        if '://' not in link and not link.startswith('#'):
            assert (ROOT / link.split('#')[0]).exists(), link
    primary = pd.read_csv(ROOT / 'results/evaluation_metrics.csv')
    assert not primary.duplicated(['regime', 'model']).any()
    candidates = primary[primary.regime.eq('primary') & primary.model.ne('video_mean')]
    assert len(candidates) == 12 and candidates.trials.eq(714).all()
    assert (candidates.conditional_two_way_gain_ci025 <= 0).all()
    assert (candidates.conditional_two_way_gain_ci975 >= 0).all()
    controls = pd.read_csv(ROOT / 'results/null_distributions.csv')
    assert controls.groupby('model').size().eq(100).all()
    by_score = pd.read_csv(ROOT / 'results/complementary_analysis_by_score.csv')
    labels = {'EEG only': 'EEG only', 'heart only': 'Heart only', 'heart+resp': 'Heart + breathing', 'EEG+heart+resp': 'EEG + heart + breathing'}
    controls['model'] = controls.model.replace(labels)
    columns = {'Gain in MAE vs video mean': 'dmae', 'Within-person Spearman ρ': 'rho', 'Gain in within-person MAE': 'dintra'}
    for row in by_score.itertuples():
        null = controls.loc[controls.model.eq(row.model), columns[row.score]].to_numpy()
        assert len(null) == 100
        assert np.isclose(row.null_mean, null.mean())
        assert np.isclose(row.p, (1 + (null >= row.true).sum()) / 101)
    variance = pd.read_csv(ROOT / 'results/rating_variance_components.csv')
    assert variance.converged.all()
    assert np.allclose(variance[['video_share','participant_share','residual_share']].sum(axis=1),1)
    early = variance[variance.scope.eq('cohort2_earliest_eligible') & variance.target.eq('rating_arousal')].iloc[0]
    assert early.trials == 5751 and early.participants == 112 and early.videos == 252
    assert np.allclose([early.video_share,early.participant_share,early.residual_share],[.29903694916125234,.0698759398596205,.6310871109791272],atol=1e-6)
    n = nbformat.read(ROOT / 'notebooks/05_eeg_heart_coupling.ipynb', as_version=4)
    namespace = {'np':np,'pd':pd,'math':math,'permutations':permutations,'product':product,'json':json}
    exec(compile(n.cells[8].source,'coupling definitions','exec'),namespace)
    rng=np.random.default_rng(42)
    z=pd.DataFrame({'person':np.repeat(list('abcde'),12),'protocol':'same','video':np.tile(np.arange(12),5).astype(str)})
    z['eeg']=rng.normal(size=len(z));z['heart']=z.eeg
    result=namespace['person_test'](z)
    assert result['method']=='exact' and result['draws']==120
    assert np.isclose(result['p_greater'],1/120)
    assert np.isclose(result['common_panel_r'],1)
    z['heart']=1
    assert namespace['person_test'](z)['status'].startswith('constant')
    holm=pd.read_csv(ROOT / 'results/eeg_heart_primary_holm.csv')
    assert len(holm)==4 and np.isclose(holm.p_holm.min(),.1)
    print('Passed: five notebooks, links, aggregate metrics, control fractions, REML components and exact viewer-test invariants.')


if __name__ == '__main__':
    main()
