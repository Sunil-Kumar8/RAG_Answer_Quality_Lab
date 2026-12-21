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

    def test_resolution(self):
        for q, key in [('Where is USB microphone pickup?', 'usb-microphone'),
                       ('What comes with a stand for a laptop?', 'laptop-stand'),
                       ('How long can I keep a notebook computer?', 'laptop'),
                       ('Where can I collect a graphics tablet?', 'drawing-tablet'),
                       ('When is the keyboard due back?', 'keyboard')]:
            with self.subTest(q=q):
                context = retrieve(q)[:3]
                self.assertEqual(context[0], key)
                self.assertTrue(supported(generate(q, context), context))

    def test_wrong_or_ambiguous_source(self):
        q = 'Where do I collect the camera kit with a microphone?'
        self.assertIsNone(generate(q, ['video-camera']))
        self.assertEqual(generate(q, ['video-camera', 'camera-kit'])[-1], 'camera-kit')
        for q in ['Where is the guitar case?', 'What comes with a tablet or laptop?',
                  'How long can I keep the bicycle repair manual?']:
            self.assertIsNone(generate(q, retrieve(q)[:3]))
