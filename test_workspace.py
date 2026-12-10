import unittest,datetime as dt
from workspace import minutes,project_summary,goal_progress,streak
class WorkspaceTests(unittest.TestCase):
    def test_minutes(self):
        self.assertEqual(minutes('50'),50)
        for value in ('x','0','241'):
            with self.assertRaises(ValueError): minutes(value)
    def test_analytics(self):
        day=dt.date(2026,12,10)
        rows=[('2026-12-10',1800,'AI','Focus'),('2026-12-09',600,'AI','Coding'),('2026-12-10',120,'browser.exe','Application')]
        self.assertEqual(project_summary(rows),[('AI',2400,1800,2)])
        self.assertEqual(goal_progress(rows,60,day),(1800,3600,.5))
        self.assertEqual(streak(rows,day),2)
