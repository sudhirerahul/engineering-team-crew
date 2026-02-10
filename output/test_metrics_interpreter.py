import unittest
from metrics_interpreter import MetricsInterpreter

class TestMetricsInterpreter(unittest.TestCase):

    def setUp(self):
        self.metrics_interpreter = MetricsInterpreter()

    def test_accept_metrics_happy_path(self):
        metrics_data = {'metric1': 10, 'metric2': 20}
        self.metrics_interpreter.accept_metrics(metrics_data)
        self.assertEqual(self.metrics_interpreter.metrics_data, metrics_data)

    def test_normalize_metrics_happy_path(self):
        self.metrics_interpreter.accept_metrics({'metric1': 10, 'metric2': 20})
        self.metrics_interpreter.normalize_metrics()
        expected_normalized = {'metric1': 0.3333333333333333, 'metric2': 0.6666666666666666}
        self.assertEqual(self.metrics_interpreter.normalized_data, expected_normalized)

    def test_normalize_metrics_zero_total(self):
        self.metrics_interpreter.accept_metrics({'metric1': 0, 'metric2': 0})
        with self.assertRaises(ZeroDivisionError):
            self.metrics_interpreter.normalize_metrics()

    def test_detect_trends_happy_path(self):
        self.metrics_interpreter.accept_metrics({'metric1': 10, 'metric2': 0.5, 'metric3': 2.0})
        trends = self.metrics_interpreter.detect_trends()
        self.assertEqual(trends, ['metric1', 'metric3'])

    def test_detect_trends_no_trends(self):
        self.metrics_interpreter.accept_metrics({'metric1': 0.5, 'metric2': 0.1})
        trends = self.metrics_interpreter.detect_trends()
        self.assertEqual(trends, [])

    def test_calculate_confidence_happy_path(self):
        self.metrics_interpreter.accept_metrics({'metric1': 10, 'metric2': 20})
        self.metrics_interpreter.normalize_metrics()
        confidence = self.metrics_interpreter.calculate_confidence()
        self.assertAlmostEqual(confidence, 1.0)

    def test_calculate_confidence_empty_metrics(self):
        self.metrics_interpreter.accept_metrics({})
        confidence = self.metrics_interpreter.calculate_confidence()
        self.assertEqual(confidence, 0)

    def test_calculate_confidence_no_normalized_data(self):
        self.metrics_interpreter.accept_metrics({'metric1': 0})
        confidence = self.metrics_interpreter.calculate_confidence()
        self.assertEqual(confidence, 0)

if __name__ == '__main__':
    unittest.main()