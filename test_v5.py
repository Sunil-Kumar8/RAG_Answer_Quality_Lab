import unittest

import v5
from evaluate import supported
from test_heldout import load


class EvidenceTests(unittest.TestCase):
    def test_previous_splits(self):
        for filename in ('cases.tsv', 'challenge.tsv', 'heldout.tsv', 'fresh.tsv', 'scope.tsv'):
            for row in load(filename):
                q = row['question']
                with self.subTest(question=q):
                    context = v5.retrieve(q)[:3]
                    answer = v5.generate(q, context)
                    if row['doc'] == '-':
                        self.assertIsNone(answer)
                    else:
                        self.assertIsNotNone(answer)
                        self.assertTrue(supported(answer, context))
                        self.assertEqual(answer[1:], (row['field'], row['expected'], row['doc']))

    def test_accessory_confirmation(self):
        for q in ('Does the camera kit include a spare battery?',
                  'Is a spare battery included with the camera kit?'):
            self.assertEqual(v5.generate(q, ['camera-kit'])[2], 'a spare battery')
            self.assertIsNone(v5.generate(q, ['video-camera']))
        self.assertIsNone(v5.generate('Is a lens included with the camera kit?', ['camera-kit']))

    def test_physical_location(self):
        self.assertIsNone(v5.generate('Where can I find the tablet barcode?', ['tablet']))
        self.assertEqual(v5.generate('Where can I borrow tablets?', ['tablet'])[-1], 'tablet')
