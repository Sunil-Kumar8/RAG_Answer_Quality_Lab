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


def retrieve(question):
    scores = Counter()
    for word in sorted(set(tokens(question)) - {'a', 'an', 'the', 'at', 'to', 'of'}):
        df = sum(word in doc for doc in INDEX.values())
        idf = math.log(1 + (len(INDEX) - df + .5) / (df + .5))
        for key, doc in INDEX.items():
            if word in doc:
                norm = .25 + .75 * sum(doc.values()) / AVG
                scores[key] += idf * 2.2 * doc[word] / (doc[word] + 1.2 * norm)
    return sorted(scores, key=lambda key: (-scores[key], key))


def generate(question, context):
    q = ' '.join(tokens(question))
    intents = {'Loan period': r'long|duration|period|days|hours|keep',
               'Pickup location': r'where|collect|pickup|pick up',
               'Includes': r'includes?|included|comes with|accessories|contain'}
    field = next((f for f, pat in intents.items() if re.search(r'\b(' + pat + r')\b', q)), None)
    if not field or not context:
        return None
    names = [name for name, _ in DOCS.values() if f' {name.lower()} ' in f' {q} ']
    source = context[0]
    subject = max(names, key=len) if names else DOCS[source][0]
    return subject, field, DOCS[source][1][field], source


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
