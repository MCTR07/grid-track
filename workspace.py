"""Project analytics and configurable daily goals."""
import datetime as dt
from collections import defaultdict

def minutes(value,low=1,high=240):
    try: n=int(value)
    except (ValueError,TypeError): raise ValueError('Enter a whole number of minutes.')
    if not low<=n<=high: raise ValueError(f'Enter {low}–{high} minutes.')
    return n

def project_summary(rows):
    groups=defaultdict(lambda:[0,0,0])
    for stamp,secs,project,kind in rows:
        if kind=='Application': continue
        groups[project][0]+=secs
        groups[project][1]+=secs if kind=='Focus' else 0
        groups[project][2]+=1
    return sorted([(p,*vals) for p,vals in groups.items()],key=lambda r:(-r[1],r[0]))

def goal_progress(rows,goal_minutes,today=None):
    today=(today or dt.date.today()).isoformat()
    seconds=sum(r[1] for r in rows if r[0][:10]==today and r[3]!='Application')
    target=minutes(goal_minutes,1,1440)*60
    return seconds,target,min(1,seconds/target)

def streak(rows,today=None):
    day=today or dt.date.today()
    days={r[0][:10] for r in rows if r[3]!='Application' and r[1]>0}
    n=0
    while day.isoformat() in days:
        n+=1; day-=dt.timedelta(days=1)
    return n
