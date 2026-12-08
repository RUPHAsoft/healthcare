"""The schema of the DocTypes ruphasoft_hmis owns stays out of this app (healthcare.hmis_owned).

Plain unittest; needs no site: python -m unittest healthcare.test_hmis_owned
"""

import ast
import json
import os
import unittest

from healthcare.hmis_owned import HMIS_OWNED_DOCTYPES, HMIS_OWNED_DOCUMENTS, SETUP_NEEDS

APP = os.path.dirname(os.path.abspath(__file__))


def _folder(doctype):
	scrubbed = doctype.lower().replace(" ", "_").replace("-", "_")
	return os.path.join(APP, "healthcare", "doctype", scrubbed), scrubbed


class HmisOwnedSchemaTests(unittest.TestCase):
	def test_no_owned_doctype_ships_a_schema_here(self):
		shipped = [dt for dt in HMIS_OWNED_DOCTYPES if os.path.exists(os.path.join(*_folder(dt)) + ".json")]
		self.assertEqual(shipped, [])

	def test_their_controllers_stay_because_both_apps_import_them(self):
		missing = [dt for dt in HMIS_OWNED_DOCTYPES if not os.path.exists(os.path.join(*_folder(dt)) + ".py")]
		self.assertEqual(missing, [])

	def test_no_other_schema_here_claims_an_owned_name(self):
		names = set()
		for root, _dirs, files in os.walk(os.path.join(APP, "healthcare", "doctype")):
			for f in files:
				if f == os.path.basename(root) + ".json":
					with open(os.path.join(root, f)) as fh:
						names.add(json.load(fh).get("name"))
		self.assertEqual(names & set(HMIS_OWNED_DOCTYPES), set())

	def test_setup_waits_only_on_owned_doctypes(self):
		self.assertTrue(set(SETUP_NEEDS) <= set(HMIS_OWNED_DOCTYPES))

	def test_setup_defers_and_after_app_install_is_wired(self):
		with open(os.path.join(APP, "hooks.py")) as fh:
			hooks = ast.parse(fh.read())
		values = {
			t.id: n.value.value
			for n in hooks.body
			if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant)
			for t in n.targets
			if isinstance(t, ast.Name)
		}
		self.assertEqual(values.get("after_app_install"), "healthcare.setup.after_app_install")
		with open(os.path.join(APP, "setup.py")) as fh:
			setup = ast.parse(fh.read())
		fn = next(n for n in setup.body if isinstance(n, ast.FunctionDef) and n.name == "setup_healthcare")
		first = fn.body[0]
		self.assertIsInstance(first, ast.If)
		self.assertIn("hmis_owned_doctypes_ready", ast.unparse(first.test))

	def test_readiness_checks_doctype_records_not_tables(self):
		# Patient History Settings is a Single: it has no table, so a table check never passes.
		with open(os.path.join(APP, "setup.py")) as fh:
			setup = ast.parse(fh.read())
		fn = next(n for n in setup.body if isinstance(n, ast.FunctionDef) and n.name == "hmis_owned_doctypes_ready")
		src = ast.unparse(fn)
		self.assertIn("exists('DocType'", src)
		self.assertNotIn("table_exists", src)


	def test_patient_history_setup_skips_document_types_already_listed(self):
		# ruphasoft_hmis seeds rows of its own; appending again duplicated four document types.
		with open(os.path.join(APP, "setup.py")) as fh:
			setup = ast.parse(fh.read())
		fn = next(
			n for n in setup.body if isinstance(n, ast.FunctionDef) and n.name == "setup_patient_history_settings"
		)
		src = ast.unparse(fn)
		self.assertIn("present", src)
		self.assertIn("if dt in present", src)

	def test_after_app_install_runs_for_ruphasoft_hmis_only(self):
		# frappe fires it for every later install; a full reseed would undo a site's deletions.
		with open(os.path.join(APP, "setup.py")) as fh:
			setup = ast.parse(fh.read())
		fn = next(n for n in setup.body if isinstance(n, ast.FunctionDef) and n.name == "after_app_install")
		self.assertIn("app_name != 'ruphasoft_hmis'", ast.unparse(fn))

	def test_no_standard_document_ruphasoft_hmis_owns_ships_here(self):
		# A Report, Page, Dashboard Chart, Number Card ... shipped by both apps keeps whichever
		# copy has the newest "modified", and leaves the record on this module.
		owned = set(HMIS_OWNED_DOCUMENTS)
		shipped = []
		for root, _dirs, files in os.walk(APP):
			for f in files:
				if f != os.path.basename(root) + ".json":
					continue
				try:
					with open(os.path.join(root, f)) as fh:
						doc = json.load(fh)
				except ValueError:
					continue
				if isinstance(doc, dict) and (doc.get("doctype"), doc.get("name")) in owned:
					shipped.append(os.path.relpath(os.path.join(root, f), APP))
		self.assertEqual(shipped, [])

if __name__ == "__main__":
	unittest.main()
