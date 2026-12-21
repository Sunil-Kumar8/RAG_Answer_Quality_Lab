"""Scope checks for the three supported library questions."""
import argparse
import re

import v3
from lab import DOCS, tokens


def normalize(question):
    query = ' '.join(tokens(question))
    # Resolve explicit exclusions before matching overlapping catalog titles.
    query = re.split(r'\bnot (?:the |a |an )?', query, maxsplit=1)[0].strip()
    return re.sub(r'\btablet for digital art\b', 'drawing tablet', query)


def retrieve(question):
    return v3.retrieve(normalize(question))


def request_field(question):
    q = ' '.join(tokens(question))
    # Keep the full request for scope checks, including excluded clauses.
    if re.search(r'\b(?:buy|purchase|sell|sold|order|shop|pay|rent to own|book|'
                 r'reservation\w*|wait\w*|queue|hold list|in stock|stocked|'
                 r'eligible|eligibility|insurance|warranty|damage\w*|lost|'
                 r'clos(?:e|es|ing)|open|business hours|what time|when can i pick up)\b', q):
        return None
    # Map alternate expressions to existing intents without bypassing V3 policy checks.
    q = re.sub(r'\btake out\b', 'borrow', q)
    q = re.sub(r'\b(?:maximum checkout time|borrowing limit|checkout limit|'
               r'loan length|how many weeks|how much time)\b', 'loan period', q)
    q = re.sub(r'\b(?:supply alongside|comes along with|extras|ships with)\b', 'includes', q)
    field = v3.request_field(q)
    if field == 'Loan period':
        # Duration can refer to a process or a device specification.
        if re.search(r'\b(?:charge|charging|recharge|battery life|lasts?|run time|runtime|'
                     r'take|takes|set up|setup|assemble|assembly|process|delivery|'
                     r'record|recording time|play time|cable length|in (?:cm|meters|feet))\b', q):
            return None
    if field == 'Pickup location' and not re.search(r'\b(?:collect|pick ?up|borrow)\b', q):
        if re.search(r'\b(?:use|install|download|register|fix|store|plug|connect|'
                     r'print|learn|practice|service|donate|drop off|return|'
                     r'get .* repaired|instructions|training|classes|tutorials?)\b', q):
            return None
    return field


def generate(question, context):
    field = request_field(question)
    if not field:
        return None
    _, item = v3.identify(normalize(question))
    if not item or item not in context:
        return None
    title, fields = DOCS[item]
    return title, field, fields[field], item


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
