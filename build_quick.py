"""Cache verified V5 answers so the guided view needs no runtime download."""
import json
import v5
from lab import DOCS, ROOT


def build():
    prompts = {
        'Loan period': 'How long can I keep the {}?',
        'Pickup location': 'Where can I collect the {}?',
        'Includes': 'What comes with the {}?',
    }
    items = {}
    for key, (title, facts) in sorted(DOCS.items()):
        values = []
        for field, template in prompts.items():
            q = template.format(title.lower())
            answer = v5.generate(q, v5.retrieve(q)[:3])
            if answer != (title, field, facts[field], key):
                raise ValueError((q, answer))
            values.append(answer[2])
        items[key] = [title, *values]
    return 'const catalog = ' + json.dumps(items, indent=2) + ';\n'


if __name__ == '__main__':
    (ROOT / 'catalog.js').write_text(build())
