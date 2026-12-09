from common import *
import sqlite3, time, datetime as dt, csv

DB=Path.home()/'.grid-track'/'activity.sqlite3'
class Store:
    def __init__(self,path=DB):
        path=Path(path); path.parent.mkdir(parents=True,exist_ok=True); self.db=sqlite3.connect(path); self.db.execute('CREATE TABLE IF NOT EXISTS sessions (start TEXT NOT NULL, seconds INTEGER NOT NULL, project TEXT NOT NULL, kind TEXT NOT NULL)'); self.db.commit()
    def add(self,start,seconds,project,kind):
        if seconds<=0: return
        self.db.execute('INSERT INTO sessions VALUES (?,?,?,?)',(start.isoformat(),int(seconds),project,kind)); self.db.commit()
    def week(self,today=None):
        today=today or dt.date.today(); first=today-dt.timedelta(days=6); return self.db.execute('SELECT start,seconds,project,kind FROM sessions WHERE substr(start,1,10) BETWEEN ? AND ? ORDER BY start DESC',(first.isoformat(),today.isoformat())).fetchall()
    def close(self): self.db.close()

def counts(repo):
    first=dt.date.today()-dt.timedelta(days=6)
    # All refs, unique commits; not a personal-author metric.
    return len(git(repo,'log','--all',f'--since={first.isoformat()} 00:00:00','--format=%H').splitlines())

def duration(seconds):
    h,r=divmod(int(max(0,seconds)),3600); m,s=divmod(r,60); return f'{h:02}:{m:02}:{s:02}'

class App(Shell):
    def __init__(self,store=None):
        super().__init__('GRID / TRACK','03 / DEVELOPER PRODUCTIVITY   •   PRIVATE BY DESIGN')
        self.store=store or Store(); self.start=None; self.wall=None; self.kind=None; self.project_name=None; self.limit=0
        self.button(self.bar,'Choose Git repo',lambda:self.choose(self.refresh)); self.button(self.bar,'Start coding',lambda:self.begin('Coding')); self.button(self.bar,'25-min focus',lambda:self.begin('Focus')); self.button(self.bar,'Stop / save',self.stop); self.button(self.bar,'Export CSV',self.export)
        options=tk.Frame(self.body,bg=BG); options.pack(fill='x'); ttk.Label(options,text='Project').pack(side='left'); self.project=ttk.Entry(options); self.project.insert(0,'General'); self.project.pack(side='left',padx=10,fill='x',expand=True)
        self.clock=tk.Label(self.body,text='00:00:00',font=('Consolas',48,'bold'),fg=RED,bg=BG); self.clock.pack(pady=16)
        self.stats=tk.Label(self.body,text='',font=('Consolas',12),fg=INK,bg=PANEL,anchor='w',padx=16,pady=14); self.stats.pack(fill='x',pady=6)
        self.chart=tk.Canvas(self.body,bg=PANEL,height=125,highlightthickness=0); self.chart.pack(fill='x',pady=6); self.chart.bind('<Configure>',lambda e:self.draw_chart())
        self.log=ttk.Treeview(self.body,columns=('start','project','kind','duration'),show='headings');
        for k,w in [('start',180),('project',200),('kind',100),('duration',100)]: self.log.heading(k,text=k.upper()); self.log.column(k,width=w)
        self.log.pack(fill='both',expand=True); self.root.protocol('WM_DELETE_WINDOW',self.close); self.refresh(); self.tick()
    def begin(self,kind):
        if self.start is not None: raise ValueError('Stop the running session first.')
        self.start=time.monotonic(); self.wall=dt.datetime.now(); self.kind=kind; self.project_name=self.project.get().strip() or 'General'; self.limit=1500 if kind=='Focus' else 0; self.note.set(kind.upper()+' / RUNNING'); self.clock.config(text=duration(self.limit))
    def stop(self):
        if self.start is None: return
        elapsed=int(time.monotonic()-self.start); self.store.add(self.wall,min(elapsed,self.limit) if self.limit else elapsed,self.project_name,self.kind); self.start=None; self.clock.config(text='00:00:00'); self.refresh(); self.note.set('SESSION SAVED')
    def tick(self):
        if self.start is not None:
            elapsed=time.monotonic()-self.start
            if self.limit and elapsed>=self.limit: self.stop(); self.root.bell(); self.note.set('FOCUS COMPLETE / SAVED')
            else: self.clock.config(text=duration(self.limit-elapsed if self.limit else elapsed))
        self.root.after(200,self.tick)
    def refresh(self):
        self.rows=self.store.week(); self.log.delete(*self.log.get_children()); total=sum(r[1] for r in self.rows); focus=sum(r[1] for r in self.rows if r[3]=='Focus'); g='Choose repository'
        if self.repo:
            try: g=str(counts(self.repo))+' (all refs / all authors)'
            except RuntimeError: g='Unavailable / no commits'
        self.stats.config(text=f'7-DAY TOTAL  {duration(total)}    FOCUS  {duration(focus)}\nGIT COMMITS  {g}');
        for stamp,secs,project,kind in self.rows: self.log.insert('','end',values=(stamp[:19].replace('T',' '),project,kind,duration(secs)))
        self.draw_chart()
    def draw_chart(self):
        if not hasattr(self,'rows'): return
        c=self.chart; c.delete('all'); w=max(c.winfo_width(),300); today=dt.date.today(); days=[today-dt.timedelta(days=i) for i in range(6,-1,-1)]; amounts=[sum(r[1] for r in self.rows if r[0][:10]==day.isoformat()) for day in days]; maximum=max([3600]+amounts); step=(w-32)/7
        for i,(day,amount) in enumerate(zip(days,amounts)):
            x=16+step*i; h=76*amount/maximum; c.create_rectangle(x,12,x+step-9,90,fill='#252629',outline='');
            if amount: c.create_rectangle(x,90-h,x+step-9,90,fill=RED if i==6 else INK,outline='')
            c.create_text(x+(step-9)/2,107,text=day.strftime('%a'),fill=DIM,font=('Consolas',10))
    def export(self):
        path=filedialog.asksaveasfilename(defaultextension='.csv',filetypes=[('CSV','*.csv')],parent=self.root)
        if path:
            with open(path,'w',newline='',encoding='utf-8') as f:
                writer=csv.writer(f); writer.writerow(['start','seconds','project','kind']); writer.writerows(self.store.week())
            self.note.set('EXPORTED / '+path)
    def close(self): self.stop(); self.store.close(); self.root.destroy()
if __name__=='__main__': App().run()
