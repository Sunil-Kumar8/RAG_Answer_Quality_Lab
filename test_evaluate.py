import unittest

from evaluate import grade, score


class ScoringTests(unittest.TestCase):
    def test_supported_but_irrelevant(self):
        case = dict(doc='-', field='-', expected='-')
        answer = ('Board game', 'Includes', 'a rulebook', 'board-game')
        row = grade(case, ['board-game'], answer)
        self.assertTrue(row['faithful'])
        self.assertFalse(row['rejected'])
        self.assertIsNone(row['correct'])

    def test_abstention_after_successful_retrieval(self):
        case = dict(doc='telescope', field='Pickup location', expected='the science room')
        row = grade(case, ['telescope'], None)
        self.assertTrue(row['hit1'])
        self.assertFalse(row['correct'])
        self.assertFalse(row['coverage'])
        self.assertEqual(score([row], 'faithful'), ('N/A', None))

    def test_missing_citation_does_not_change_exact_match(self):
        case = dict(doc='laptop', field='Pickup location', expected='the help desk')
        answer = ('Laptop', 'Pickup location', 'the help desk', 'laptop')
        row = grade(case, ['laptop-stand'], answer)
        self.assertTrue(row['correct'])
        self.assertFalse(row['faithful'])
