"""Bounded read-only Slurm/project lookup. Executed on MIS through SSH stdin."""
import pwd, os, sys, re, json, time, subprocess, stat
from pathlib import Path
def run(a):
    op=a['op']
    if op=='jobs':
        job=a.get('job','')
        if job and not re.fullmatch('[0-9]{1,12}',job):raise ValueError()
        args=['/usr/bin/squeue','-h','-o','%i|%u|%j|%T|%M|%L|%b|%N']
        args+=['-j',job] if job else ['-u',pwd.getpwuid(os.getuid()).pw_name]
        p=subprocess.run(args,capture_output=True,text=True,timeout=9)
        lines=p.stdout.splitlines()
        if job and not lines:
            p=subprocess.run(['/usr/bin/sacct','-X','-n','-P','-j',job,'-o','JobID,User,JobName,State,Elapsed,Timelimit,AllocTRES,NodeList'],capture_output=True,text=True,timeout=9)
            lines=p.stdout.splitlines()
        q=a.get('query','').casefold()
        return {'fields':'id|user|name|state|elapsed|time_left_or_limit|resources|nodes','rows':[s[:460] for s in lines if q in s.casefold()][:40]}
    root=(Path.home()/'personal').resolve(strict=True)
    rel=Path(a.get('path') or '.')
    deny={'home-data','credentials','secrets','run','container-home','node_modules','runtime','__pycache__','venv','wandb','browsers','tmp','dsh','npm','dist','build'}
    pat=re.compile(r'(password|passwd|secret|token|credential|private[_-]?key|id_rsa|id_ed25519|api[_-]?key|\.env$|\.pem$|\.key$|\.p12$|\.kube|\.netrc|\.sqlite)',re.I)
    def ok(s):return not s.startswith('.') and s not in deny and not pat.search(s)
    if rel.is_absolute() or not all(ok(p) for p in rel.parts):raise ValueError()
    target=root
    for part in rel.parts:
        target=target/part
        if target.is_symlink():raise ValueError()
    if not target.exists() or not target.resolve().is_relative_to(root):raise ValueError()
    allowed={'.md','.txt','.py','.sh','.sbatch','.slurm','.cpp','.cc','.hpp','.cu','.c','.rs','.go','.ts','.js','.tsx','.yaml','.yml','.toml','.log','.out','.err','.json','.rst','.csv','.tex'}
    def read(p):
        if p.suffix.lower() not in allowed and p.name not in {'README','Makefile','Dockerfile'}:return []
        if p.is_symlink() or not p.resolve().is_relative_to(root):return []
        with p.open('rb') as f:
            data=f.read(384000)
        if b'\0' in data:return []
        return data.decode('utf8','replace').splitlines()
    if op=='read':
        if not target.is_file():raise ValueError()
        start=max(1,min(15000,int(a.get('line',1))))
        lines=read(target)
        return {'path':str(rel),'first_line':start,'lines':[(str(i+1)+' '+lines[i][:550]) for i in range(start-1,min(len(lines),start+75))]}
    q=a['query'].casefold()
    text=a.get('mode')=='content'
    found=[];n=0;read_count=0;deadline=time.monotonic()+8
    todo=[(target,0)]
    while todo and len(found)<24 and n<2500 and read_count<220 and time.monotonic()<deadline:
        folder,depth=todo.pop(0)
        try:
            with os.scandir(folder) as entries:
                for f in entries:
                    n+=1
                    if n>2500 or read_count>=220 or len(found)>=24 or time.monotonic()>deadline:break
                    if not ok(f.name) or f.is_symlink():continue
                    p=Path(f.path)
                    if f.is_dir(follow_symlinks=False):
                        if depth<4:todo.append((p,depth+1))
                    elif not f.is_file(follow_symlinks=False):continue
                    if not text and q in f.name.casefold():found.append(str(p.relative_to(root)))
                    if text and p.suffix.lower() in allowed and f.is_file(follow_symlinks=False):
                        read_count+=1
                        try:
                            for i,s in enumerate(read(p)):
                                if q in s.casefold():
                                    found.append({'file':str(p.relative_to(root)),'line':i+1,'snippet':s[:320]})
                                    break
                        except OSError:continue
        except OSError:continue
    return {'root':'~/personal','hits':found,'visited':n,'bounded':True}
try:print(json.dumps(run(ARGS),ensure_ascii=False))
except Exception:print(json.dumps({'error':'Check project-relative path, permissions and search scope.'}))
