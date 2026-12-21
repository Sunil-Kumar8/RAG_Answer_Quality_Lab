"""Local BM25 retrieval and single-fact template generation."""
import argparse
import math
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOCS = {}
for path in sorted((ROOT / 'docs').glob('*.md')):
    title, *lines = path.read_text().strip().split('\n\n')
    DOCS[path.stem] = (title[2:], dict(line.split(': ', 1) for line in lines))


def tokens(text):
    return re.findall('[a-z0-9]+', text.lower())


INDEX = {key: Counter(tokens(name + ' ' + ' '.join(fields.values())))
         for key, (name, fields) in DOCS.items()}
AVG = sum(sum(doc.values()) for doc in INDEX.values()) / len(INDEX)


def bm25(question):
    scores = Counter()
    for word in sorted(set(tokens(question)) - {'a', 'an', 'the', 'at', 'to', 'of'}):
        df = sum(word in doc for doc in INDEX.values())
        idf = math.log(1 + (len(INDEX) - df + .5) / (df + .5))
        for key, doc in INDEX.items():
            if word in doc:
                norm = .25 + .75 * sum(doc.values()) / AVG
                scores[key] += idf * 2.2 * doc[word] / (doc[word] + 1.2 * norm)
    return sorted(scores, key=lambda key: (-scores[key], key))


def intent(question):
    q = ' '.join(tokens(question))
    intents = {'Loan period': r'long|duration|period|days|hours|keep',
               'Pickup location': r'where|collect|pickup|pick up',
               'Includes': r'includes?|included|comes with|accessories|contain'}
    return next((f for f, pat in intents.items() if re.search(r'\b(' + pat + r')\b', q)), None)



def baseline_generate(question, context):
    q = ' '.join(tokens(question))
    field = intent(question)
    if not field or not context:
        return None
    names = [name for name, _ in DOCS.values() if f' {name.lower()} ' in f' {q} ']
    source = context[0]
    subject = max(names, key=len) if names else DOCS[source][0]
    return subject, field, DOCS[source][1][field], source


# Normalize catalog terminology before matching, never evaluation labels.
ALIASES = {
    'laptop': ('notebook computer', 'notebook pc'),
    'mobile hotspot': ('portable wifi device', 'wifi hotspot', 'wireless hotspot', 'portable hotspot'),
    'drawing tablet': ('graphics tablet', 'tablet for drawing', 'tablet for sketching', 'pen tablet'),
}
BOUNDARIES = set('with for from at in on to is are comes include includes due and or pickup duration loan accessories'.split())


def resolve(question):
    """Return canonical query and a single unambiguous catalog ID, if any."""
    q = ' '.join(tokens(question))
    for title, aliases in ALIASES.items():
        for alias in aliases:
            q = re.sub(r'\b' + alias + r'\b', title, q)
    # Recognize reversed compound titles, e.g. "stand for my laptop".
    titles = {name.lower(): key for key, (name, _) in DOCS.items()}
    for title in titles:
        parts = title.split()
        if len(parts) == 2:
            pattern = rf'\b{parts[1]} for (?:my |the |a |an )?{parts[0]}\b'
            q = re.sub(pattern, title, q)
    pattern = r'\b(?:' + '|'.join(sorted(titles, key=len, reverse=True)) + r')\b'
    matches = list(re.finditer(pattern, q))
    if len(matches) == 1:
        match = matches[0]
        tail = q[match.end():].split()
        # A trailing noun may name a different item such as a guitar case.
        if not tail or tail[0] in BOUNDARIES:
            return q, titles[match.group()]
    elif not matches and ' with ' in q:
        accessory = q.split(' with ', 1)[1]
        hits = [key for key, (_, fields) in DOCS.items()
                if fields['Includes'].lower() == accessory]
        if len(hits) == 1:
            return q, hits[0]
    return q, None


def retrieve(question):
    query, item = resolve(question)
    ranked = bm25(query)
    if item in ranked:
        ranked.remove(item)
        ranked.insert(0, item)
    return ranked


def generate(question, context):
    query, item = resolve(question)
    if item is None or item not in context:
        return None
    query = re.sub(r'\b(due back|must i return)\b', 'loan period', query)
    # Reuse the original intent rules but bind every claim to one passage.
    field = intent(query)
    if field is None:
        return None
    name, fields = DOCS[item]
    return name, field, fields[field], item


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('question')
    question = parser.parse_args().question
    answer = generate(question, retrieve(question)[:3])
    if answer:
        name, field, value, source = answer
        print(f'{name} — {field.lower()}: {value}. [docs/{source}.md]')
    else:
        print('Insufficient evidence or unsupported question.')
