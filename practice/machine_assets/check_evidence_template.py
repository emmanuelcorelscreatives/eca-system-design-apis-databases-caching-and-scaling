"""Validate an unrun worksheet, not service behavior. Standard library only."""
import hashlib,json,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]

class Template(unittest.TestCase):
    def test_source_and_unmeasured_fields(self):
        data=json.loads((HERE/'evidence-template.json').read_text())
        self.assertEqual(data['kind'],'UNRUN_EVIDENCE_TEMPLATE_NOT_A_RESULT')
        source=REPO/data['source']
        self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),data['sourceSha256'])
        self.assertTrue(all(v is None for v in data['setup'].values()))
        self.assertEqual(data['ordinaryFixtureMinimum'],{'listingIds':100,'distinctDisposableSlotIds':5000})
        self.assertEqual([r['id'] for r in data['cases']],
                         ['ordinary','contention','duplicate','provider-timeout','cache-loss','worker-crash'])
        for row in data['cases']:
            self.assertEqual(row['actual'],{'runId':None,'startedUtc':None,'endedUtc':None,
                                           'measurementRefs':[],'outcome':None,'reason':None})
            self.assertTrue(row['requiredEvidence'] and row['expected'])
        cases={r['id']:r for r in data['cases']}
        self.assertEqual(cases['contention']['expected']['activeOwnersInRecords'],1)
        self.assertEqual(cases['worker-crash']['expected']['restartAfterSeconds'],120)
        self.assertEqual(cases['worker-crash']['expected']['backlogClearedWithinSecondsAfterRestart'],300)
        self.assertIn('Restart it two minutes later',source.read_text())
        self.assertIn('within five minutes after restart',source.read_text())
        self.assertEqual(cases['ordinary']['expected']['listingP95MsLessThan'],400)
        self.assertEqual(cases['ordinary']['expected']['holdAndConfirmationP99MsLessThan'],1200)

if __name__=='__main__': unittest.main()
