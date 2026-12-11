"""Run the fixed engine installer under Core-owned process cancellation."""
import json
from pathlib import Path
import subprocess
import sys
from animstudio.platforms import interpreter

def main():
    request=json.loads(sys.stdin.read())
    p=request['parameters'];app=Path(__file__).resolve().parent
    if p.get('_installer')=='text-encoder':
        python=interpreter('kimodo-python',app.parent)
        command=[str(python),str(app/'scripts/install_text_encoder.py'),'--accept-license']
        result=subprocess.run(command,check=True,stdout=subprocess.PIPE,stderr=sys.stderr,text=True)
        output={'engine':'kimodo','component':'text-encoder',**json.loads(result.stdout)}
    else:
        command=[sys.executable,str(app/'scripts/install_kimodo.py'),'--device',p.get('device','cpu')]
        subprocess.run(command,check=True,stdout=sys.stderr,stderr=sys.stderr)
        output={'state':'Installed','engine':'kimodo','component':'engine',
                'device':p.get('device','cpu'),'weights_downloaded':False}
    sys.stdout.write(json.dumps(output))

if __name__=='__main__':main()
