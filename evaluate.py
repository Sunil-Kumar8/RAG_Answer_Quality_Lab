import csv
import v3
import v4
import v5
from lab import baseline_generate, bm25, ROOT, DOCS, generate, retrieve


def supported(answer, context):
    subject, field, value, source = answer
    return (source in context and DOCS[source][0] == subject
            and DOCS[source][1].get(field) == value)


def run(dataset, retrieve, generate, output):
    with (ROOT / dataset).open() as stream:
        cases = list(csv.DictReader(stream, delimiter='\t'))
    rows = []
    for case in cases:
        gold = case['doc']
        context = retrieve(case['question'])[:3]
        answer = generate(case['question'], context)
        known = gold != '-'
        exact = bool(answer and known and answer[:3] == (
            DOCS[gold][0], case['field'], case['expected']))
        rows.append(dict(**case, retrieved=', '.join(context),
                         prediction=' | '.join(answer) if answer else 'abstain',
                         hit1=context[:1] == [gold] if known else None,
                         hit3=gold in context if known else None,
                         faithful=supported(answer, context) if answer else None,
                         correct=exact if known else None,
                         coverage=bool(answer) if known else None,
                         rejected=None if known else answer is None))
    with (ROOT / output).open('w', newline='') as stream:
        writer = csv.DictWriter(stream, rows[0], delimiter='\t', lineterminator='\n')
        writer.writeheader()
        writer.writerows({k: "N/A" if v is None else v for k, v in row.items()} for row in rows)
    return rows


def score(rows, key):
    values = [row[key] for row in rows if row[key] is not None]
    if not values:
        return 'N/A', None
    rate = 100 * sum(values) / len(values)
    return f'{sum(values)}/{len(values)} ({rate:.1f}%)', rate


def evaluate():
    versions = [(bm25, baseline_generate), (retrieve, generate), (v3.retrieve, v3.generate)]
    versions.extend([(v4.retrieve, v4.generate), (v5.retrieve, v5.generate)])
    table = ['# Answer quality across five versions', '',
             'Faithfulness counts emitted answers. Coverage counts answerable questions receiving an answer.', '']
    for dataset, count, title, analysis in [
            ('evidence', 5, '30 new questions including 10 unsupported requests', 'EVIDENCE'),
            ('scope', 4, 'Historical V1–V4 evaluation (used for V5 development)', 'SCOPE'),
            ('fresh', 3, 'Historical V1–V3 evaluation (used for V4 development)', 'FRESH')]:
        runs = [run(dataset + '.tsv', rank, answer, f'{dataset}-v{i}.tsv')
                for i, (rank, answer) in enumerate(versions[:count], 1)]
        links = [f'[V{i}]({dataset}-v{i}.tsv)' for i in range(1, count + 1)]
        headers = ['Metric', 'V1 baseline', 'V2 strict', 'V3', 'V4', 'V5'][:count + 1]
        table.extend(['## ' + title, '',
                      ' · '.join([f'[Questions]({dataset}.tsv)', *links, f'[Analysis]({analysis}.md)']),
                      '', '| ' + ' | '.join(headers) + ' |', '|---|' + '---:|' * count])
        for key, label in [('hit1', 'Hit@1'), ('hit3', 'Hit@3'), ('faithful', 'Faithfulness'),
                           ('correct', 'Exact answer'), ('rejected', 'Correct rejection'),
                           ('coverage', 'Coverage')]:
            table.append('| ' + label + ' | ' + ' | '.join(score(rows, key)[0] for rows in runs) + ' |')
        table.append('')
    table.extend(['', '## Historical V1 and V2 comparisons', '',
             'All three older sets informed V3 development.', '',
             'Both versions use the same guides and scoring rules. Changes are in percentage points.',
             '', 'Faithfulness counts emitted answers. Coverage counts answerable questions that received an answer.'])
    for dataset, title, prefix in [('heldout.tsv', '30 held-out questions (no tuning)', 'heldout-'),
                                   ('cases.tsv', 'Original 36 cases (used for tuning)', ''),
                                   ('challenge.tsv', '12 additional stress cases (used for tuning)', 'stress-')]:
        before = run(dataset, bm25, baseline_generate, prefix + 'baseline.tsv')
        after = run(dataset, retrieve, generate, prefix + 'trace.tsv')
        table.extend(['', '## ' + title, '',
                      f'[Before]({prefix}baseline.tsv) · [After]({prefix}trace.tsv)', '',
                      '| Metric | Before | After | Change (pp) |', '|---|---:|---:|---:|'])
        for key, label in [('hit1', 'Hit@1'), ('hit3', 'Hit@3'), ('faithful', 'Faithfulness'),
                           ('correct', 'Exact answer'), ('rejected', 'Correct rejection'),
                           ('coverage', 'Coverage')]:
            old, a = score(before, key)
            new, b = score(after, key)
            delta = f'{b-a:+.1f}' if None not in (a, b) else 'N/A'
            table.append(f'| {label} | {old} | {new} | {delta} |')
    report = '\n'.join(table) + '\n'
    (ROOT / 'results.md').write_text(report)
    print(report)


if __name__ == '__main__':
    evaluate()
