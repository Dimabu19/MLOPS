#!/usr/bin/env python3
"""Execute completed student copies and verify the monitoring evidence boundaries."""
import hashlib
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SOLUTIONS = {
    'lab1/starter.py': {
        'error_rate = None': 'error_rate = 100 * error_count / request_count',
        'spam_rate = None': 'spam_rate = 100 * spam_count / prediction_count',
    },
    'lab3/exercise.py': {
        'current_share = None': 'current_share = 100 * current["has_url"].eq("yes").mean()',
        'change_pp = None': 'change_pp = current_share - reference_share',
    },
    'lab4/investigate.py': {
        'change_pp = None': 'change_pp = current_share - reference_share',
        'same_length_distribution = None': 'same_length_distribution = reference_lengths.equals(current_lengths)',
        'alert = None': 'alert = change_pp >= threshold_pp',
    },
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def execute(script, *arguments):
    result = subprocess.run([sys.executable, str(script), *arguments], cwd='/tmp',
                            text=True, capture_output=True, timeout=90)
    assert result.returncode == 0, (script, result.stdout, result.stderr)
    return result.stdout


def main():
    originals = {relative: digest(ROOT/'labs'/relative) for relative in SOLUTIONS}
    evidence = {'status': 'PASS', 'python': sys.version.split()[0], 'checks': []}
    with tempfile.TemporaryDirectory(prefix='session7-technical-') as directory:
        labs = Path(directory)
        for number in (1,3,4):
            shutil.copytree(ROOT/f'labs/lab{number}', labs/f'lab{number}',
                            ignore=shutil.ignore_patterns('__pycache__','output','.venv'))
        for relative, replacements in SOLUTIONS.items():
            path = labs/relative
            # The uncompleted script must execute and identify missing work.
            assert 'TODO' in execute(path)
            source = path.read_text()
            for old, new in replacements.items():
                assert source.count(old) == 1, (relative, old)
                source = source.replace(old, new)
            path.write_text(source)
        ns = runpy.run_path(str(labs/'lab1/starter.py'))
        rows = ns['read_rows']('metadata.csv')
        assert len(rows) == 6 and 'synthetic_sms' not in rows[0] and 'true_label' not in rows[0]
        summary = ns['summarize'](rows)
        assert summary['HTTP errors (%)'] == 0 and summary['Predicted spam (%)'] == 50
        assert summary['Mean latency (ms)'] == 55
        actual = ns['evaluate'](rows, ns['read_rows']('labels.csv'))
        assert [actual[key] for key in ('TP','FP','FN','TN')] == [2,1,1,2]
        assert abs(actual['Spam precision (%)']-200/3) < 1e-9
        assert abs(actual['Spam recall (%)']-200/3) < 1e-9
        assert ns['evaluate'](rows, [])['Spam recall (%)'] is None
        # The SAME log can have a different quality result under different true labels.
        matching_truth = [{'record_id': row['record_id'], 'true_label': row['predicted_label']} for row in rows]
        assert ns['evaluate'](rows, matching_truth)['Spam precision (%)'] == 100
        assert '66.7' in execute(labs/'lab1/starter.py', '--with-labels')
        evidence['checks'].append('Lab 1: completed rates, body-free log, label join, zero denominator and unchanged predictions with different truth')
        sys.path.insert(0, str(labs/'lab3'))
        ns = runpy.run_path(str(labs/'lab3/exercise.py'))
        reference = ns['load_features'](labs/'lab3/data/reference_sms.csv')
        current = ns['load_features'](labs/'lab3/data/current_sms.csv')
        comparison = ns['compare_url_share'](reference,current)
        assert comparison == {'reference_url_pct':20., 'current_url_pct':80., 'change_pp':60.}
        # Generate a baseline in the temporary student copy, then preserve it through the experiment.
        execute(labs/'lab3/run_report.py')
        baseline = digest(labs/'lab3/output/monitoring_report.html')
        inputs = {p.name:digest(p) for p in (labs/'lab3/data').glob('*.csv')}
        execute(labs/'lab3/exercise.py','--experiment')
        experiment = json.loads((labs/'lab3/output/experiment/feature_summary.json').read_text())
        assert 'FEATURE-ONLY EXPERIMENT' in experiment['context_note']
        assert experiment['current']['url_like_percentage'] == 0
        assert experiment['current']['average_length'] == 109
        assert experiment['reference']['url_like_percentage'] == 20
        assert digest(labs/'lab3/output/monitoring_report.html') == baseline
        assert inputs == {p.name:digest(p) for p in (labs/'lab3/data').glob('*.csv')}
        evidence['checks'].append('Lab 3: completed comparison, executed feature experiment, unchanged length, baseline and source CSVs preserved')
        ns = runpy.run_path(str(labs/'lab4/investigate.py'))
        reference = ns['load_features'](labs/'lab4/data/reference_sms.csv')
        current = ns['load_features'](labs/'lab4/data/current_sms.csv')
        low = ns['investigate'](reference,current,60)
        high = ns['investigate'](reference,current,70)
        assert low['change_pp'] == 60 and low['same_length_distribution']
        assert low['alert'] and not high['alert']
        # Same mean can hide a different distribution; this check must look beyond means.
        changed = current.copy()
        changed.loc[0,'message_length'] += 1
        changed.loc[1,'message_length'] -= 1
        assert changed.message_length.mean() == current.message_length.mean()
        assert not ns['investigate'](reference,changed,60)['same_length_distribution']
        for threshold, expected in [('60',True),('70',False)]:
            execute(labs/'lab4/investigate.py','--threshold-pp',threshold)
            actual = json.loads((labs/'lab4/output/investigation.json').read_text())
            assert actual['alert'] is expected
        evidence['checks'].append('Lab 4: full distributions, equal-mean counterexample, inclusive threshold boundary and both CLI outputs')
    assert originals == {relative:digest(ROOT/'labs'/relative) for relative in SOLUTIONS}
    evidence['checks'].append('Distributed TODO sources preserved; scripts execute outside the lab working directory')
    evidence['source_sha256'] = originals
    output = ROOT/'output/qa/labs/technical-exercises.json'
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(evidence,indent=2)+'\n')
    print('PASS: completed technical exercises in Labs 1, 3 and 4; isolated experiment and evidence boundaries.')
    print('Lab 2 has its separate executed check: scripts/check_lab2.py.')


if __name__ == '__main__':
    main()
