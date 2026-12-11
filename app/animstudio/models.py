"""Persistent model references and bounded, explicit installations."""
import hashlib
import json
from pathlib import Path
import shutil
import uuid
from cytools_core import CyToolError

APP=Path(__file__).resolve().parents[1]; ROOT=APP.parent; DATA=ROOT/'data'

def catalogue(): return json.loads((APP/'model-catalog.json').read_text('utf-8'))

def encoder_catalogue():
    try:return json.loads((APP/'encoder-catalog.json').read_text('utf-8'))
    except FileNotFoundError:return {}

def encoder_paths():
    try:return json.loads((DATA/'settings/text-encoder.json').read_text('utf-8'))
    except (OSError,ValueError):return {}

def encoder_status():
    entries=encoder_catalogue();paths=encoder_paths()
    required=('llama3-instruct','llm2vec-mntp','llm2vec-supervised')
    ready=all(key in entries and key in paths and complete(paths[key],entries[key],False) for key in required)
    return {'state':'Installed' if ready else 'Missing','components':list(entries),'paths':paths}

def resolve_encoder(hub=None):
    entries=encoder_catalogue();paths=encoder_paths();result={}
    for key in ('llama3-instruct','llm2vec-mntp','llm2vec-supervised'):
        if key not in entries:raise CyToolError('MissingTextEncoder','Install the authorized Llama / LLM2Vec text encoder in Installation.')
        entry=entries[key];path=Path(paths.get(key,str(DATA/'models'/key)))
        if not complete(path,entry):
            if hub is None:raise CyToolError('MissingTextEncoder','Install or repair the Llama / LLM2Vec text encoder in Installation.')
            verdict=hub.check(requirement(entry))
            if verdict.get('status')!='ready':raise CyToolError('ModelNotReady','Text encoder component '+key+': '+verdict.get('status','unknown'))
            path=hub.resolve_path(requirement(entry))
        result[key]=str(path)
    return result

def read_settings():
    try: return json.loads((DATA/'settings/models.json').read_text('utf-8'))
    except (OSError,ValueError): return {'references':{}}

def save_reference(model_id,path):
    value=read_settings(); value.setdefault('references',{})[model_id]=str(Path(path).resolve())
    folder=DATA/'settings'; folder.mkdir(parents=True,exist_ok=True)
    temp=folder/(uuid.uuid4().hex+'.tmp'); temp.write_text(json.dumps(value,indent=2),encoding='utf-8'); temp.replace(folder/'models.json')

def complete(path,entry,hashes=True):
    path=Path(path)
    for file in entry['files']:
        p=path/file['path']
        if not p.is_file() or p.stat().st_size!=file['size']: return False
        if hashes:
            with p.open('rb') as stream:
                if hashlib.file_digest(stream,'sha256').hexdigest()!=file['sha256']: return False
    return True

def package(entry):
    return {'identity':{'name':entry['name'],'repository':entry['repository'],'revision':entry['revision']},
            'classification':{'format':entry['format'],'modality':entry.get('modality','motion')},'entry':entry.get('entry',''),
            'files':[{k:f[k] for k in ('path','size','sha256')} for f in entry['files']]}

def requirement(entry):
    return {'repository':entry['repository'],'revision':entry['revision'],'format':entry['format'],
            'files':[{k:f[k] for k in ('path','size','sha256')} for f in entry['files']],'integrity':'hashes'}

def detected():
    refs=read_settings().get('references',{})
    for key,entry in catalogue().items():
        path=Path(refs.get(key,str(DATA/'models'/key)))
        if path.is_absolute() and complete(path,entry,False): yield {'root':str(path),'package':package(entry)}
    for key,entry in encoder_catalogue().items():
        path=Path(encoder_paths().get(key,str(DATA/'models'/key)))
        if path.is_absolute() and complete(path,entry,False):yield {'root':str(path),'package':package(entry)}

def resolve(model_id,hub=None):
    entry=catalogue()[model_id]; refs=read_settings().get('references',{})
    path=Path(refs.get(model_id,str(DATA/'models'/model_id)))
    if complete(path,entry): return path/entry['entry'] if entry.get('entry') else path
    if hub is not None:
        verdict=hub.check(requirement(entry))
        if verdict.get('status')=='ready': return hub.resolve_path(requirement(entry))
        if verdict.get('status')!='absent': raise CyToolError('ModelNotReady','Shared model is '+verdict.get('status','unknown'),details=verdict)
    raise CyToolError('MissingModel','Install '+entry['name']+' in Installation.',recoverable=True)

