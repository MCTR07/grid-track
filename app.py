from common import *
import sqlite3, time, datetime as dt, csv, sys
from features import foreground_app, Sampler, totals, safe_csv
from workspace import minutes, project_summary, goal_progress, streak

DB=Path.home()/'.grid-track'/'activity.sqlite3'
class Store:
    def __init__(self,path=DB):
        path=Path(path); path.parent.mkdir(parents=True,exist_ok=True); self.db=sqlite3.connect(path); self.db.execute('CREATE TABLE IF NOT EXISTS sessions (start TEXT NOT NULL, seconds INTEGER NOT NULL, project TEXT NOT NULL, kind TEXT NOT NULL)'); self.db.commit()
    def add(self,start,seconds,project,kind):
        if seconds<=0: return
        self.db.execute('INSERT INTO sessions VALUES (?,?,?,?)',(start.isoformat(),int(seconds),project,kind)); self.db.commit()
    def week(self,today=None):
        today=today or dt.date.today(); first=today-dt.timedelta(days=6); return self.db.execute('SELECT start,seconds,project,kind FROM sessions WHERE substr(start,1,10) BETWEEN ? AND ? ORDER BY start DESC',(first.isoformat(),today.isoformat())).fetchall()
    def add_activity(self,day,app,seconds):
        if seconds<=0: return
        stamp=dt.datetime.combine(day,dt.time()).isoformat()
        cur=self.db.execute("UPDATE sessions SET seconds=seconds+? WHERE start=? AND project=? AND kind='Application'",(seconds,stamp,app))
        if cur.rowcount==0: self.db.execute("INSERT INTO sessions VALUES (?,?,?,'Application')",(stamp,seconds,app))
        self.db.commit()
    def clear_activity(self):
        self.db.execute("DELETE FROM sessions WHERE kind='Application'"); self.db.commit()
    def close(self): self.db.close()

def counts(repo):
    first=dt.date.today()-dt.timedelta(days=6)
    # All refs, unique commits; not a personal-author metric.
    return len(git(repo,'log','--all',f'--since={first.isoformat()} 00:00:00','--format=%H').splitlines())

def duration(seconds):
    h,r=divmod(int(max(0,seconds)),3600); m,s=divmod(r,60); return f'{h:02}:{m:02}:{s:02}'

