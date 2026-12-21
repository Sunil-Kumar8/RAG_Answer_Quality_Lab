import csv
import unittest
from lab import DOCS, ROOT, tokens


def load(filename):
    with (ROOT / filename).open() as stream:
        return list(csv.DictReader(stream, delimiter='\t'))


class HeldOutTests(unittest.TestCase):
    def test_split(self):
        dev = load('cases.tsv') + load('challenge.tsv')
        held = load('heldout.tsv')
        questions = {tuple(tokens(row['question'])) for row in held}
        self.assertEqual(len(held), 30)
        self.assertEqual(len(questions), 30)
        self.assertTrue(questions.isdisjoint(tuple(tokens(row['question'])) for row in dev))
        known = [row for row in held if row['doc'] != '-']
        self.assertEqual(len(known), 24)
        self.assertEqual(len({(r['doc'], r['field']) for r in known}), 24)
        seen = {(r['doc'], r['field']) for r in dev}
        for row in held:
            key, field = row['doc'], row['field']
            if key == '-':
                self.assertEqual((field, row['expected']), ('-', '-'))
            else:
                self.assertNotIn((key, field), seen)
                self.assertEqual(DOCS[key][1][field], row['expected'])
