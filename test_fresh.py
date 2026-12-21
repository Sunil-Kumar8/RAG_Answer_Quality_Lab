import unittest
from lab import DOCS, tokens
from test_heldout import load


class FreshSplitTests(unittest.TestCase):
    def test_fresh(self):
        old = load('cases.tsv') + load('challenge.tsv') + load('heldout.tsv')
        fresh = load('fresh.tsv')
        self.assertEqual(len(fresh), 30)
        questions = {tuple(tokens(r['question'])) for r in fresh}
        self.assertEqual(len(questions), 30)
        self.assertTrue(questions.isdisjoint(tuple(tokens(r['question'])) for r in old))
        known = [r for r in fresh if r['doc'] != '-']
        self.assertEqual(len(known), 24)
        self.assertEqual({r['doc'] for r in known}, set(DOCS))
        seen = {(r['doc'], r['field']) for r in old}
        self.assertEqual(sum((r['doc'], r['field']) not in seen for r in known), 14)
        for r in fresh:
            if r['doc'] == '-':
                self.assertEqual((r['field'], r['expected']), ('-', '-'))
            else:
                self.assertEqual(DOCS[r['doc']][1][r['field']], r['expected'])
