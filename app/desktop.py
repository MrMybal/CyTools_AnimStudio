"""Graphical entry point, with restart updates and persistent startup errors."""
from pathlib import Path
import sys
import traceback
ROOT=Path(__file__).resolve().parents[1]

def main():
    try:
        from animstudio.updates import apply_pending
        apply_pending()
        from gui import main as run
        run()
    except BaseException as exc:
        if isinstance(exc,SystemExit):raise
        path=ROOT/'data/logs/startup.log';path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('a',encoding='utf-8') as stream:stream.write(traceback.format_exc())
        if '--smoke-test' not in sys.argv and not any(a.startswith('--ui-test') or a.startswith('--smoke') for a in sys.argv) and sys.platform=='win32':
            import ctypes
            ctypes.windll.user32.MessageBoxW(None,str(exc)+'\n\n'+str(path),'CyTools_AnimStudio',0x10)
        elif sys.platform=='linux' and not any(a.startswith('--ui-test') or a.startswith('--smoke') for a in sys.argv):
            import shutil,subprocess
            if shutil.which('zenity'):
                subprocess.run(['zenity','--error','--title=CyTools_AnimStudio','--text='+str(exc)+'\n\n'+str(path)],check=False)
        raise

if __name__=='__main__':main()
