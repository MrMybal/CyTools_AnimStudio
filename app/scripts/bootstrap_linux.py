"""Install the Linux GUI runtime from the bundled native Core wheel.

Requires a system Python 3.11/3.12. Does not install models, system packages or drivers.
"""
import argparse
import ctypes.util
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time
import venv

APP=Path(__file__).resolve().parents[1];ROOT=APP.parent
sys.path.insert(0,str(APP))
from animstudio.platforms import core_wheel,environment_root,interpreter,platform_id


def diagnose():
    libraries={name:ctypes.util.find_library(name) for name in ('curl','GL','X11','Xrandr','Xinerama','Xcursor','Xi','xkbcommon')}
    return {'platform':platform_id(),'python':sys.version.split()[0],
            'python_supported':sys.version_info[:2] in ((3,11),(3,12)),
            'libraries':libraries,'missing_libraries':[k for k,v in libraries.items() if not v],
            'runtime':str(interpreter()),'runtime_installed':interpreter().is_file(),
            'system_packages_modified':False,'models_downloaded':False}


def stop_owned(process):
    if process.poll() is not None:return
    os.killpg(process.pid,signal.SIGTERM)
    try:process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid,signal.SIGKILL);process.wait()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--repair',action='store_true')
    parser.add_argument('--gui',action='store_true')
    args=parser.parse_args()
    if sys.platform!='linux':raise RuntimeError('This installer requires Linux x86_64.')
    state=diagnose()
    if args.check:print(json.dumps(state));return
    if not state['python_supported']:raise RuntimeError('Use Python 3.11 or 3.12 for the pinned inference dependencies.')
    if state['missing_libraries']:
        raise RuntimeError('Missing Linux libraries: '+', '.join(state['missing_libraries'])+'. See app/Docs/Linux.md.')
    wheel=core_wheel()
    if shutil.disk_usage(ROOT).free<3*1024**3:raise RuntimeError('At least 3 GiB free required for the Linux GUI environment.')
    folder=environment_root();folder.parent.mkdir(parents=True,exist_ok=True)
    bundled=(folder/'animstudio-bundled.json').is_file()
    if folder.exists() and not (folder/'pyvenv.cfg').is_file() and not bundled:
        raise RuntimeError('The Linux runtime directory is not a private virtual environment. Preserve it and choose a fresh application directory.')
    log=ROOT/'data/logs/linux-setup.log';log.parent.mkdir(parents=True,exist_ok=True)
    pulse=None
    if args.gui and shutil.which('zenity') and (os.environ.get('DISPLAY') or os.environ.get('WAYLAND_DISPLAY')):
        pulse=subprocess.Popen(['zenity','--progress','--pulsate','--auto-close','--title=AnimStudio setup',
                                '--text=Installing the private Linux runtime. No models or drivers are installed.'],
                               stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,text=True)
    try:
        if not bundled:venv.EnvBuilder(with_pip=True,symlinks=True).create(folder)
        temporary=ROOT/'runtime/linux/tmp';temporary.mkdir(parents=True,exist_ok=True)
        env={**os.environ,'PIP_NO_CACHE_DIR':'1','PIP_KEYRING_PROVIDER':'disabled','TMPDIR':str(temporary)}
        command=[str(interpreter()),'-m','pip','install','--disable-pip-version-check','--no-cache-dir',
                 *(['--force-reinstall'] if args.repair else []),str(wheel),'-r',str(APP/'requirements.txt')]
        with log.open('a',encoding='utf-8') as stream:
            process=subprocess.Popen(command,stdout=stream,stderr=subprocess.STDOUT,env=env,start_new_session=True)
            try:
                while process.poll() is None:
                    if pulse and pulse.poll() is not None:
                        stop_owned(process);raise RuntimeError('Installation cancelled. Existing data and downloaded files are preserved.')
                    time.sleep(.2)
                if process.returncode:raise RuntimeError('Runtime installation failed. See '+str(log))
            except BaseException:
                stop_owned(process);raise
        subprocess.run([str(interpreter()),str(APP/'tool.py'),'describe'],check=True,stdout=subprocess.DEVNULL)
        (folder/'animstudio-ready.json').write_text(json.dumps({'platform':'Linux-x64','core':'0.15.1','python':state['python']}),encoding='utf-8')
        print(json.dumps({'state':'Installed',**state,'runtime_installed':True,'log':str(log)}))
    finally:
        if pulse:
            if pulse.stdin:
                try:pulse.stdin.close()
                except BrokenPipeError:pass
            try:pulse.wait(timeout=3)
            except subprocess.TimeoutExpired:pulse.terminate();pulse.wait()


if __name__=='__main__':
    try:main()
    except Exception as exc:
        print(str(exc),file=sys.stderr)
        if '--gui' in sys.argv and shutil.which('zenity'):
            subprocess.run(['zenity','--error','--title=AnimStudio setup','--text='+str(exc)],check=False)
        raise SystemExit(1)
