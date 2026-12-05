import unittest

from evaluation.metrics import evaluate, recall_at_k, reciprocal_rank, ndcg_at_k


class RetrievalMetricTests(unittest.TestCase):
    def test_recall_at_k(self):
        self.assertEqual(recall_at_k(["a", "b"], ["b", "x", "a"], 2), 0.5)

    def test_reciprocal_rank(self):
        self.assertEqual(reciprocal_rank(["gold"], ["noise", "gold"]), 0.5)

    def test_ndcg_is_rank_sensitive(self):
        self.assertGreater(ndcg_at_k(["gold"], ["gold", "noise"], 2),
                           ndcg_at_k(["gold"], ["noise", "gold"], 2))

    def test_abstention_accuracy(self):
        result = evaluate([
            {"expected_source_ids": ["a"], "retrieved_source_ids": ["a"],
             "should_abstain": False, "did_abstain": False},
            {"expected_source_ids": [], "retrieved_source_ids": [],
             "should_abstain": True, "did_abstain": True},
        ])
        self.assertEqual(result["abstention_accuracy"], 1.0)


if __name__ == "__main__":
    unittest.main()
