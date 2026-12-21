import unittest
from lab import DOCS, tokens
from test_heldout import load


class EvidenceSplitTests(unittest.TestCase):
    def test_split(self):
        old = [r for name in ('cases', 'challenge', 'heldout', 'fresh', 'scope')
               for r in load(name + '.tsv')]
        rows = load('evidence.tsv')
        questions = {tuple(tokens(r['question'])) for r in rows}
        self.assertEqual(len(rows), 30)
        self.assertEqual(len(questions), 30)
        self.assertTrue(questions.isdisjoint(tuple(tokens(r['question'])) for r in old))
        self.assertEqual(sum(r['doc'] == '-' for r in rows), 10)
        for row in rows:
            if row['doc'] == '-':
                self.assertEqual((row['field'], row['expected']), ('-', '-'))
            else:
                self.assertEqual(DOCS[row['doc']][1][row['field']], row['expected'])
