import csv
from lab import ROOT, DOCS, generate, retrieve


def supported(answer, context):
    subject, field, value, source = answer
    return (source in context and DOCS[source][0] == subject
            and DOCS[source][1].get(field) == value)


def evaluate():
    with (ROOT / 'cases.tsv').open() as stream:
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
                         rejected=None if known else answer is None))
    with (ROOT / 'trace.tsv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, rows[0], delimiter='\t', lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    table = ['| Metric | Count | Rate |', '|---|---:|---:|']
    for key, label in [('hit1', 'Hit@1'), ('hit3', 'Hit@3'), ('faithful', 'Faithfulness'),
                       ('correct', 'Exact answer'), ('rejected', 'Correct rejection')]:
        scores = [row[key] for row in rows if row[key] is not None]
        rate = f'{sum(scores)/len(scores):.1%}' if scores else 'N/A'
        table.append(f'| {label} | {sum(scores)}/{len(scores)} | {rate} |')
    report = '\n'.join(table) + '\n'
    (ROOT / 'results.md').write_text(report)
    print(report)


if __name__ == '__main__':
    evaluate()
