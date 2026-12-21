import unittest
import v3
from evaluate import supported


class GroundingTests(unittest.TestCase):
    def test_binding(self):
        q = 'Where should I go to collect a standard tablet instead of a drawing tablet?'
        self.assertIsNone(v3.generate(q, ['drawing-tablet']))
        context = v3.retrieve(q)[:3]
        answer = v3.generate(q, context)
        self.assertEqual(answer[-1], 'tablet')
        self.assertTrue(supported(answer, context))

    def test_abstention(self):
        for q in ['How many days can I extend my telescope loan?',
                  'Where can I collect a tablet cover?',
                  'How long can I keep a camera kit or a podcast kit?']:
            self.assertIsNone(v3.generate(q, v3.retrieve(q)[:3]))

    def test_continuation(self):
        q = 'Where do students collect the microscope before class?'
        self.assertEqual(v3.generate(q, v3.retrieve(q)[:3])[2], 'the science room')
