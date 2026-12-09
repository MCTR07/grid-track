import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import subprocess
from pathlib import Path
import threading

BG='#101112'; PANEL='#191a1c'; INK='#f3f2ef'; DIM='#999b9e'; RED='#ef453e'

def git(repo,*args):
    p=subprocess.run(['git','--literal-pathspecs','-C',str(repo),*args],capture_output=True,timeout=15)
    if p.returncode: raise RuntimeError(p.stderr.decode('utf-8','replace').strip() or 'Git command failed')
    return p.stdout.decode('utf-8','replace')

def repository(path):
    if not path: raise ValueError('Choose a repository first.')
    return Path(git(path,'rev-parse','--show-toplevel').strip())

def status(repo):
    rows=[]
    for line in git(repo,'status','--porcelain=v1','-z','--no-renames','--untracked-files=all').split('\0'):
        if line: rows.append((line[:2],line[3:]))
    return rows

class Shell:
    def __init__(self,title,subtitle):
        self.root=tk.Tk(); self.root.title(title); self.root.geometry('1000x710'); self.root.minsize(720,560); self.root.configure(bg=BG)
        s=ttk.Style(); s.theme_use('clam'); s.configure('.',background=PANEL,foreground=INK,fieldbackground=PANEL,font=('Segoe UI',10)); s.configure('Treeview',background=PANEL,fieldbackground=PANEL,foreground=INK,rowheight=28); s.map('Treeview',background=[('selected','#72302e')]); s.configure('TButton',padding=8); s.configure('TEntry',padding=6)
        top=tk.Frame(self.root,bg=BG); top.pack(fill='x',padx=24,pady=(20,12)); tk.Label(top,text='●  '+title,bg=BG,fg=INK,font=('Segoe UI',24,'bold')).pack(anchor='w'); tk.Label(top,text=subtitle,bg=BG,fg=DIM,font=('Consolas',10)).pack(anchor='w',pady=4)
        self.bar=tk.Frame(self.root,bg=BG); self.bar.pack(fill='x',padx=24,pady=6)
        self.body=tk.Frame(self.root,bg=BG); self.body.pack(fill='both',expand=True,padx=24,pady=10)
        self.note=tk.StringVar(value='READY / LOCAL FIRST'); tk.Label(self.root,textvariable=self.note,bg=BG,fg=DIM,anchor='w',font=('Consolas',10)).pack(fill='x',padx=24,pady=(0,16))
        self.repo=None
    def button(self,parent,label,fn):
        b=ttk.Button(parent,text=label,command=lambda:self.safe(fn)); b.pack(side='left',padx=(0,7),pady=3); return b
    def safe(self,fn):
        try: fn()
        except Exception as e: self.note.set(str(e)); messagebox.showerror('GRID',str(e),parent=self.root)
    def choose(self,callback):
        p=filedialog.askdirectory(parent=self.root)
        if p: self.repo=repository(p); self.note.set(str(self.repo)); callback()
    def text(self,parent,height=12):
        return tk.Text(parent,bg=PANEL,fg=INK,insertbackground=INK,selectbackground='#72302e',font=('Consolas',10),relief='flat',wrap='none',height=height,padx=10,pady=10)
    def output(self,w,text):
        w.config(state='normal'); w.delete('1.0','end'); w.insert('1.0',text); w.config(state='disabled')
    def run(self): self.root.mainloop()
