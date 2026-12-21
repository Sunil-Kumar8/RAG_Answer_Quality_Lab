import csv
import unittest
from evaluate import supported
from lab import ROOT, DOCS, generate, retrieve


class LabTests(unittest.TestCase):
    def test_labels(self):
        with (ROOT / 'cases.tsv').open() as stream:
            rows = list(csv.DictReader(stream, delimiter='\t'))
        self.assertEqual(set(DOCS), {r['doc'] for r in rows} - {'-'})
        for row in rows:
            if row['doc'] != '-':
                self.assertEqual(DOCS[row['doc']][1][row['field']], row['expected'])

    def test_support(self):
        claim = ('Camera kit', 'Pickup location', 'the media desk', 'camera-kit')
        self.assertTrue(supported(claim, ['camera-kit']))
        self.assertFalse(supported(claim, []))
        self.assertFalse(supported((*claim[:3], 'video-camera'), ['video-camera']))
        self.assertFalse(supported(('Camera kit', 'Pickup location', 'Mars', 'camera-kit'), ['camera-kit']))

    def test_qa(self):
        q = 'How long can I keep the guitar?'
        self.assertEqual(generate(q, retrieve(q)[:3]), ('Guitar', 'Loan period', '28 days', 'guitar'))
        self.assertIsNone(generate(q, []))
        self.assertIsNone(generate('Guitar price?', ['guitar']))
