import copy
import json
import unittest
from check_portfolio import HERE,check,inspect_case

class Portfolio(unittest.TestCase):
    def setUp(self):self.case=json.loads((HERE/'booking-design/case.json').read_text())
    def test_source_documents_and_modeled_arithmetic(self):
        result=check()
        self.assertEqual(result['modeledL70'],{'normalOrigin':40,'outageRefused':300,'holdsAdmitted':22,'holdsRefused':18})
        self.assertEqual(result['L67HotSlotHolds'],[105,330])
        self.assertEqual(result['status'],'STATIC_OK_UNRUN')
    def test_premature_confirmation_rejected(self):
        self.case['journeys'][2]['booking']='CONFIRMED'
        self.assertIn('journey-state',inspect_case(self.case))
    def test_fake_success_or_measurement_rejected(self):
        self.case['journeys'][0]['execution']='pass'
        self.case['evidence']['payment']='claimed-result'
        problems=inspect_case(self.case)
        self.assertIn('fabricated-execution',problems)
        self.assertIn('fabricated-evidence',problems)
    def test_mixed_workload_case_rejected(self):
        self.case['cases']['l67']['peak'][0]=400
        self.assertIn('source-case-variant',inspect_case(self.case))

if __name__=='__main__':unittest.main()
