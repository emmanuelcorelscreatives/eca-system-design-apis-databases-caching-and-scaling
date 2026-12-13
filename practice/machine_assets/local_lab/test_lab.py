"""Check only this new lab, not the earlier accepted suites."""
import json
import unittest
from run_lab import HERE, alert_timeline, load_plan, run


class Lab(unittest.TestCase):
    def test_saved_and_demonstration_fixtures(self):
        actual = run(json.loads((HERE/'inputs.json').read_text()))
        expected = json.loads((HERE/'expected.json').read_text())
        for lesson, row in expected.items():
            with self.subTest(lesson=lesson):
                self.assertEqual(actual[lesson], row)

    def test_alert_strict_ratio_and_inclusive_count(self):
        self.assertEqual(alert_timeline([['.05',100]]*6,'.05',100,5)['5'], 'inactive')
        self.assertEqual(alert_timeline([['.06',99]]*6,'.05',100,5)['5'], 'inactive')
        self.assertEqual(alert_timeline([['.06',100]]*6,'.05',100,5)['5'], 'firing')

    def test_partial_work_is_not_measured_iterations(self):
        result = load_plan([{'seconds':1,'from':[0,0,0],'to':[1,1,1]}], [])
        self.assertEqual(result['planned']['holds'], '1/2')
        self.assertIsNone(result['all_success_confirmation_opportunities'])

if __name__ == '__main__':
    unittest.main()
