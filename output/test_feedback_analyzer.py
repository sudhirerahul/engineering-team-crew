import unittest
from feedback_analyzer import FeedbackAnalyzer

class TestFeedbackAnalyzer(unittest.TestCase):

    def setUp(self):
        self.analyzer = FeedbackAnalyzer()

    def test_ingest_feedback_happy_path(self):
        feedback_list = ['Great service', 'Average experience', 'Excellent product']
        self.analyzer.ingest_feedback(feedback_list)
        self.assertEqual(len(self.analyzer.feedback_data), 3)

    def test_ingest_feedback_invalid_input(self):
        self.analyzer.ingest_feedback('not a list')
        self.assertEqual(len(self.analyzer.feedback_data), 0)

    def test_ingest_feedback_invalid_feedback_format(self):
        self.analyzer.ingest_feedback(['Good', 123, 'Excellent'])
        self.assertEqual(len(self.analyzer.feedback_data), 2)

    def test_cluster_feedback_happy_path(self):
        self.analyzer.ingest_feedback(['Great service', 'Good service', 'Bad service'])
        self.analyzer.cluster_feedback()
        self.assertIn('Great', self.analyzer.clustered_feedback)
        self.assertIn('Good', self.analyzer.clustered_feedback)
        self.assertIn('Bad', self.analyzer.clustered_feedback)

    def test_cluster_feedback_empty(self):
        self.analyzer.cluster_feedback()
        self.assertEqual(self.analyzer.clustered_feedback, {})

    def test_adjust_weights(self):
        self.analyzer.ingest_feedback(['Great service', 'Good service'])
        self.analyzer.cluster_feedback()
        weights = {'Great': 0.8, 'Good': 0.5}
        self.analyzer.adjust_weights(weights)
        self.assertEqual(self.analyzer.weights['Great'], 0.8)
        self.assertEqual(self.analyzer.weights['Good'], 0.5)

    def test_detect_conflicts(self):
        import io
        import sys
        captured_output = io.StringIO()
        sys.stdout = captured_output
        self.analyzer.ingest_feedback(['Really bad service', 'Bad service'])
        self.analyzer.cluster_feedback()
        sys.stdout = sys.__stdout__
        output = captured_output.getvalue()
        self.assertIn('Conflict detected in theme: Really', output)

    def test_get_theme_empty_feedback(self):
        theme = self.analyzer.get_theme('')
        self.assertEqual(theme, 'unknown')

if __name__ == '__main__':
    unittest.main()