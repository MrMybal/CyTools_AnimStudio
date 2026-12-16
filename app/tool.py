"""One Core runtime for CyUI, CLI and native MCP."""
import json
from pathlib import Path
import sys
import threading
from cytools_core import Runtime,load_manifest,CyToolError
from cytools_core.workers import ProcessWorker
from cytools_core.transports.cli import run_cli
from cytools_core.shared_installation import InstallationStorage,register_operations
from cytools_core.model_hub import register_model_hub
from animstudio import models
from animstudio.platforms import interpreter,platform_id,relocate_private_engine
from animstudio.compute import neural_resources,engine_install_resources
APP=Path(__file__).resolve().parent; ROOT=APP.parent

class AnimRuntime(Runtime):
    def close(self,*args,**kwargs):
        result=super().close(*args,**kwargs)
        if hasattr(self,'model_hub'):self.model_hub.close()
        return result

def create_runtime(data_dir,**options):
    relocate_private_engine(ROOT)
    storage=InstallationStorage(ROOT);storage.apply_environment()
    manifest=load_manifest(APP/'CyTool.json')
    if platform_id()=='Windows-x64' and (ROOT/'runtime/python/python.exe').is_file():
        manifest['executable']='runtime/python/python.exe app/tool.py'
    if platform_id()=='Linux-x64':
        manifest['executable']='runtime/linux/python/bin/python app/tool.py'
        manifest['standaloneExecutable']='CyTools_AnimStudio.sh'
    runtime=AnimRuntime(manifest,data_dir,**options)
    runtime.configure_inputs(ROOT/'data/inputs',max_bytes=2*1024**3,fields={
        'video_to_animation':['video_file'],'inspect_video':['video_file'],'edit_animation':['motion_file'],
        'retarget_animation':['motion_file','skeleton_file'],'inspect_animation':['motion_file']})
    runtime.model_hub=register_model_hub(runtime,local_models=lambda:list(models.detected()))
    worker=ProcessWorker([sys.executable,str(APP/'worker.py')],cwd=str(APP),idle_timeout=3600)
    runtime.register_worker('animation',worker)
    engine_python=interpreter('kimodo-python',ROOT)
    neural_worker=ProcessWorker([str(engine_python),str(APP/'worker.py')],cwd=str(APP),idle_timeout=3600)
    runtime.register_worker('kimodo',neural_worker)
    def inference(operation):
        def handler(context,parameters):
            payload={**parameters,'_operation':operation}
            if operation=='video_to_animation':payload['_model_path']=str(models.resolve('pose-lite',runtime.model_hub))
            if operation=='text_to_animation' and parameters['engine']=='kimodo':
                payload['_model_path']=str(models.resolve('kimodo-soma',runtime.model_hub))
                payload['_encoder_paths']=models.resolve_encoder(runtime.model_hub)
            done=threading.Event()
            def monitor():
                previous=-1
                while not done.wait(.15):
                    try:
                        value=json.loads(context.path('progress.json').read_text('utf-8'))['percent']
                        if value!=previous:context.progress(value,currentStep='Processing');previous=value
                    except (OSError,ValueError,KeyError):pass
            thread=threading.Thread(target=monitor,daemon=True);thread.start()
            try:response=(neural_worker if parameters.get('engine')=='kimodo' else worker).run(context,payload)
            finally:done.set();thread.join()
            if not response.get('ok'):raise CyToolError(response['error']['code'],response['error']['message'],recoverable=True)
            context.progress(100,currentStep='Completed');return response['result']
        return handler
    def estimate(p,backend,model):
        disk=128*1024**2
        for key in ('video_file','motion_file','skeleton_file'):
            if p.get(key):
                try:disk+=Path(p[key]).stat().st_size
                except OSError:pass
        neural=p.get('engine')=='kimodo'
        resources=neural_resources(p) if neural else {'ramBytes':1024**3,'cpuThreads':2,'vramBytes':{}}
        return {**resources,'diskBytes':disk}
    for op in ('text_to_animation','video_to_animation','edit_animation','retarget_animation','inspect_animation','inspect_video'):
        runtime.register(op,inference(op),estimate=estimate)
    runtime.register('models_status',lambda c,p:models.status(runtime.model_hub))
    runtime.register('install_model',lambda c,p:models.install(c,p,runtime.model_hub,storage))
    def reference(c,p):
        path=Path(p['path']).resolve();entry=models.catalogue()[p['model']]
        if path.is_relative_to(runtime.root/'Workspaces') or path.is_relative_to(ROOT/'data/inputs'):
            raise CyToolError('TemporaryModelPath','Models must use a persistent location outside task inputs and workspaces.')
        if not models.complete(path,entry):raise CyToolError('IncompatibleModel','The complete package does not match the pinned model.')
        models.save_reference(p['model'],path);runtime.model_hub.local_models.start()
        return {'state':'Registered','path':str(path),'model':p['model']}
    runtime.register('register_model_reference',reference)
    from animstudio import updates
    runtime.register('check_updates',lambda c,p:updates.check())
    runtime.register('stage_update',lambda c,p:updates.stage(updates.check(),c.cancellation))
    runtime.register('rollback_update',lambda c,p:updates.request_rollback())
    def configure_updates(c,p):
        updates.configure(p['repository'],p['check_on_startup']);return {'state':'Saved',**updates.settings()}
    runtime.register('configure_updates',configure_updates)
    installer=ProcessWorker([sys.executable,str(APP/'install_worker.py')],cwd=str(APP),idle_timeout=3600)
    runtime.register_worker('engine-installer',installer)
    runtime.register('install_kimodo_engine',lambda c,p:installer.run(c,p),estimate=lambda p,b,m:engine_install_resources(p))
    def install_encoder(c,p):
        if not p['license_accepted']:raise CyToolError('LicenseAcceptanceRequired','Accept the Meta Llama 3 and LLM2Vec model terms before installation.')
        result=installer.run(c,{'_installer':'text-encoder'})
        runtime.model_hub.local_models.start()
        return result
    runtime.register('install_kimodo_text_encoder',install_encoder)
    register_operations(runtime,ROOT)
    from cytools_core.communication import register_operations as communication
    communication(runtime)
    return runtime

if __name__=='__main__':
    argv=sys.argv[1:]
    if '--data-dir' not in argv:argv=['--data-dir',str(ROOT/'data/jobs'),*argv]
    raise SystemExit(run_cli(create_runtime,argv))
