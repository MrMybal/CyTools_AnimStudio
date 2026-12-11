"""Install the platform-specific private inference environment, without weights."""
from pathlib import Path
import argparse
import json
import os
import shutil
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'app'))
from animstudio.platforms import core_wheel,environment_root,interpreter
from animstudio.compute import engine_install_resources

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--device',choices=['cpu','cuda'],default='cpu')
    args=parser.parse_args()
    if shutil.disk_usage(ROOT).free<engine_install_resources({'device':args.device})['diskBytes']:
        raise RuntimeError('Insufficient free disk space for the private engine and its installation staging.')
    wheel=core_wheel(ROOT)
    envpath=environment_root('kimodo-python',ROOT)
    subprocess.run([sys.executable,'-m','venv',str(envpath)],check=True)
    python=interpreter('kimodo-python',ROOT)
    environment={**os.environ,'SKIP_MOTION_CORRECTION_IN_SETUP':'1','PIP_NO_CACHE_DIR':'1','PIP_KEYRING_PROVIDER':'disabled'}
    if sys.platform=='linux':
        temporary=ROOT/'runtime/linux/tmp';temporary.mkdir(parents=True,exist_ok=True)
        environment['TMPDIR']=str(temporary)
    def pip(*args):subprocess.run([str(python),'-m','pip','install','--no-build-isolation',*args],check=True,env=environment,stdout=sys.stderr,stderr=sys.stderr)
    pip('setuptools==77.0.3','wheel')
    pip('torch==2.6.0'+('+cu124' if args.device=='cuda' else '+cpu'),'--index-url','https://download.pytorch.org/whl/'+('cu124' if args.device=='cuda' else 'cpu'))
    pip(str(wheel),'numpy==1.26.4','scipy==1.15.3','hydra-core==1.3.2','einops==0.8.1','safetensors==0.7.0',
        'huggingface_hub==0.36.0','gradio_client==2.1.0','tqdm==4.67.3','transformers==4.44.2','peft==0.12.0','boto3','pydantic')
    pip('--no-deps','kimodo @ git+https://github.com/nv-tlabs/kimodo.git@e1c219c99b4b94ba48be1fb6a1cbc64ecee4c954')
    subprocess.run([str(python),'-c','from kimodo.model.loading import instantiate_from_dict; print("Kimodo engine imports verified")'],check=True,env=environment)
    result=subprocess.run([str(python),'-c','import json,torch; print(json.dumps({"torch":torch.__version__,"cuda":torch.cuda.is_available()}))'],
                          check=True,env=environment,capture_output=True,text=True)
    build=json.loads(result.stdout)
    if args.device=='cuda' and not build['cuda']:raise RuntimeError('The CUDA Torch build cannot access a compatible GPU.')
    settings=ROOT/'data/settings';settings.mkdir(parents=True,exist_ok=True)
    (settings/'kimodo-compute.json').write_text(json.dumps({'device':args.device,'build_verified':True,**build},indent=2)+'\n',encoding='utf-8')
    (envpath/'animstudio-ready.txt').write_text('kimodo-e1c219c\n'+args.device+'\n',encoding='utf-8')

if __name__=='__main__':main()
