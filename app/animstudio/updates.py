"""GitHub release staging with confinement, restart activation and rollback."""
import hashlib
import json
from pathlib import Path,PurePosixPath
import re
import shutil
import stat
import urllib.request
import uuid
import zipfile
from cytools_core import CyToolError
from cytools_core.downloads import DownloadManager
from .models import ROOT,APP
from .platforms import platform_id
from . import cyinstaller

TOOL_ID='cy.tools.animstudio';ABI='python311-core0.15'

def settings():
    try:return json.loads((ROOT/'data/settings/updates.json').read_text('utf-8'))
    except (OSError,ValueError):return {'repository':'','check_on_startup':False}

def configure(repository,automatic=False):
    if repository and not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',repository):raise ValueError('Use GitHub owner/repository.')
    path=ROOT/'data/settings/updates.json';path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps({'repository':repository,'check_on_startup':bool(automatic)}),encoding='utf-8')

def read_json_url(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'Accept':'application/vnd.github+json','User-Agent':'CyTools_AnimStudio'}),timeout=15) as response:
        data=response.read(1024**2+1)
    if len(data)>1024**2:raise ValueError('Release metadata exceeds 1 MiB.')
    return json.loads(data)

def check():
    if cyinstaller.managed():return cyinstaller.check()
    repo=settings()['repository']
    if not repo:return {'state':'NotConfigured','message':'Configure the application GitHub repository.'}
    release=read_json_url('https://api.github.com/repos/'+repo+'/releases/latest')
    target=platform_id();assets=release.get('assets',[])
    asset=next((x for x in assets if x['name']=='animstudio-release-'+target+'.json'),None)
    if asset is None:asset=next((x for x in assets if x['name']=='animstudio-release.json'),None)
    if not asset:raise ValueError('Release lacks animstudio-release.json.')
    metadata=read_json_url(asset['browser_download_url'])
    if metadata.get('toolId')!=TOOL_ID or metadata.get('runtimeAbi')!=ABI:raise ValueError('Release Tool identity or runtime ABI mismatch.')
    if metadata.get('platform')!=target:raise ValueError('Release platform mismatch.')
    archive=next((x for x in release['assets'] if x['name']==metadata['archive']),None)
    if not archive or not re.fullmatch('[a-f0-9]{64}',metadata.get('sha256','')):raise ValueError('Release archive or SHA-256 missing.')
    if metadata['size']!=archive['size'] or not 1<=metadata['size']<=2*1024**3:raise ValueError('Release size invalid.')
    return {'state':'Available','version':metadata['version'],'metadata':metadata,'url':archive['browser_download_url'],'repository':repo}

def extract(archive,destination,metadata):
    destination=Path(destination).resolve();destination.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(archive) as z:
        members=z.infolist()
        if len(members)>5000 or sum(m.file_size for m in members)>2*1024**3:raise ValueError('Release extraction budget exceeded.')
        names={m.filename for m in members}
        if not {'app/CyTool.json','app/desktop.py','app/requirements.txt'}<=names:raise ValueError('Release lacks mandatory application files.')
        for m in members:
            path=PurePosixPath(m.filename)
            if '\\' in m.filename or path.is_absolute() or '..' in path.parts or not path.parts or path.parts[0]!='app':
                raise ValueError('Release may contain app/ only, with confined paths.')
            if any(':' in p or p.endswith(('.', ' ')) for p in path.parts) or stat.S_ISLNK(m.external_attr>>16):
                raise ValueError('Unsafe release archive member.')
            if not (destination/Path(*path.parts)).resolve().is_relative_to(destination):raise ValueError('Release path escaped staging.')
        z.extractall(destination)
    manifest=json.loads((destination/'app/CyTool.json').read_text('utf-8'))
    if manifest.get('id')!=TOOL_ID or manifest.get('version')!=metadata['version']:raise ValueError('Staged manifest identity/version differs.')
    if not (destination/'app/desktop.py').is_file():raise ValueError('Release lacks desktop entry point.')
    current=APP/'requirements.txt'; staged=destination/'app/requirements.txt'
    if not staged.is_file() or hashlib.sha256(staged.read_bytes()).digest()!=hashlib.sha256(current.read_bytes()).digest():
        raise ValueError('This updater requires identical dependencies. Install dependency-changing releases into a separate private runtime.')
    return destination/'app'

def stage(release,cancellation=None,progress=None):
    if cyinstaller.managed():return cyinstaller.stage(cancellation,progress)
    if release.get('state')!='Available':raise CyToolError('UpdateNotConfigured','Configure an application GitHub release repository first.')
    folder=ROOT/'runtime/updates';folder.mkdir(parents=True,exist_ok=True)
    meta=release['metadata']
    if release['repository']!=settings()['repository']:raise ValueError('Configured update source changed.')
    if shutil.disk_usage(folder).free<meta['size']*3+5*1024**3:raise ValueError('Insufficient free disk for update and rollback.')
    result=DownloadManager(folder).download('release.zip',release['url'],sha256=meta['sha256'],size=meta['size'],cancellation=cancellation,progress=progress)
    stage_id=uuid.uuid4().hex;target=folder/stage_id
    extract(result['path'],target,meta)
    value={'stage':stage_id,'version':meta['version'],'previous':uuid.uuid4().hex}
    (folder/'pending.json').write_text(json.dumps(value),encoding='utf-8')
    return {'state':'RestartRequired','version':meta['version']}

def _apply_pending():
    folder=ROOT/'runtime/updates';pending=folder/'pending.json'
    if not pending.is_file():return
    value=json.loads(pending.read_text('utf-8'))
    for key in ('stage','previous'):
        if not re.fullmatch('[a-f0-9]{32}',value[key]):raise ValueError('Invalid pending update path.')
    source=folder/value['stage']/'app';previous=folder/value['previous']
    # This runs before desktop imports and before any runtime or worker starts.
    if not source.is_dir():raise ValueError('Staged application is missing.')
    APP.rename(previous)
    try:source.rename(APP)
    except BaseException:previous.rename(APP);raise
    (folder/'rollback.json').write_text(json.dumps({'previous':value['previous']}),encoding='utf-8');pending.unlink()

def apply_pending():
    if cyinstaller.managed():return cyinstaller.apply_pending()
    if not (ROOT/'runtime/updates/pending.json').is_file():return
    from cytools_core.storage import RuntimeLock
    folder=ROOT/'data/jobs';folder.mkdir(parents=True,exist_ok=True)
    lock=RuntimeLock(folder/'runtime.lock.sqlite3')
    try:_apply_pending()
    finally:lock.close()

def request_rollback():
    if cyinstaller.managed():return cyinstaller.schedule('rollback')
    folder=ROOT/'runtime/updates';value=json.loads((folder/'rollback.json').read_text('utf-8'));prev=value['previous']
    if not re.fullmatch('[a-f0-9]{32}',prev) or not (folder/prev).is_dir():raise ValueError('Previous application unavailable.')
    stage_id=uuid.uuid4().hex;stage=folder/stage_id;stage.mkdir()
    shutil.copytree(folder/prev,stage/'app')
    manifest=json.loads((stage/'app/CyTool.json').read_text('utf-8'))
    (folder/'pending.json').write_text(json.dumps({'stage':stage_id,'version':manifest['version'],'previous':uuid.uuid4().hex}),encoding='utf-8')
    return {'state':'RestartRequired','version':manifest['version']}
