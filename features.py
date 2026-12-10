"""Opt-in foreground application time, with no titles or input contents."""
import datetime as dt
import ntpath
import sys


def foreground_app(idle_limit=60):
    if sys.platform != 'win32':
        return None
    import ctypes as c
    from ctypes import wintypes as w
    user = c.WinDLL('user32', use_last_error=True)
    kernel = c.WinDLL('kernel32', use_last_error=True)
    class LastInput(c.Structure):
        _fields_ = [('cbSize', w.UINT), ('dwTime', w.DWORD)]
    user.GetLastInputInfo.argtypes = [c.POINTER(LastInput)]; user.GetLastInputInfo.restype = w.BOOL
    kernel.GetTickCount.argtypes = []; kernel.GetTickCount.restype = w.DWORD
    user.GetForegroundWindow.argtypes = []; user.GetForegroundWindow.restype = w.HWND
    user.GetWindowThreadProcessId.argtypes = [w.HWND,c.POINTER(w.DWORD)]; user.GetWindowThreadProcessId.restype = w.DWORD
    kernel.OpenProcess.argtypes = [w.DWORD,w.BOOL,w.DWORD]; kernel.OpenProcess.restype = w.HANDLE
    kernel.QueryFullProcessImageNameW.argtypes = [w.HANDLE,w.DWORD,w.LPWSTR,c.POINTER(w.DWORD)]; kernel.QueryFullProcessImageNameW.restype = w.BOOL
    kernel.CloseHandle.argtypes = [w.HANDLE]; kernel.CloseHandle.restype = w.BOOL
    info = LastInput(c.sizeof(LastInput),0)
    if not user.GetLastInputInfo(c.byref(info)) or ((kernel.GetTickCount()-info.dwTime)&0xffffffff) >= idle_limit*1000:
        return None
    hwnd = user.GetForegroundWindow(); pid = w.DWORD()
    if not hwnd or not user.GetWindowThreadProcessId(hwnd,c.byref(pid)):
        return None
    handle = kernel.OpenProcess(0x1000,False,pid.value)
    if not handle:
        return None
    try:
        buf = c.create_unicode_buffer(32768); size = w.DWORD(len(buf))
        if not kernel.QueryFullProcessImageNameW(handle,0,buf,c.byref(size)):
            return None
        return ntpath.basename(buf.value).lower() or None
    finally:
        kernel.CloseHandle(handle)


class Sampler:
    def __init__(self):
        self.reset()
    def reset(self):
        self.previous = None
    def sample(self, now, wall, app, allowed=True):
        previous = self.previous
        self.previous = (now,wall,app) if allowed and app else None
        if not previous or not self.previous or previous[2] != app:
            return None
        seconds = int(now-previous[0])
        if seconds <= 0 or seconds > 8 or previous[1].date() != wall.date():
            return None
        return wall.date(), app, seconds


def totals(rows, today=None):
    today = today or dt.date.today()
    key = today.isoformat()
    return {'manual':sum(r[1] for r in rows if r[3]!='Application'), 'focus':sum(r[1] for r in rows if r[3]=='Focus'), 'auto':sum(r[1] for r in rows if r[3]=='Application'), 'today_manual':sum(r[1] for r in rows if r[0][:10]==key and r[3]!='Application'), 'today_auto':sum(r[1] for r in rows if r[0][:10]==key and r[3]=='Application')}


def safe_csv(value):
    return "'"+value if isinstance(value,str) and value.lstrip().startswith(('=','+','-','@','\t','\r','\n')) else value
