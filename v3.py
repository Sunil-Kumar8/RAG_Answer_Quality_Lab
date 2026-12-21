"""Catalog-aware retrieval with separate item and request resolution."""
import argparse
import re
from lab import DOCS, bm25, resolve, tokens

SYNONYMS = {
    'usb microphone': 'usb mic|computer microphone',
    'audio recorder': 'voice recorder|sound recorder',
    'mobile hotspot': 'wi fi hotspot|portable wi fi device|pocket wifi',
    'garden tools': 'gardening (?:implements|tools|equipment)|garden implements',
    'birding kit': 'bird watching kit|birdwatching kit',
    'projector screen': 'projection screen|screen (?:that )?(?:pairs|goes) with (?:the |a )?projector',
    'laptop': 'portable computer|notebook',
    'video camera': 'camcorder',
    'phone charger': 'mobile charger|cell phone charger',
    'board game': 'tabletop game',
}
TITLES = {name.lower(): key for key, (name, _) in DOCS.items()}
TITLE = re.compile(r'\b(?:' + '|'.join(sorted(TITLES, key=len, reverse=True)) + r')\b')
PARTS = re.compile(r'^(?:case|cover|bag|manual|screen protector|cable|adapter|strings?|'
                   r'bench|battery|lens|strap|replacement|mount|box|parts?|sleeve)\b')


def identify(question):
    q = ' '.join(tokens(question))
    q = re.split(r'\b(?:instead of|rather than|without|but not)\b', q)[0].strip()
    q = q.replace('notebook computer', 'laptop').replace('notebook pc', 'laptop')
    for title, aliases in SYNONYMS.items():
        q = re.sub(r'\b(?:' + aliases + r')\b', title, q)
    q, resolved = resolve(q)
    matches = list(TITLE.finditer(q))
    if matches:
        if len({m.group() for m in matches}) != 1:
            return q, None
        if any(PARTS.match(q[m.end():].strip()) for m in matches):
            return q, None
        return q, TITLES[matches[0].group()]
    if resolved:
        return q, resolved
    # Allow separated modifiers only when every title word is present.
    words = set(tokens(q))
    hits = [key for title, key in TITLES.items() if set(title.split()) <= words]
    return q, hits[0] if len(hits) == 1 else None


def retrieve(question):
    query, item = identify(question)
    ranking = bm25(query)
    if item in ranking:
        ranking.remove(item)
        ranking.insert(0, item)
    return ranking


def request_field(question):
    q = ' '.join(tokens(question))
    if re.search(r'\b(?:extend\w*|extension\w*|renew\w*|fees?|fine|cost|price|deposit|'
                 r'late|overdue|replacement|reserve|availability|available|opening|'
                 r'where (?:.* )?(?:return|drop off)|after hours)\b', q):
        return None
    patterns = {
        'Loan period': r'how long|duration|period|how many (?:days|hours)|keep|due back|'
                       r'when (?:must|should|do) .*return|time limit|length of (?:the )?loan',
        'Pickup location': r'where|collect|pick ?up|which (?:desk|counter|room|office)|'
                           r'what (?:desk|location|counter)|collection point',
        'Includes': r'includes?|included|comes? with|accessories|contains?|supplied|'
                    r'packed|bundled|provided|accompanies|in the box',
    }
    fields = [f for f, pattern in patterns.items() if re.search(r'\b(?:' + pattern + r')\b', q)]
    return fields[0] if len(fields) == 1 else None


def generate(question, context):
    _, item = identify(question)
    field = request_field(question)
    if not field or not item or item not in context:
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
