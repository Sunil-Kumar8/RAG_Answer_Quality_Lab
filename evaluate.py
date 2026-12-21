"""Reproduce the published comparisons or inspect the latest model's mistakes."""
import argparse
import csv

import v3
import v4
import v5
from lab import DOCS, ROOT, baseline_generate, bm25, generate, retrieve

PIPELINES = [
    (bm25, baseline_generate),
    (retrieve, generate),
    (v3.retrieve, v3.generate),
    (v4.retrieve, v4.generate),
    (v5.retrieve, v5.generate),
]
METRICS = {
    'hit1': 'Hit@1',
    'hit3': 'Hit@3',
    'faithful': 'Faithfulness',
    'correct': 'Exact answer',
    'rejected': 'Correct rejection',
    'coverage': 'Coverage',
}


def supported(answer, context):
    subject, field, value, source = answer
    if source not in context or source not in DOCS:
        return False
    title, facts = DOCS[source]
    return subject == title and field in facts and facts[field] == value


def grade(case, context, answer):
    """None excludes a case from a metric's denominator. False counts as a miss."""
    doc = case['doc']
    known = doc != '-'
    expected = (DOCS[doc][0], case['field'], case['expected']) if known else None
    return {
        **case,
        'retrieved': ', '.join(context),
        'prediction': ' | '.join(answer) if answer else 'abstain',
        'hit1': doc in context[:1] if known else None,
        'hit3': doc in context[:3] if known else None,
        'faithful': supported(answer, context) if answer else None,
        'correct': bool(answer and answer[:3] == expected) if known else None,
        'coverage': bool(answer) if known else None,
        'rejected': None if known else answer is None,
    }


def predict(dataset, rank, answer):
    with (ROOT / dataset).open() as stream:
        for case in csv.DictReader(stream, delimiter='\t'):
            question = case['question']
            context = rank(question)[:3]
            yield grade(case, context, answer(question, context))


def run(dataset, rank, answer, output):
    rows = list(predict(dataset, rank, answer))
    with (ROOT / output).open('w', newline='') as stream:
        writer = csv.DictWriter(stream, rows[0], delimiter='\t', lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k: 'N/A' if v is None else v for k, v in row.items()})
    return rows


def score(rows, key):
    values = [row[key] for row in rows if row[key] is not None]
    if not values:
        return 'N/A', None
    hits = sum(values)
    rate = 100 * hits / len(values)
    return f'{hits}/{len(values)} ({rate:.1f}%)', rate


def comparison(dataset, count, title):
    runs = []
    links = [f'[Questions]({dataset}.tsv)']
    for i, (rank, answer) in enumerate(PIPELINES[:count], 1):
        output = f'{dataset}-v{i}.tsv'
        runs.append(run(dataset + '.tsv', rank, answer, output))
        links.append(f'[V{i}]({output})')
    links.append(f'[Analysis]({dataset.upper()}.md)')

    headers = ['Metric', 'V1 baseline', 'V2 strict', 'V3', 'V4', 'V5'][:count + 1]
    yield '## ' + title
    yield ''
    yield ' · '.join(links)
    yield ''
    yield '| ' + ' | '.join(headers) + ' |'
    yield '|---|' + '---:|' * count
    for key, label in METRICS.items():
        cells = [score(rows, key)[0] for rows in runs]
        yield '| ' + ' | '.join([label, *cells]) + ' |'
    yield ''


def original_comparison(dataset, title, prefix):
    # The first two releases also reported percentage-point changes.
    before = run(dataset, *PIPELINES[0], prefix + 'baseline.tsv')
    after = run(dataset, *PIPELINES[1], prefix + 'trace.tsv')
    yield ''
    yield '## ' + title
    yield ''
    yield f'[Before]({prefix}baseline.tsv) · [After]({prefix}trace.tsv)'
    yield ''
    yield '| Metric | Before | After | Change (pp) |'
    yield '|---|---:|---:|---:|'
    for key, label in METRICS.items():
        old, a = score(before, key)
        new, b = score(after, key)
        delta = f'{b-a:+.1f}' if None not in (a, b) else 'N/A'
        yield f'| {label} | {old} | {new} | {delta} |'


def evaluate():
    note = 'Faithfulness counts emitted answers. Coverage counts answerable questions receiving an answer.'
    table = ['# Answer quality across five versions', '', note, '']
    table.extend(comparison('evidence', 5, '30 new questions including 10 unsupported requests'))
    table.extend(comparison('scope', 4, 'Historical V1–V4 evaluation (used for V5 development)'))
    table.extend(comparison('fresh', 3, 'Historical V1–V3 evaluation (used for V4 development)'))
    table.extend([
        '', '## Historical V1 and V2 comparisons', '',
        'All three older sets informed V3 development.', '',
        'Both versions use the same guides and scoring rules. Changes are in percentage points.',
        '', 'Faithfulness counts emitted answers. Coverage counts answerable questions that received an answer.',
    ])
    table.extend(original_comparison('heldout.tsv', '30 held-out questions (no tuning)', 'heldout-'))
    table.extend(original_comparison('cases.tsv', 'Original 36 cases (used for tuning)', ''))
    table.extend(original_comparison('challenge.tsv', '12 additional stress cases (used for tuning)', 'stress-'))
    report = '\n'.join(table) + '\n'
    (ROOT / 'results.md').write_text(report)
    print(report)


def show_errors():
    for number, row in enumerate(predict('evidence.tsv', v5.retrieve, v5.generate), 1):
        if False not in (row['correct'], row['rejected'], row['faithful']):
            continue
        expected = 'abstain' if row['doc'] == '-' else row['expected']
        print(f"Q{number}  {row['question']}")
        print(f"  Retrieved  {row['retrieved'] or 'nothing'}")
        print(f"  Expected   {expected}")
        print(f"  Predicted  {row['prediction']}\n")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--errors', action='store_true', help='Show V5 failures without writing files')
    if parser.parse_args().errors:
        show_errors()
    else:
        evaluate()