class App(Shell):
    def __init__(self,store=None):
        super().__init__('GRID / TRACK','03 / DEVELOPER PRODUCTIVITY   •   V0.3 / PRIVATE')
        self.store=store or Store(); self.start=None; self.wall=None; self.kind=None; self.project_name=None; self.limit=0; self.sampler=Sampler(); self.auto=tk.BooleanVar(value=False); self.git_metric='Choose repository'; self.animation=None
        self.button(self.bar,'Choose Git repo',lambda:self.choose(self.refresh)); self.button(self.bar,'Start coding',lambda:self.begin('Coding')); self.button(self.bar,'Start focus',lambda:self.begin('Focus')); self.button(self.bar,'Stop / save',self.stop); self.button(self.bar,'Export CSV',self.export)
        options=tk.Frame(self.body,bg=BG); options.pack(fill='x'); ttk.Label(options,text='Project').pack(side='left'); self.project=ttk.Entry(options); self.project.insert(0,'General'); self.project.pack(side='left',padx=10,fill='x',expand=True)
        goals=tk.Frame(self.body,bg=BG); goals.pack(fill='x',pady=4)
        ttk.Label(goals,text='Focus minutes').pack(side='left'); self.focus_minutes=ttk.Entry(goals,width=5); self.focus_minutes.insert(0,'25'); self.focus_minutes.pack(side='left',padx=6)
        ttk.Label(goals,text='Daily goal minutes').pack(side='left'); self.goal_minutes=ttk.Entry(goals,width=6); self.goal_minutes.insert(0,'120'); self.goal_minutes.pack(side='left',padx=6)
        self.button(goals,'Apply goal',lambda:self.refresh(False)); self.button(goals,'Project report',self.project_report)
        self.goal_label=tk.Label(self.body,bg=BG,fg=INK,anchor='w'); self.goal_label.pack(fill='x')
        self.goal_bar=ttk.Progressbar(self.body,maximum=100); self.goal_bar.pack(fill='x')
        privacy=tk.Frame(self.body,bg=BG); privacy.pack(fill='x',pady=(6,0))
        self.auto_btn=ttk.Checkbutton(privacy,text='Track foreground apps (opt-in, Windows)',variable=self.auto,command=self.toggle_auto); self.auto_btn.pack(side='left')
        if sys.platform!='win32': self.auto_btn.state(['disabled'])
        self.button(privacy,'Clear app history',self.clear_activity)
        self.clock=tk.Label(self.body,text='00:00:00',font=('Consolas',48,'bold'),fg=RED,bg=BG); self.clock.pack(pady=16)
        self.stats=tk.Label(self.body,text='',font=('Consolas',12),fg=INK,bg=PANEL,anchor='w',padx=16,pady=14); self.stats.pack(fill='x',pady=6)
        self.chart=tk.Canvas(self.body,bg=PANEL,height=125,highlightthickness=0); self.chart.pack(fill='x',pady=6); self.chart.bind('<Configure>',lambda e:self.draw_chart())
        self.log=ttk.Treeview(self.body,columns=('start','project','kind','duration'),show='headings');
        for k,w in [('start',180),('project',200),('kind',100),('duration',100)]: self.log.heading(k,text=k.upper()); self.log.column(k,width=w)
        self.log.pack(fill='both',expand=True); self.root.protocol('WM_DELETE_WINDOW',self.close); self.refresh(); self.tick(); self.auto_tick()
    def begin(self,kind):
        if self.start is not None: raise ValueError('Stop the running session first.')
        limit=minutes(self.focus_minutes.get())*60 if kind=='Focus' else 0
        self.sampler.reset(); self.start=time.monotonic(); self.wall=dt.datetime.now(); self.kind=kind; self.project_name=self.project.get().strip() or 'General'; self.limit=limit; self.note.set(kind.upper()+' / RUNNING'); self.clock.config(text=duration(self.limit))
    def stop(self):
        if self.start is None: return
        elapsed=int(time.monotonic()-self.start); self.store.add(self.wall,min(elapsed,self.limit) if self.limit else elapsed,self.project_name,self.kind); self.start=None; self.sampler.reset(); self.clock.config(text='00:00:00'); self.refresh(); self.note.set('SESSION SAVED')
    def tick(self):
        if self.start is not None:
            elapsed=time.monotonic()-self.start
            if self.limit and elapsed>=self.limit: self.stop(); self.root.bell(); self.note.set('FOCUS COMPLETE / SAVED')
            else: self.clock.config(text=duration(self.limit-elapsed if self.limit else elapsed))
        self.root.after(200,self.tick)
    def toggle_auto(self):
        self.sampler.reset()
        if self.auto.get():
            if sys.platform!='win32' or not messagebox.askyesno('Private tracking','Record foreground application executable names and approximate time on this device while GRID TRACK is running? No titles, content or keystrokes. Tracking pauses during manual sessions and after 60 seconds idle. You can disable it or clear app history at any time.',parent=self.root):
                self.auto.set(False); return
            self.note.set('APP TRACKING / ON — MANUAL SESSIONS TAKE PRIORITY')
        else: self.note.set('APP TRACKING / OFF')
    def clear_activity(self):
        if messagebox.askyesno('Delete app history','Delete all recorded application time? Manual sessions are retained.',parent=self.root):
            self.auto.set(False); self.sampler.reset(); self.store.clear_activity(); self.refresh(False); self.note.set('APP HISTORY CLEARED / TRACKING OFF')
    def auto_tick(self):
        try:
            allowed=self.auto.get() and self.start is None
            app=foreground_app() if allowed else None
            sample=self.sampler.sample(time.monotonic(),dt.datetime.now(),app,allowed)
            if sample: self.store.add_activity(*sample); self.refresh(False)
        except Exception as e:
            self.auto.set(False); self.sampler.reset(); self.note.set('APP TRACKING DISABLED / '+str(e))
        self.root.after(5000,self.auto_tick)
    def refresh(self,query_git=True):
        self.rows=self.store.week(); self.log.delete(*self.log.get_children()); t=totals(self.rows)
        if query_git:
            self.git_metric='Choose repository'
            if self.repo:
                try: self.git_metric=str(counts(self.repo))+' (all refs / all authors)'
                except RuntimeError: self.git_metric='Unavailable / no commits'
        self.stats.config(text=f"TODAY  Manual {duration(t['today_manual'])} / Apps {duration(t['today_auto'])}\n7 DAYS  Manual {duration(t['manual'])} / Focus {duration(t['focus'])} / Apps {duration(t['auto'])}\nGIT COMMITS  {self.git_metric}")
        for stamp,secs,project,kind in self.rows:
            when=stamp[:10] if kind=='Application' else stamp[:19].replace('T',' ')
            self.log.insert('','end',values=(when,project,kind,duration(secs)))
        self.refresh_goal(); self.animate_chart()
    def animate_chart(self):
        if self.animation is not None: self.root.after_cancel(self.animation); self.animation=None
        def frame(i=1):
            self.draw_chart(i/10)
            self.animation=self.root.after(24,lambda:frame(i+1)) if i<10 else None
        frame()
    def draw_chart(self,progress=1):
        if not hasattr(self,'rows'): return
        c=self.chart; c.delete('all'); w=max(c.winfo_width(),300); today=dt.date.today(); days=[today-dt.timedelta(days=i) for i in range(6,-1,-1)]
        amounts=[(sum(r[1] for r in self.rows if r[0][:10]==day.isoformat() and r[3]!='Application'),sum(r[1] for r in self.rows if r[0][:10]==day.isoformat() and r[3]=='Application')) for day in days]
        maximum=max([3600]+[sum(pair) for pair in amounts]); step=(w-32)/7
        for i,(day,(manual,auto)) in enumerate(zip(days,amounts)):
            x=16+step*i; mh=76*manual/maximum*progress; ah=76*auto/maximum*progress
            c.create_rectangle(x,12,x+step-9,90,fill='#252629',outline='')
            if manual: c.create_rectangle(x,90-mh,x+step-9,90,fill=INK,outline='')
            if auto: c.create_rectangle(x,90-mh-ah,x+step-9,90-mh,fill=RED,outline='')
            c.create_text(x+(step-9)/2,104,text=day.strftime('%a'),fill=DIM,font=('Consolas',9))
        c.create_text(16,119,text='WHITE / MANUAL     RED / APP TIME',fill=DIM,anchor='w',font=('Consolas',8))
    def export(self):
        path=filedialog.asksaveasfilename(defaultextension='.csv',filetypes=[('CSV','*.csv')],parent=self.root)
        if path:
            with open(path,'w',newline='',encoding='utf-8') as f:
                writer=csv.writer(f); writer.writerow(['start','seconds','project','kind']); writer.writerows([safe_csv(v) for v in row] for row in self.store.week())
            self.note.set('EXPORTED / '+path)
    def close(self): self.auto.set(False); self.sampler.reset(); self.stop(); self.store.close(); self.root.destroy()
    def refresh_goal(self):
        try: done,target,fraction=goal_progress(self.rows,self.goal_minutes.get())
        except ValueError as e:
            self.goal_label.config(text=str(e)); self.goal_bar['value']=0; return
        self.goal_bar['value']=fraction*100
        self.goal_label.config(text=f'DAILY GOAL  {duration(done)} / {duration(target)}  |  {fraction*100:.0f}%   |   Active days in a row (max 7): {streak(self.rows)}')
    def project_report(self):
        rows=project_summary(self.store.week())
        w=tk.Toplevel(self.root); w.title('GRID / PROJECT REPORT'); w.geometry('650x400')
        t=self.text(w); t.pack(fill='both',expand=True)
        self.output(t,'LAST 7 DAYS / MANUAL SESSIONS ONLY\n\n'+'\n'.join(f'{p}: {duration(total)} total / {duration(focus)} focus / {count} sessions' for p,total,focus,count in rows) if rows else 'No manual sessions in the last 7 days.')
if __name__=='__main__': App().run()
