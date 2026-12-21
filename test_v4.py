import unittest

import v4
from evaluate import supported
from test_heldout import load


class ScopeTests(unittest.TestCase):
    def test_development_cases(self):
        for filename in ('cases.tsv', 'challenge.tsv', 'heldout.tsv', 'fresh.tsv'):
            for row in load(filename):
                q = row['question']
                with self.subTest(question=q):
                    context = v4.retrieve(q)[:3]
                    answer = v4.generate(q, context)
                    if row['doc'] == '-':
                        self.assertIsNone(answer)
                    else:
                        self.assertIsNotNone(answer)
                        self.assertTrue(supported(answer, context))
                        self.assertEqual(answer[1:], (row['field'], row['expected'], row['doc']))

    def test_missing_source(self):
        self.assertIsNone(v4.generate('How long can I keep a puzzle?', ['board-game']))

    def test_scope(self):
        self.assertIsNone(v4.request_field('Where can I practice guitar?'))
        self.assertEqual(v4.request_field('Where can I borrow a guitar for practice?'),
                         'Pickup location')
