"""Build a Linux source application package with the verified native SDK wheel.

No installed environments, models, cache, saved credentials or user data are included.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import tarfile

APP=Path(__file__).resolve().parents[1];ROOT=APP.parent
sys.path.insert(0,str(APP))
from animstudio.platforms import core_wheel


def build(root,destination):
    root=Path(root).resolve();destination=Path(destination).resolve()
    wheel=core_wheel(root,'Linux-x64')
    manifest=json.loads((root/'app/CyTool.json').read_text('utf-8'))
    version=manifest['version'];base='CyTools_AnimStudio-'+version+'-Linux-x64'
    destination.mkdir(parents=True,exist_ok=True)
    archive_path=destination/(base+'.tar.gz')
    files=[root/'CyTools_AnimStudio.sh',root/'LISEZ-MOI.md',wheel]
    if (root/'LICENSE').is_file():files.append(root/'LICENSE')
    for folder in ('app','LICENCES','Documentation'):
        for path in (root/folder).rglob('*'):
            if path.is_symlink():raise ValueError('Package source may not contain symbolic links: '+str(path))
            if not path.is_file() or any(p.startswith('.') or p=='__pycache__' for p in path.relative_to(root).parts):continue
            if path.suffix.lower() not in ('.py','.json','.md','.txt','.ttf','.otf','.glsl','.vert','.frag','.cpp','.h','.ps1','.cmd','.sh','.html','.js','.css','.png','.webp','.svg','.woff2'):continue
            files.append(path)
    def add_bytes(archive,name,content,mode=0o644):
        import io
        info=tarfile.TarInfo(base+'/'+name);info.size=len(content);info.mode=mode
        archive.addfile(info,io.BytesIO(content))
    with tarfile.open(archive_path,'w:gz') as archive:
        for path in sorted(set(files)):
            relative=path.relative_to(root).as_posix()
            content=path.read_bytes()
            if relative=='app/CyTool.json':
                value=json.loads(content);value['executable']='runtime/linux/python/bin/python app/tool.py'
                value['standaloneExecutable']='CyTools_AnimStudio.sh'
                content=(json.dumps(value,indent=2)+'\n').encode()
            if path.suffix=='.sh':content=content.replace(b'\r\n',b'\n')
            add_bytes(archive,relative,content,0o755 if path.suffix=='.sh' else 0o644)
        index=json.loads((wheel.parent/'core-wheels.json').read_text('utf-8'))
        add_bytes(archive,'runtime/packages/core-wheels.json',(json.dumps({'Linux-x64':index['Linux-x64']},indent=2)+'\n').encode())
        for name in ('data','runtime/linux'):
            info=tarfile.TarInfo(base+'/'+name);info.type=tarfile.DIRTYPE;info.mode=0o755;archive.addfile(info)
    digest=hashlib.sha256(archive_path.read_bytes()).hexdigest()
    result={'archive':str(archive_path),'size':archive_path.stat().st_size,'sha256':digest,
            'platform':'Linux-x64','version':version,'models_included':False,'environments_included':False,
            'requires':'Python 3.11/3.12 and Linux desktop libraries; see app/Docs/Linux.md.'}
    (destination/(archive_path.name+'.sha256')).write_text(digest+'  '+archive_path.name+'\n',encoding='utf-8')
    (destination/(base+'.json')).write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--destination',type=Path,default=ROOT/'runtime/releases')
    print(json.dumps(build(ROOT,parser.parse_args().destination)))