def status(hub=None):
    records=[]; refs=read_settings().get('references',{})
    for key,entry in catalogue().items():
        path=Path(refs.get(key,str(DATA/'models'/key))); ready=complete(path,entry,False)
        state='present-unverified' if ready else 'incomplete' if path.is_dir() and any(path.iterdir()) else 'absent'
        records.append({'id':key,**entry,'bytes':sum(f['size'] for f in entry['files']),
                        'local_state':state,'path':str(path)})
    service={'state':'not-connected'}
    if hub is not None:
        try: service=hub.status()
        except CyToolError as exc: service={'state':'unavailable','code':exc.code,'message':str(exc)}
    return {'models':records,'hub':service,'text_encoder':encoder_status(),'free_bytes':shutil.disk_usage(ROOT).free,
            'default_max_download_bytes':2*1024**3,'minimum_free_bytes':5*1024**3}

def install(context,params,hub,storage):
    entry=catalogue()[params['model']]; total=sum(f['size'] for f in entry['files'])
    if not params['license_accepted']: raise CyToolError('LicenseAcceptanceRequired','Read and accept the component license in Installation.')
    if total>params['max_download_bytes']: raise CyToolError('DownloadBudgetExceeded','The package exceeds the selected download budget.')
    if shutil.disk_usage(ROOT).free<total*2+5*1024**3: raise CyToolError('InsufficientDisk','Keep at least 5 GiB free after installation and staging.')
    try:
        verdict=hub.check(requirement(entry))
        if verdict.get('status')=='ready':
            path=hub.resolve_path(requirement(entry)); root=path.parent if entry.get('entry') else path
            save_reference(params['model'],root); return {'state':'Reused','path':str(path),'storage':'shared','bytes':0}
        if verdict.get('status')!='absent': raise CyToolError('ModelNotReady','Shared model is '+verdict.get('status','unknown'))
    except CyToolError as exc:
        if exc.code!='ServiceUnavailable' or params['storage']!='private': raise
        context.log('Hub unavailable. Explicit private installation selected; no shared absence assumed.',level='Warning')
    if params['storage']=='shared':
        if params['model']=='pose-lite':
            f=entry['files'][0]
            request={'url':f['url'],'filename':f['path'],'sha256':f['sha256']}
        else:request={'repository':entry['repository'],'revision':entry['revision'],'package':package(entry)}
        hub.wait(hub.install(request),cancellation=context.cancellation)
        if params['model']=='pose-lite':
            # Single-file URL installs have no repository identity. Verify and register
            # the complete package in place at the actual Hub-returned location.
            verdict=hub.check({'sha256':f['sha256'],'integrity':'hashes'})
            p=hub.resolve_path({'sha256':f['sha256'],'integrity':'hashes'})
            root=p.parent if p.is_file() else p
            hub.wait(hub.register_model(root,package(entry)),cancellation=context.cancellation)
        path=hub.resolve_path(requirement(entry)); root=path.parent if entry.get('entry') else path
        save_reference(params['model'],root); return {'state':'Installed','path':str(path),'storage':'shared','bytes':total}
    root=DATA/'models'/params['model']; root.mkdir(parents=True,exist_ok=True)
    for i,f in enumerate(entry['files']):
        context.cancellation.check()
        result=storage.download(f['url'],sha256=f['sha256'],size=f['size'],cancellation=context.cancellation,
                                progress=lambda received,size:context.progress(100*(i+received/max(1,size or f['size']))/len(entry['files']),currentStep='Downloading'))
        if result['state']!='Completed': raise CyToolError(result['state'],'Download did not complete',details=result)
        target=root/f['path']; target.parent.mkdir(parents=True,exist_ok=True)
        temp=target.with_name(target.name+'.'+uuid.uuid4().hex+'.tmp'); shutil.copyfile(result['path'],temp); temp.replace(target)
    if not complete(root,entry): raise CyToolError('IntegrityFailure','Installed package failed verification.')
    save_reference(params['model'],root); hub.local_models.start()
    return {'state':'Installed','path':str(root/entry['entry']) if entry.get('entry') else str(root),'storage':'private','bytes':total}
