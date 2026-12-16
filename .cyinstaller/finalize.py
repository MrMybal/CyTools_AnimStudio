"""Assemble separately generated native release sets without GitHub Actions."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

ROOT=Path(__file__).resolve().parents[1]


def sha(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform-dir',action='append',type=Path,required=True)
    parser.add_argument('--destination',type=Path,required=True)
    parser.add_argument('--cyinstall',required=True)
    args=parser.parse_args();dest=args.destination.resolve()
    if dest.exists():raise ValueError('Use a new assembled release directory.')
    dest.mkdir(parents=True)
    version=json.loads((ROOT/'app/CyTool.json').read_text('utf-8'))['version']
    expected=re.compile(r'(cyinstall-(win|linux)-x64\.zip|CyTools_AnimStudio-'+re.escape(version)+r'-(win|linux)-x64(-portable|-portable-payload|-setup)?\.(zip|exe|run))$')
    for folder in args.platform_dir:
        if (folder/'cyinstaller.json').read_bytes()!=(ROOT/'.cyinstaller/cyinstaller.json').read_bytes():raise ValueError('Platform manifest differs from the release source.')
        for path in folder.iterdir():
            if not path.is_file() or not expected.fullmatch(path.name):continue
            target=dest/path.name
            if target.exists():raise ValueError('Duplicate release asset: '+path.name)
            try:os.link(path.resolve(),target)
            except OSError:shutil.copyfile(path,target)
    shutil.copyfile(ROOT/'.cyinstaller/cyinstaller.json',dest/'cyinstaller.json')
    subprocess.run([args.cyinstall,'release-manifest','--manifest',str(ROOT/'.cyinstaller/cyinstaller.json'),'--changelog',str(ROOT/'CHANGELOG.md'),'--version',version,'--assets',str(dest)],check=True)
    update=json.loads((dest/'update.json').read_text('utf-8'))
    if set(update['assets'])!={'win-x64','linux-x64'}:raise ValueError('Both platform sets are required.')
    for ref in [update['manifest'],*[ref for kinds in update['assets'].values() for ref in kinds.values()]]:
        path=dest/ref['file']
        if path.stat().st_size!=ref['size'] or sha(path)!=ref['sha256']:raise ValueError('Asset integrity mismatch: '+path.name)
    files=sorted(p for p in dest.iterdir() if p.is_file() and p.name!='SHA256SUMS.txt')
    (dest/'SHA256SUMS.txt').write_text(''.join(sha(p)+'  '+p.name+'\n' for p in files),encoding='utf-8')
    print(json.dumps({'version':version,'assets':len(files)+1,'directory':str(dest),'bytes':sum(p.stat().st_size for p in files)}))


if __name__=='__main__':main()
