"""Reproducibility, abstention and CRM routing checks. Uses a disposable DB."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from backend.db import Database, route_report
from backend.routing import predict, trained_model
from scripts.build_router import bundle


DATASETS = ("routing.tsv", "routing_blind.tsv", "routing_holdout.tsv")


def fixture(name="routing.tsv"):
    for line in (ROOT / 'tests/fixtures' / name).read_text(encoding='utf-8').splitlines():
        dept, query = line.split('\t')
        yield int(dept), query


def measure(name):
    print(name)
    rows = list(fixture(name))
    for mode in (False, True):
        hits = missed = false = refused = 0
        for dept, query in rows:
            actual = route_report(query, use_model=mode)['department_id']
            if actual == dept:
                if dept:
                    hits += 1
                else:
                    refused += 1
            elif actual:
                false += 1
            else:
                missed += 1
                if mode:
                    print('  приёмная:', query)
        print('Правила + модель' if mode else 'Только правила',
              dict(correct=hits, missed=missed, wrong_department=false, correct_abstentions=refused))


class RoutingTests(unittest.TestCase):
    def test_bundle(self):
        self.assertEqual((ROOT / "public/router.js").read_text(encoding="utf-8"), bundle(),
                         'Run python3 scripts/build_router.py after editing the corpus or template')

    def test_fixture(self):
        examples = {row[2].casefold() for row in trained_model()['rows']}
        misses = []
        for dept, query in fixture():
            with self.subTest(query=query):
                self.assertNotIn(query.casefold(), examples)
                actual = route_report(query)['department_id']
                if not actual and dept:
                    misses.append(query)
                else:
                    self.assertEqual(actual, dept)
        self.assertLessEqual(len(misses), 2, misses)

    def test_coverage_and_abstention(self):
        for dataset in DATASETS:
            with self.subTest(dataset=dataset):
                hits = 0
                for expected, query in fixture(dataset):
                    actual = route_report(query)["department_id"]
                    if actual:
                        self.assertEqual(expected, actual, query)
                        hits += 1
                self.assertGreaterEqual(hits, {"routing.tsv": 33, "routing_blind.tsv": 16, "routing_holdout.tsv": 15}[dataset])

    def test_priorities(self):
        for text, expected in [('Яма на дороге у школы', 1), ('Оформление льготы', 4),
                               ('Личный вопрос', 0), ('Записаться в школу', 5)]:
            route = route_report(text)
            self.assertEqual(route['department_id'], expected)
            self.assertEqual(route, route_report(text, use_model=False))

    def test_examples_never_contain_the_draft(self):
        query = 'Еле греют батареи, код 78934'
        match = predict(query)
        self.assertEqual(match['departmentId'], 1)
        self.assertNotIn("78934", json.dumps(match))
        self.assertIn(match['example'], [row[2] for row in trained_model()['rows']])

    def test_ticket(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Database(Path(tmp) / 'routing.db')
            query = 'До сих пор холодные батареи в квартире'
            self.assertEqual(route_report(query, use_model=False)['department_id'], 0)
            ticket, created = db.create_report(text=query)
            self.assertTrue(created)
            self.assertEqual(ticket['departmentId'], 1)
            self.assertIn(predict(query)['example'], ticket['routingReason'])
            unknown, _ = db.create_report(text='Который сейчас час?')
            self.assertEqual(unknown['departmentId'], 0)


if __name__ == '__main__':
    for dataset in DATASETS:
        measure(dataset)
    unittest.main()
