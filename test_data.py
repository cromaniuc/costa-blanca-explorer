"""Run with: python -m unittest."""
import json
import unittest
from pathlib import Path

import collector as c
from refresh import check_sources, needs_permission, split_names


class Tests(unittest.TestCase):
    def test_no_records_from_sites_that_need_permission(self):
        self.assertTrue(needs_permission('https://turismo.torrevieja.es/es/evento/x'))
        self.assertFalse(needs_permission('https://benidorm.org/es/agenda'))
        with self.assertRaises(RuntimeError):
            check_sources([{'url': 'https://www.elcampello.es/'}])
        check_sources(json.loads(Path(__file__).with_name('data.json').read_text())['records'])

    def test_times(self):
        one = dict(time=', S - 18:30 h.', start='2026-12-26', end='2026-12-26')
        self.assertEqual(c.single_time(one), '18:30')
        self.assertEqual(c.times('10:00h - 14:00h y 17:00h'), '10:00–14:00 / 17:00')
        self.assertIsNone(c.single_time(dict(one, time='20:00 h, S 17:00 h', end='2026-12-27')))

    def test_beach_names(self):
        self.assertEqual(split_names('El Moj, La Glea (Aguamarina, Campoamor),  Vista Mar'), ['El Moj', 'La Glea (Aguamarina, Campoamor)', 'Vista Mar'])


if __name__ == '__main__':
    unittest.main()
