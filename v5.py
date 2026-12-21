"""Catalog inflection and evidence checks for locations and accessories."""
import argparse
import re

import v3
import v4
from lab import DOCS, tokens


def plural(word):
    if word.endswith('y') and word[-2] not in 'aeiou':
        return word[:-1] + 'ies'
    return word + ('es' if word.endswith(('s', 'x', 'sh', 'ch')) else 's')


# Only map inflections of known catalog terms. Preserve titles like Garden tools.
TERMS = {w for title in v3.TITLES for w in tokens(title)}
FORMS = {plural(w): w for w in TERMS if not w.endswith('s')}
FORMS.update({'mics': 'mic', 'camcorders': 'camcorder', 'notebooks': 'notebook'})


def normalize(question):
    return ' '.join(FORMS.get(w, w) for w in tokens(question))


def retrieve(question):
    return v4.retrieve(normalize(question))


PICKUP = re.compile(
    r'\b(?:pick ?up|collect(?:ion)?|borrow|check ?out|obtain|issued?|handed (?:out|over)|'
    r'get|find|desk|counter|office|loaned|lending|distributed|fetch)\b')
PHYSICAL = re.compile(
    r'\b(?:serial|barcode|label|printed|engraved|sticker|button|socket|port|switch|'
    r'compartment|manual|settings|model number|instructions|on (?:the |a |my )?\w+ (?:is|can i find)|located on)\b')


def accessory_supported(query, evidence):
    """A requested list and confirmation of a named accessory need different checks."""
    if re.search(r'\b(?:what|which)\b', query):
        return True
    if not re.match(r'^(?:does|do|is|are|can|will|would|has|have)\b', query):
        return True
    # For yes/no questions, require positive evidence for the requested object.
    match = re.search(r'\b(?:includes?|comes? with|ships? with|bundled with) (.+)$', query)
    if match:
        target = match.group(1)
    else:
        match = re.match(r'^(?:is|are) (.+?) (?:included|provided|supplied|bundled)\b', query)
        if not match:
            return False
        target = match.group(1)
    if re.fullmatch(r'(?:any )?(?:accessories|extras)(?: for .*)?', target):
        return True
    target = re.sub(r'^(?:a|an|the|any) ', '', target)
    words = ' '.join(tokens(evidence))
    return bool(target) and f' {target} ' in f' {words} '


def generate(question, context):
    query = normalize(question)
    query = re.sub(r'\b(?:fetch|collection location|collection desk)\b', 'pick up', query)
    query = re.sub(r'\b(?:ships with|come bundled with)\b', 'comes with', query)
    answer = v4.generate(query, context)
    if not answer:
        return None
    _, field, value, _ = answer
    if field == 'Pickup location':
        if PHYSICAL.search(query) or not PICKUP.search(query):
            return None
    if field == 'Includes' and not accessory_supported(query, value):
        return None
    return answer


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
