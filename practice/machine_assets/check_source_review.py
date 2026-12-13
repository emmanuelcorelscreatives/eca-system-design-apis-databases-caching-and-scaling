"""Purely offline source review: never imports or executes the teaching app."""
import ast
import hashlib
import json
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


class SourceReview(unittest.TestCase):
    def test_objectives_and_source_pins(self):
        review = json.loads((HERE/'source-review.json').read_text())
        self.assertEqual(review['sourcePlanDate'],'2026-10-27')
        self.assertEqual([row['number'] for row in review['lessons']],[39,44,57,58])
        for row in review['lessons']:
            with self.subTest(lesson=row['number']):
                self.assertIn(row['objective'],(REPO/row['lessonPage']).read_text())
                self.assertTrue(row['inputs'] and row['offlineExpectedEvidence'] and row['unrunIntegration'])
                for source in row['sources']:
                    path = REPO/source['path']
                    self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),source['sha256'])
                    self.assertIn(f"Lesson {row['number']}:", path.read_text().split('\n\n',1)[0])

    def test_l39_cookie_configuration_is_demo_not_deployment(self):
        path,=REPO.glob('modules/*/lessons/39-*/practice/app.py')
        tree=ast.parse(path.read_text())
        funcs={n.name:n for n in tree.body if isinstance(n,ast.FunctionDef)}
        updates=[n for n in ast.walk(tree) if isinstance(n,ast.Call)
                 and isinstance(n.func,ast.Attribute) and ast.unparse(n.func)=='app.config.update']
        update,=updates
        config={kw.arg:ast.literal_eval(kw.value) for kw in update.keywords}
        self.assertEqual(config['SESSION_COOKIE_NAME'],'signed_session')
        self.assertIs(config['SESSION_COOKIE_HTTPONLY'],True)
        self.assertEqual(config['SESSION_COOKIE_SAMESITE'],'Lax')
        self.assertNotIn('SESSION_COOKIE_SECURE',config)
        set_cookie,=[n for n in ast.walk(funcs['server_start']) if isinstance(n,ast.Call)
                     and isinstance(n.func,ast.Attribute) and n.func.attr=='set_cookie']
        self.assertEqual(ast.literal_eval(set_cookie.args[0]),'demo_sid')
        options={kw.arg:ast.literal_eval(kw.value) for kw in set_cookie.keywords}
        self.assertEqual(options,{'httponly':True,'samesite':'Lax','path':'/'})
        delete_cookie,=[n for n in ast.walk(funcs['server_end']) if isinstance(n,ast.Call)
                        and isinstance(n.func,ast.Attribute) and n.func.attr=='delete_cookie']
        self.assertEqual(ast.literal_eval(delete_cookie.args[0]),'demo_sid')
        self.assertEqual({kw.arg:ast.literal_eval(kw.value) for kw in delete_cookie.keywords},{'path':'/'})

    def test_l39_parameter_binding_not_authorization(self):
        path,=REPO.glob('modules/*/lessons/39-*/practice/app.py')
        tree=ast.parse(path.read_text())
        reader,=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='read_booking']
        self.assertEqual(len(reader.decorator_list),1)  # Only route registration.
        execute,=[n for n in ast.walk(reader) if isinstance(n,ast.Call)
                  and isinstance(n.func,ast.Attribute) and n.func.attr=='execute']
        self.assertEqual(ast.literal_eval(execute.args[0]),
                         'SELECT booking_id, customer_id, status FROM bookings WHERE booking_id = %s')
        self.assertIsInstance(execute.args[1],ast.Tuple)
        self.assertEqual(ast.unparse(execute.args[1]),'(booking_id,)')
        names={n.id for n in ast.walk(reader) if isinstance(n,ast.Name)}
        self.assertTrue({'session','request','customer_id'}.isdisjoint(names))
        self.assertNotIn('app.before_request',path.read_text())
        # Static evidence of a teaching limitation, not a desired production policy.


if __name__ == '__main__':
    unittest.main()
