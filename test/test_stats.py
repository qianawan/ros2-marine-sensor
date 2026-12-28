import unittest
from compare import compare

source = [dict(seq=i, event=e) for i, e in enumerate(
    ['skipped', 'published', 'published', 'skipped'], 1)]


def sample(seq):
    return dict(seq=seq, latency_ms=21)


class LogTests(unittest.TestCase):
    def test_trailing_skip_and_missing_publish(self):
        r = compare(source, [sample(2)])
        self.assertEqual((r['skipped'], r['not_observed']), (2, [3]))

    def test_reordered_and_repeated(self):
        r = compare(source, [sample(3), sample(2), sample(3)])
        self.assertEqual((r['unique_received'], r['duplicates'], r['not_observed']), (2, 1, []))

    def test_empty(self):
        self.assertIsNone(compare([], [])['mean_age_ms'])

    def test_no_delivery(self):
        self.assertEqual(compare(source, [])['not_observed'], [2, 3])

    def test_mixed_runs(self):
        with self.assertRaises(ValueError):
            compare(source, [sample(1)])
