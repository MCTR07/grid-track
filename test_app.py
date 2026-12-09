import tempfile, unittest, datetime as dt
from pathlib import Path
from app import Store,duration,counts,git
class TrackTest(unittest.TestCase):
    def test_storage(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'db'; s=Store(p); now=dt.datetime.now(); s.add(now,60,'demo','Coding'); s.add(now-dt.timedelta(days=10),600,'old','Focus'); s.add(now,0,'empty','Coding'); s.close(); s=Store(p); self.assertEqual(len(s.week()),1); self.assertEqual(s.week()[0][1],60); s.close()
    def test_duration(self): self.assertEqual(duration(3661),'01:01:01')
    def test_git_count(self):
        with tempfile.TemporaryDirectory() as d:
            git(d,'init'); git(d,'config','user.name','Test'); git(d,'config','user.email','test@example.invalid'); git(d,'commit','--allow-empty','-m','test'); self.assertEqual(counts(d),1)
if __name__=='__main__': unittest.main()
