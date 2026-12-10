import datetime as dt
import unittest
from features import Sampler, totals, safe_csv, foreground_app
from unittest.mock import patch


class FeaturesTest(unittest.TestCase):
    def test_sampler(self):
        s=Sampler(); wall=dt.datetime(2026,12,10,10)
        self.assertIsNone(s.sample(0,wall,'code.exe')); self.assertEqual(s.sample(5,wall,'code.exe'),(wall.date(),'code.exe',5)); self.assertIsNone(s.sample(10,wall,'browser.exe')); self.assertIsNone(s.sample(30,wall,'browser.exe')); self.assertIsNone(s.sample(35,wall,'browser.exe',False)); self.assertIsNone(s.sample(40,wall,'browser.exe')); self.assertIsNone(s.sample(45,wall+dt.timedelta(days=1),'browser.exe'))
    def test_totals(self):
        day=dt.date(2026,12,10); rows=[('2026-12-10T00:00:00',10,'code.exe','Application'),('2026-12-10T01:00:00',20,'Demo','Coding'),('2026-12-09T01:00:00',30,'Demo','Focus')]; self.assertEqual(totals(rows,day),{'manual':50,'focus':30,'auto':10,'today_manual':20,'today_auto':10})
    def test_privacy(self):
        self.assertEqual(safe_csv('=1+1'),"'=1+1"); self.assertEqual(safe_csv(42),42)
        with patch('features.sys.platform','linux'): self.assertIsNone(foreground_app())
