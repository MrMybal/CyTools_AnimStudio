"""Process adapter for this installation's own CyInstaller engine."""
import json
import os
from pathlib import Path
import signal
import subprocess

ROOT=Path(__file__).resolve().parents[2]
APP_ID='cy.tools.animstudio'
REPOSITORY='MrMybal/CyTools_AnimStudio'


def managed():
    return (ROOT/'app/distribution.json').is_file() or (ROOT/'_cyinstall/app-install.json').is_file()


def command(ui=False):
    folder=ROOT/'_cyinstall'
    name=('cyinstall-ui' if ui else 'cyinstall')+('.exe' if os.name=='nt' else '')
    executable=folder/name
    if not executable.is_file() or not executable.resolve().is_relative_to(ROOT.resolve()):
        raise RuntimeError('CyInstaller engine is missing. Repair this installation or restore its complete portable archive.')
    arguments=[str(executable)]
    marker=folder/'portable.json'
    if marker.is_file():
        value=json.loads(marker.read_text('utf-8'))
        if value.get('portable_format')!=1 or value.get('app_id')!=APP_ID:raise ValueError('Portable receipt identity mismatch.')
        arguments+=['--portable-dir',str(ROOT)]
    return arguments


def run(arguments,cancellation=None,progress=None):
    process=subprocess.Popen([*command(),'--json',*arguments],cwd=str(ROOT/'_cyinstall'),
        stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8',errors='replace',
        creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0,start_new_session=os.name!='nt')
    try:
        while True:
            if cancellation:cancellation.check()
            try:stdout,stderr=process.communicate(timeout=.2);break
            except subprocess.TimeoutExpired:pass
    except BaseException:
        if process.poll() is None:
            if os.name=='nt':process.terminate()
            else:os.killpg(process.pid,signal.SIGINT)
            try:process.communicate(timeout=10)
            except subprocess.TimeoutExpired:process.kill();process.communicate()
        raise
    events=[]
    for line in stdout.splitlines():
        try:events.append(json.loads(line))
        except ValueError:pass
    results=[event for event in events if event.get('type')=='result']
    if not results:raise RuntimeError('CyInstaller returned no result: '+stderr[-2000:])
    result=results[-1]
    if process.returncode not in (0,100,102):
        raise RuntimeError('CyInstaller: '+str(result.get('message') or result.get('error') or result.get('status') or process.returncode))
    if progress:progress(100)
    return result


def check():
    result=run(['check'])
    return {'state':'Available' if result.get('code') in (100,102) else 'UpToDate','manager':'CyInstaller','result':result}


def stage(cancellation=None,progress=None):
    result=run(['update','--download-only'],cancellation,progress)
    if result.get('code')!=102:return {'state':'UpToDate','manager':'CyInstaller','result':result}
    return schedule('update')


def schedule(action):
    command()
    if action=='rollback':
        process=detached(['maintenance'],ui=True)
        return {'state':'UserActionRequired','manager':'CyInstaller','pid':process.pid,'action':'rollback-in-maintenance'}
    path=ROOT/'data/settings/cyinstaller-pending.json';path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps({'action':action})+'\n',encoding='utf-8')
    return {'state':'RestartRequired','manager':'CyInstaller'}


def detached(arguments,ui=False):
    kwargs={'cwd':str(ROOT/'_cyinstall'),'stdin':subprocess.DEVNULL,'stdout':subprocess.DEVNULL,'stderr':subprocess.DEVNULL}
    if os.name=='nt':kwargs['creationflags']=subprocess.DETACHED_PROCESS|subprocess.CREATE_NEW_PROCESS_GROUP
    else:kwargs['start_new_session']=True
    return subprocess.Popen([*command(ui),*arguments],**kwargs)


def open_window():
    return detached(['update','ui','--wait-pid',str(os.getpid()),'--relaunch'],ui=True).pid


def apply_pending():
    path=ROOT/'data/settings/cyinstaller-pending.json'
    if not path.is_file():return
    value=json.loads(path.read_text('utf-8'))
    if value.get('action')=='update':
        detached(['update','--apply','--wait-pid',str(os.getpid()),'--relaunch'])
    elif value.get('action')=='rollback':
        # The maintenance window owns rollback and the user's normal close flow.
        detached(['maintenance'],ui=True)
        path.unlink();return
    else:raise ValueError('Invalid CyInstaller handoff action.')
    path.unlink()
    raise SystemExit(0)
