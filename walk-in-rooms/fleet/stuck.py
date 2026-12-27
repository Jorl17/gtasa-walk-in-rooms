"""Every running builder, how long it runs and since when it has written nothing.   python stuck.py
The command line of a builder does not have its folder, so we match the start of the program with the start.txt of the folders."""
import json,os,subprocess,time
F=os.path.dirname(os.path.abspath(__file__)); now=time.time()
out=subprocess.run(['powershell','-NoProfile','-Command',"Get-Process agy -ErrorAction SilentlyContinue | % { '{0} {1}' -f $_.Id,([DateTimeOffset]$_.StartTime).ToUnixTimeSeconds() }"],capture_output=True,text=True).stdout.split('\n')
S=[(int(open(F+'/'+n+'/start.txt').read()),n) for n in os.listdir(F) if os.path.exists(F+'/'+n+'/start.txt')]
P=[tuple(map(int,l.split())) for l in out if l.strip()]; print(len(P),'builders run')
for pid,t in P:
    c=[(t-s,n) for s,n in S if -5<t-s<240]; n=min(c)[1] if c else '?'
    last=max((os.path.getmtime(os.path.join(r,f)) for r,_,fs in os.walk(F+'/'+n) for f in fs if '__pycache__' not in r),default=t) if c else t
    q=(now-last)/60; print(pid,n,'runs %d min, quiet for %d min%s'%((now-t)/60,q,'  <-- STUCK?' if q>6 else ''))
