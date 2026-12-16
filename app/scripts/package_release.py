"""Prepare a clean runnable payload with an independent, relocatable CPython.

Run on the matching OS. CyInstaller release consumes the resulting directory.
No installed virtual environment, user data or model weights are copied.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import urllib.request
import urllib.parse

ROOT=Path(__file__).resolve().parents[2]
PYTHON={
 'win-x64':('cpython-3.11.18+20261215-x86_64-pc-windows-msvc-install_only_stripped.tar.gz','6d08094757f2f7a0dc7bd6f64bdbd4cab2210c4ba203344cd496b1d506c0379e'),
 'linux-x64':('cpython-3.11.18+20261215-x86_64-unknown-linux-gnu-install_only_stripped.tar.gz','5f30d27b1b62ad31d6a229d8da25a8d331fecde5ee64f8aef0ed53be0dadd0a3')}


def archive(target,cache):
    name,digest=PYTHON[target];cache.mkdir(parents=True,exist_ok=True);path=cache/name
    if not path.is_file():
        url='https://github.com/astral-sh/python-build-standalone/releases/download/20261215/'+urllib.parse.quote(name)
        request=urllib.request.Request(url,headers={'User-Agent':'CyTools_AnimStudio-build'})
        with urllib.request.urlopen(request,timeout=60) as source,path.open('wb') as output:shutil.copyfileobj(source,output)
    with path.open('rb') as stream:actual=hashlib.file_digest(stream,'sha256').hexdigest()
    if actual!=digest:raise ValueError('Portable Python archive SHA-256 mismatch.')
    return path


def sanitize_runtime(python_root,target):
    python_root=Path(python_root).resolve()
    for path in python_root.rglob('*'):
        if not path.is_file():continue
        if path.suffix=='.pyc' or path.name=='direct_url.json' or (target=='win-x64' and path.parent==python_root/'Scripts' and path.suffix=='.exe'):
            path.unlink();continue
        if path.parent==python_root/'bin' and path.stat().st_size<100000:
            content=path.read_bytes()
            lines=content.splitlines(keepends=True)
            direct=content.startswith(b'#!') and b'python' in lines[0].lower()
            polyglot=len(lines)>2 and lines[0].strip()==b'#!/bin/sh' and lines[1].startswith(b"'''exec' ") and b'python' in lines[1].lower()
            if direct or polyglot:
                # POSIX/Python polyglot wrapper resolves this copy's interpreter.
                wrapper=b'#!/bin/sh\n\'\'\'exec\' "$(dirname "$0")/python" "$0" "$@"\n\' \'\'\'\n'
                path.write_bytes(wrapper+b''.join(lines[3:] if polyglot else lines[1:]))


def build(target,destination,cache):
    if (os.name=='nt')!=(target=='win-x64'):raise ValueError('Build each payload on its matching OS.')
    destination=Path(destination).resolve()
    if destination.exists():raise ValueError('Use a fresh payload directory; existing data is never deleted.')
    destination.mkdir(parents=True)
    # Only public application trees are inputs. Private data/runtime are not scanned.
    allowed={'.py','.json','.md','.txt','.ttf','.otf','.glsl','.vert','.frag','.cpp','.h','.ps1','.cmd','.sh','.html','.js','.css','.png','.webp','.svg','.woff2'}
    for folder in ('app','LICENCES','Documentation'):
        for source in (ROOT/folder).rglob('*'):
            relative=source.relative_to(ROOT)
            if source.is_symlink():raise ValueError('Application source links are not allowed.')
            if not source.is_file() or source.suffix.lower() not in allowed or any(p.startswith('.') or p=='__pycache__' for p in relative.parts):continue
            out=destination/relative;out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,out)
    for name in ('LICENSE','LISEZ-MOI.md','README.md','README.fr.md','VERSION.md','VERSION.fr.md'):
        shutil.copyfile(ROOT/name,destination/name)
    shutil.copytree(ROOT/'assets',destination/'assets')
    launch='CyTools_AnimStudio.exe' if target=='win-x64' else 'CyTools_AnimStudio.sh'
    shutil.copyfile(ROOT/launch,destination/launch)
    if target=='linux-x64':
        shell=destination/launch;shell.write_bytes(shell.read_bytes().replace(b'\r\n',b'\n'));shell.chmod(0o755)
    from importlib.util import spec_from_file_location,module_from_spec
    spec=spec_from_file_location('release_platforms',ROOT/'app/animstudio/platforms.py');platforms=module_from_spec(spec);spec.loader.exec_module(platforms)
    tag='Windows-x64' if target=='win-x64' else 'Linux-x64'
    wheel=platforms.core_wheel(ROOT,tag);packages=destination/'runtime/packages';packages.mkdir(parents=True)
    shutil.copyfile(wheel,packages/wheel.name)
    index=json.loads((wheel.parent/'core-wheels.json').read_text('utf-8'))
    (packages/'core-wheels.json').write_text(json.dumps({tag:index[tag]},indent=2)+'\n',encoding='utf-8')
    python_root=destination/('runtime/python' if target=='win-x64' else 'runtime/linux/python')
    python_root.mkdir(parents=True)
    with tarfile.open(archive(target,cache)) as bundle:
        for item in bundle.getmembers():
            name=Path(item.name)
            if not name.parts or name.parts[0]!='python' or '..' in name.parts:raise ValueError('Unexpected Python archive path.')
            relative=Path(*name.parts[1:]);out=python_root/relative
            if item.isdir():out.mkdir(parents=True,exist_ok=True);continue
            # Resolve archive-local links into regular files for CyInstaller ZIP relocation.
            if item.isfile() or item.issym() or item.islnk():
                out.parent.mkdir(parents=True,exist_ok=True)
                with bundle.extractfile(item) as source,out.open('wb') as output:shutil.copyfileobj(source,output)
                out.chmod(item.mode or 0o644)
            else:raise ValueError('Unsupported Python archive member.')
    if target=='linux-x64' and not (python_root/'bin/python').exists():
        shutil.copyfile(python_root/'bin/python3.11',python_root/'bin/python');(python_root/'bin/python').chmod(0o755)
    python=python_root/('python.exe' if target=='win-x64' else 'bin/python')
    environment={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PIP_NO_CACHE_DIR':'1','PIP_KEYRING_PROVIDER':'disabled','PYTHONNOUSERSITE':'1'}
    constraints=ROOT/'app'/('requirements-'+target+'.lock.txt')
    subprocess.run([str(python),'-m','pip','install','--no-compile','--disable-pip-version-check',str(packages/wheel.name),'-r',str(destination/'app/requirements.txt'),*(['-c',str(constraints)] if constraints.is_file() else [])],check=True,env=environment)
    sanitize_runtime(python_root,target)
    marker={'source':'astral-sh/python-build-standalone','release':'20261215','python':'3.11.18','sha256':PYTHON[target][1],'platform':target}
    (python_root/'animstudio-bundled.json').write_text(json.dumps(marker,indent=2)+'\n',encoding='utf-8')
    (destination/'app/distribution.json').write_text(json.dumps({'manager':'CyInstaller','format':1,'repository':'MrMybal/CyTools_AnimStudio'})+'\n',encoding='utf-8')
    (destination/'data').mkdir()
    print(json.dumps({'payload':str(destination),'platform':target,'bundled_python':marker}))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--platform',choices=list(PYTHON),required=True)
    parser.add_argument('--destination',type=Path);parser.add_argument('--download-only',action='store_true')
    args=parser.parse_args();cache=ROOT/'runtime/release-build/python-downloads'
    if args.download_only:print(archive(args.platform,cache))
    elif args.destination:build(args.platform,args.destination,cache)
    else:parser.error('--destination is required for a payload build')
