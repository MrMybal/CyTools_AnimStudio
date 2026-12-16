"""CyUI desktop workspace for skeletal animation authoring."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import sys
import time
import webbrowser
from imgui_bundle import hello_imgui,imgui as native,portable_file_dialogs as pfd
import cyui as c
import ui_common as common
from ui_common import tr,label
from tool import create_runtime,APP,ROOT
from animstudio.motion import load_motion
from animstudio.player import Player
from animstudio import models,updates
from linux_ui import configure_icons,load_fonts
configure_icons()

PAGES=[('Text to animation',c.icon.edit),('Video to animation',c.icon.photo),
       ('Edit animation',c.icon.repair),('Retarget animation',c.icon.link),
       ('Animation player',c.icon.play),('3D mesh',c.icon.view),
       ('Installation',c.icon.download),('Updates',c.icon.sync),
       ('Application log',c.icon.document),('Advanced operations',c.icon.code),('Options',c.icon.settings)]
PAGE_OP={'Text to animation':'text_to_animation','Video to animation':'video_to_animation',
         'Edit animation':'edit_animation','Retarget animation':'retarget_animation'}
LABELS={'prompt':'Motion description','engine':'Engine','duration_seconds':'Duration (seconds)','fps':'Output FPS','text_encoder_device':'Text encoder device',
        'seed':'Seed','device':'Compute device','in_place':'In-place animation','intensity':'Motion intensity',
        'steps':'Denoising steps','guidance':'Text guidance','video_file':'Video file','motion_file':'Animation file',
        'skeleton_file':'Target skeleton','start_seconds':'Start (seconds)','end_seconds':'End (seconds; 0 = full)',
        'smoothing_seconds':'Smoothing (seconds)','min_confidence':'Minimum confidence','speed':'Speed multiplier',
        'mirror':'Mirror left / right','loop_blend_seconds':'Loop blend (seconds)','joint_mapping':'Joint mapping','scale':'Position scale'}
TERMINAL=('Completed','Failed','Cancelled')

class Interface:
    def __init__(self,runtime,actor,session):
        self.runtime=runtime;self.actor=actor;self.session=session;self.page='Text to animation'
        self.current_operation='text_to_animation'
        self.values={op['id']:{k:v['default'] for k,v in op['inputSchema'].get('properties',{}).items() if 'default' in v} for op in runtime.descriptor['operations']}
        self.values['text_to_animation']['prompt']='A person walks forward.'
        if models.encoder_status()['state']=='Installed':
            try:compute=json.loads((ROOT/'data/settings/kimodo-compute.json').read_text('utf-8'))
            except (OSError,ValueError,KeyError):compute={'device':'cpu'}
            self.values['text_to_animation'].update(engine='kimodo',device=compute['device'],text_encoder_device=compute.get('text_encoder_device','auto'))
        self.values['video_to_animation']['video_file']=''
        self.values['edit_animation']['motion_file']=''
        self.values['retarget_animation'].update(motion_file='',skeleton_file='')
        self.job=None;self.opened_job=None;self.player=Player();self.error='';self.message='';self.frames=0
        self.executor=ThreadPoolExecutor(max_workers=2);self.future=None;self.pending=None;self.dialog=None
        self.model_status=None;self.model_job=None;self.model_index=0;self.license_accepted=False;self.private=False
        self.encoder_license_accepted=False
        self.reference='';self.download_budget=2.;self.config_path='';self.export_path='';self.open_path=''
        self.update_values=updates.settings();self.repo=self.update_values['repository'];self.auto_check=self.update_values['check_on_startup']
        self.last_poll=0.;self.source_pixels=None;self.probe_future=None;self.probed_path=''
        self.probe_job=None
        from advanced_ui import Panel
        self.advanced=Panel(runtime,actor)
        from mesh_viewer_ui import MeshPanel
        self.mesh=MeshPanel(runtime,ROOT)
        for flag,page in [('--ui-test-options','Options'),('--ui-test-models','Installation'),('--ui-test-logs','Application log'),('--ui-test-advanced','Advanced operations')]:
            if flag in sys.argv:self.page=page
        self.refresh_models()

    def parameters(self):
        op=PAGE_OP.get(self.page,self.current_operation)
        return {'operationId':op,'parameters':dict(self.values[op])}

    def restore(self,value):
        op=value['operationId']
        if op not in self.values:raise ValueError('Unknown configuration operation.')
        if op in ('install_model','install_kimodo_text_encoder'):raise ValueError('Installation acknowledgements cannot be loaded as generation settings.')
        self.values[op]=dict(value['parameters'])
        self.current_operation=op
        self.page=next((p for p,o in PAGE_OP.items() if o==op),'Advanced operations')

    def submit(self,operation=None,params=None):
        if self.job and self.job['state'] not in TERMINAL:return
        try:
            recipe=self.parameters();operation=operation or recipe['operationId'];params=params if params is not None else recipe['parameters']
            self.job=self.runtime.submit(self.actor,self.session,operation,params);self.error='';self.message=''
        except Exception as exc:self.error=str(exc)

    def refresh_models(self):
        self.model_job=self.runtime.submit(self.actor,self.session,'models_status',{})

    def browse(self,key,folder=False):
        self.dialog=pfd.select_folder(tr('Select folder'),'') if folder else pfd.open_file(tr('Open file'),'',[],pfd.opt.none)
        self.pending=key

    def poll(self):
        if self.dialog is not None and self.dialog.ready(0):
            result=self.dialog.result();self.dialog=None
            path=result[0] if isinstance(result,list) and result else result if isinstance(result,str) else ''
            if path:
                if isinstance(self.pending,tuple):self.values[self.pending[0]][self.pending[1]]=path
                else:setattr(self,self.pending,path)
            self.pending=None
        if self.future and self.future.done():
            try:
                result=self.future.result()
                if isinstance(result,dict) and 'rotations' in result:self.player.open(result)
                else:self.message=json.dumps(result,ensure_ascii=False,indent=2)
            except Exception as exc:self.error=str(exc)
            self.future=None
        if time.monotonic()-self.last_poll<.12:return
        self.last_poll=time.monotonic();self.mesh.poll();common.journal.poll()
        if self.probe_job:
            result=self.runtime.get_job(self.actor,self.probe_job['jobId'])
            if result['state'] in TERMINAL:self.source_pixels=result.get('outputs');self.probe_job=None
        if self.model_job:
            result=self.runtime.get_job(self.actor,self.model_job['jobId'])
            if result['state'] in TERMINAL:
                self.model_status=result.get('outputs');self.model_job=None
        if self.job:
            self.job=self.runtime.get_job(self.actor,self.job['jobId'])
            if self.job['state']=='Failed':self.error=self.job['error']['message']
            if self.job['state']=='Completed' and self.opened_job!=self.job['jobId']:
                self.opened_job=self.job['jobId'];out=self.job['outputs'];motion=out.get('motion_file')
                if motion:
                    self.future=self.executor.submit(load_motion,motion);self.open_path=motion
                    self.values['edit_animation']['motion_file']=motion;self.values['retarget_animation']['motion_file']=motion
                    self.mesh.open(out['glb_file']);self.page='Animation player'
                elif self.job['operationId'] in ('install_model','register_model_reference','install_kimodo_text_encoder','install_kimodo_engine'):self.refresh_models()
                else:self.message=json.dumps(out,ensure_ascii=False,indent=2)

    def field(self,op,key,spec):
        current=self.values[op].get(key,spec.get('default',''));name=LABELS.get(key,key)
        c.property(tr(name))
        if spec.get('x-cy-kind')=='File':
            native.set_next_item_width(max(c.dp(80),native.get_content_region_avail().x-c.dp(40)))
            _,self.values[op][key]=native.input_text('##'+key,str(current));native.same_line()
            if c.icon_button(c.icon.folder,tr('Browse')+'###'+key):self.browse((op,key))
        elif key=='prompt':
            _,self.values[op][key]=native.input_text_multiline('##prompt',str(current),(-1,c.dp(100)))
        elif key=='joint_mapping':
            text=json.dumps(current,ensure_ascii=False) if isinstance(current,dict) else current
            changed,text=native.input_text_multiline('##mapping',text,(-1,c.dp(90)))
            if changed:
                try:self.values[op][key]=json.loads(text)
                except ValueError:self.values[op][key]=text
        elif 'enum' in spec:
            options=spec['enum'];index=options.index(current) if current in options else 0
            names=[tr('Procedural presets (no AI)'),tr('Kimodo AI (optional)')] if key=='engine' else [str(x) for x in options]
            changed,index=native.combo('##'+key,index,names);self.values[op][key]=options[index]
            if changed and key=='engine':
                if options[index]=='procedural':self.values[op].update(device='cpu',text_encoder_device='auto',steps=50,guidance=2.)
                else:
                    self.values[op]['intensity']=1.
                    try:
                        compute=json.loads((ROOT/'data/settings/kimodo-compute.json').read_text('utf-8'))
                        self.values[op].update(device=compute['device'],text_encoder_device=compute.get('text_encoder_device','auto'))
                    except (OSError,ValueError,KeyError):pass
        elif spec['type']=='boolean':_,self.values[op][key]=c.toggle_switch('##'+key,bool(current))
        elif spec['type']=='integer':_,self.values[op][key]=native.input_int('##'+key,int(current))
        elif spec['type']=='number':_,self.values[op][key]=native.input_double('##'+key,float(current),0.,0.,'%.3f')
        else:_,self.values[op][key]=native.input_text('##'+key,str(current))

    def form(self):
        op=PAGE_OP[self.page];desc=self.runtime.operation(op);params=self.values[op]
        self.current_operation=op
        if op=='text_to_animation':
            c.text_dim(tr('Describe a motion, choose its timing, then generate.'))
            for i,preset in enumerate(['Walk','Run','Idle','Jump','Wave','Crouch']):
                if i:native.same_line()
                if c.button(label(preset)):params.update(prompt=preset.lower(),engine='procedural',device='cpu',text_encoder_device='auto',steps=50,guidance=2.)
        elif op=='video_to_animation':
            c.callout('info',tr('One visible person, full body. CPU capture; hip-centred motion.'))
            c.text_dim(tr('Source pixels and the actual decoded resolution appear in the report.'))
            source=params.get('video_file','')
            if source and source!=self.probed_path and self.probe_job is None and (not self.job or self.job['state'] in TERMINAL):
                self.probed_path=source;self.source_pixels=None
                if Path(source).is_file():
                    self.probe_job=self.runtime.submit(self.actor,self.session,'inspect_video',{'video_file':source})
            if self.source_pixels:
                v=self.source_pixels
                c.text_dim(tr('Source pixels')+f': {v["source_width"]} × {v["source_height"]}  |  '+tr('Pose processing')+f': {v["processed_width"]} × {v["processed_height"]}')
            else:c.text_faint(tr('Source dimensions unavailable or checking.'))
        elif op=='retarget_animation':c.callout('info',tr('Use a BVH or JSON target in metres. Map target joint names to source names.'))
        if c.begin_properties('##generation',170):
            for key,spec in desc['inputSchema']['properties'].items():
                if op=='text_to_animation':
                    if params.get('engine')=='procedural' and key in ('steps','guidance','device','text_encoder_device'):continue
                    if params.get('engine')=='kimodo' and key=='intensity':continue
                self.field(op,key,spec)
            c.end_properties()
        if op=='text_to_animation' and params['engine']=='procedural':
            c.text_faint(tr('Six authored keyword presets. This mode does not use a neural model.'))
        if op=='text_to_animation' and params['engine']=='kimodo':
            ready=self.model_status and self.model_status.get('text_encoder',{}).get('state')=='Installed'
            c.callout('info' if ready else 'warning',tr('Kimodo uses the installed local LLM2Vec encoder. Built with Meta Llama 3.' if ready else 'Install the Kimodo engine, motion model and authorized Llama / LLM2Vec encoder in Installation.'))
        active=self.job and self.job['state'] not in TERMINAL
        with c.scoped_disabled(bool(active)):
            if c.primary_button(label('Generate animation')):self.submit()
        native.same_line()
        if c.button(label('Save current configuration')):
            from generation_config import save,recipe
            import uuid
            path=ROOT/'data/configurations'/('animation-'+uuid.uuid4().hex[:8]+'.json')
            save(path,recipe(self.runtime.descriptor,op,params));self.message=str(path)

    def installation(self):
        if c.button(label('Refresh models')):self.refresh_models()
        native.same_line()
        if c.button(label('Synchronize local models')):self.submit('model_hub_sync',{})
        entries=list(models.catalogue().items());changed,self.model_index=native.combo(label('Model'),self.model_index,[e['name'] for _,e in entries])
        if changed:self.license_accepted=False
        key,entry=entries[self.model_index];size=sum(f['size'] for f in entry['files'])
        c.heading(entry['name'],2);c.text_dim(f'{size/1024**2:,.1f} MiB   |   {entry["license"]}')
        c.text_dim(tr('Free disk space')+f': {__import__("shutil").disk_usage(ROOT).free/1024**3:.1f} GiB')
        if c.button(label('Open official model page')):webbrowser.open(entry['source'])
        native.same_line()
        if c.button(label('Read model license')):webbrowser.open(entry['license_url'])
        _,self.license_accepted=native.checkbox(label('I have read and accept this model license'),self.license_accepted)
        _,self.private=native.checkbox(label('Explicit private installation'),self.private)
        _,self.download_budget=native.slider_float(label('Download limit (GiB)'),self.download_budget,.01,4.,'%.2f')
        if c.primary_button(label('Install / resume / repair')):
            self.submit('install_model',{'model':key,'storage':'private' if self.private else 'shared','license_accepted':self.license_accepted,'max_download_bytes':int(self.download_budget*1024**3)})
        c.text_faint(tr('Downloads keep at least 5 GiB free. No dataset or text encoder is downloaded implicitly.'))
        if c.begin_properties('##localreference',160):
            c.property(tr('Existing model folder'));_,self.reference=native.input_text('##reference',self.reference);c.end_properties()
        if c.button(label('Verify and reference local model')):self.submit('register_model_reference',{'model':key,'path':self.reference})
        if key=='kimodo-soma':
            c.callout('info',tr('Commercial SOMA model. Llama / LLM2Vec weights are installed separately after Hugging Face authorization.'))
            if c.button(label('Open Kimodo setup guide')):webbrowser.open('https://github.com/nv-tlabs/kimodo/blob/e1c219c99b4b94ba48be1fb6a1cbc64ecee4c954/docs/source/getting_started/installation.md')
            native.same_line()
            if c.button(label('Request Llama access')):webbrowser.open('https://huggingface.co/meta-llama/Meta-Llama-3-8B-Instruct')
            c.text_dim(tr('The text encoder runs offline inside the generation worker. No separate service is needed.'))
            if self.model_status:c.text_dim(tr('Text encoder')+': '+tr(self.model_status.get('text_encoder',{}).get('state','Missing')))
            if c.button(label('LLM2Vec official model and terms')):webbrowser.open('https://huggingface.co/McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp')
            _,self.encoder_license_accepted=native.checkbox(label('I have accepted the Meta Llama 3 and LLM2Vec terms'),self.encoder_license_accepted)
            if c.button(label('Install / repair authorized text encoder')):self.submit('install_kimodo_text_encoder',{'license_accepted':self.encoder_license_accepted})
            c.text_dim(tr('LoRA and arbitrary derived motion models are not supported.'))
            if c.button(label('Install optional Kimodo CPU engine')):self.submit('install_kimodo_engine',{})
            native.same_line()
            if c.button(label('Install Kimodo CUDA engine')):self.submit('install_kimodo_engine',{'device':'cuda'})
        if self.model_status:
            hub=self.model_status['hub'];c.text_dim(tr('Shared model service')+': '+str(hub.get('state',hub.get('status','unknown'))))
            if hub.get('message'):native.text_wrapped(str(hub['message']))
            for record in self.model_status['models']:
                native.text_wrapped(record['name']+' — '+tr(record['local_state']));native.text_disabled(record['path'])

    def update_panel(self):
        from animstudio import cyinstaller
        if cyinstaller.managed():
            c.text_dim(tr('Updates are managed by this copy of CyInstaller.'))
            native.text_wrapped(tr('Online updates require anonymously accessible release assets. Private repositories can distribute offline setups and portable archives.'))
            if c.button(label('Open CyInstaller update window')):
                try:cyinstaller.open_window()
                except Exception as exc:self.error=str(exc)
            return
        c.text_dim(tr('Application and engine updates have separate sources.'))
        if c.begin_properties('##updates',190):
            c.property(tr('Application GitHub repository'));_,self.repo=native.input_text('##repository',self.repo)
            c.property(tr('Check on startup'));_,self.auto_check=c.toggle_switch('##autocheck',self.auto_check);c.end_properties()
        if c.button(label('Save update settings')):self.submit('configure_updates',{'repository':self.repo,'check_on_startup':self.auto_check})
        if c.button(label('Check for updates')):self.submit('check_updates',{})
        native.same_line()
        if c.button(label('Download and stage update')):self.submit('stage_update',{})
        native.same_line()
        if c.button(label('Restore previous version')):self.submit('rollback_update',{})
        c.text_faint(tr('Updates activate at the next launch. Data and the previous application are preserved.'))

    def results(self):
        if not self.job:return
        state=self.job['state'];c.status_text('success' if state=='Completed' else 'accent',tr(state))
        if state not in TERMINAL:
            c.progress_bar(self.job['progress'].get('percent',0)/100,(-1,c.dp(6)))
            if c.button(label('Cancel')):self.runtime.cancel(self.actor,self.job['jobId'])
        out=self.job.get('outputs') or {}
        if 'motion_file' in out:
            native.text(f'{out["frames"]} '+tr('frames')+f'  |  {out["fps"]:g} fps  |  {out["joints"]} '+tr('joints'))
            if 'source_width' in out:c.text_dim(tr('Source pixels')+f': {out["source_width"]} × {out["source_height"]}  |  '+tr('Detected frames')+f': {out["detected_frames"]}/{out["decoded_frames"]}')
            if c.button(label('Open result folder')):
                if os.name=='nt':os.startfile(str(Path(out['motion_file']).parent))
                else:__import__('subprocess').Popen(['xdg-open',str(Path(out['motion_file']).parent)])
            native.same_line()
            if c.button(label('Export result bundle')):self.browse('export_path',True)
            if self.export_path and self.future is None:
                self.future=self.executor.submit(self.runtime.export_job,self.actor,self.job['jobId'],self.export_path);self.export_path=''

    def draw(self):
        self.frames+=1;self.poll();c.set_locale(common.preferences.values['language'])
        if native.is_key_pressed(native.Key.f1):
            try:
                from documentation import open_help
                open_help(self.page,common.preferences.values['language'])
            except Exception as exc:self.error=str(exc)
        if self.frames==1:common.apply_style()
        native.begin_child('##navigation',(c.dp(200),0),native.ChildFlags_.borders)
        c.sidebar_header('ANIMSTUDIO',self.runtime.descriptor['version']);c.sidebar_group(tr('WORKSPACE'))
        for i,(page,glyph) in enumerate(PAGES):
            if i==6:c.space(12);c.sidebar_group(tr('SYSTEM'))
            if c.sidebar_item(glyph,label(page),self.page==page):self.page=page
        c.space(12)
        if c.button(label('Help (F1)')):
            try:
                from documentation import open_help
                open_help(self.page,common.preferences.values['language'])
            except Exception as exc:self.error=str(exc)
        c.text_faint(tr('Local animation workspace'));native.end_child();native.same_line()
        native.begin_child('##content',(0,0));c.panel_header(tr(self.page),tr('Skeletons • motion • game-ready exports'))
        if self.page in PAGE_OP:self.form()
        elif self.page=='Animation player':
            if c.button(label('Open animation')):self.browse('open_path')
            native.same_line();_,self.open_path=native.input_text('##motionpath',self.open_path)
            native.same_line()
            if c.button(label('Load')) and self.future is None:self.future=self.executor.submit(load_motion,self.open_path)
            self.results();self.player.draw(tr,label)
        elif self.page=='3D mesh':self.mesh.draw(native,tr,label)
        elif self.page=='Installation':self.installation()
        elif self.page=='Updates':self.update_panel()
        elif self.page=='Options':
            common.options_panel()
            c.text_dim('MCP: '+getattr(self.runtime,'mcp_url',''))
            if c.button(label('Copy MCP address')):native.set_clipboard_text(getattr(self.runtime,'mcp_url',''))
        elif self.page in ('Application log','Advanced operations'):
            if native.begin_tab_bar('##technical'):
                if self.page=='Application log':common.journal.draw_tab()
                else:self.advanced.draw_tab()
                native.end_tab_bar()
        if self.page!='Animation player':self.results()
        if self.error:c.callout('error',self.error)
        if self.message:native.input_text_multiline('##message',self.message,(-1,c.dp(75)),native.InputTextFlags_.read_only)
        native.end_child();c.render_notifications()

    def close(self):
        self.executor.shutdown(wait=True,cancel_futures=True);self.mesh.close();self.advanced.close()

def main():
    runner=hello_imgui.RunnerParams();runner.app_window_params.window_title='CyTools_AnimStudio'
    runner.app_window_params.window_geometry.size=(1240,880)
    (ROOT/'data/settings').mkdir(parents=True,exist_ok=True);runner.ini_filename=str(ROOT/'data/settings/imgui.ini')
    runner.callbacks.load_additional_fonts=load_fonts
    test_language=next((a.split('=',1)[1] for a in sys.argv if a.startswith('--ui-test-language=')),None)
    if test_language in ('en','fr'):common.preferences.values['language']=test_language
    test_theme=next((a.split('=',1)[1] for a in sys.argv if a.startswith('--ui-test-theme=')),None)
    if test_theme in ('dark','light','classic'):common.preferences.values['theme']=test_theme
    with create_runtime(ROOT/'data/jobs') as runtime:
        from cytools_core.transports.http import make_server
        try:server=make_server(runtime,8797)
        except Exception:server=make_server(runtime,0)
        runtime.mcp_url=server.mcp_url
        actor=runtime.authenticate(runtime.create_client('CyUI',['filesystemExternal','network','manageResources'])['token'])
        session=runtime.create_session(actor,temporary=False)['sessionId'];interface=Interface(runtime,actor,session)
        page=next((a.split('=',1)[1] for a in sys.argv if a.startswith('--ui-test-page=')),None)
        if page in dict(PAGES):interface.page=page
        motion=next((a.split('=',1)[1] for a in sys.argv if a.startswith('--ui-test-motion=')),None)
        if motion:
            interface.player.open(load_motion(motion));interface.open_path=motion
            candidate=Path(motion).with_name('animation.glb')
            if candidate.is_file():interface.mesh.open(str(candidate))
        common.configure_generation(runtime,interface.parameters,interface.restore)
        common.journal.bind(runtime,actor)
        def draw():
            # Explicit closure bindings let the scaffold use this authenticated UI session.
            _=actor,runtime
            interface.draw()
            interface.mesh.check_test(runner)
            if '--ui-test-exit-on-complete' in sys.argv and interface.error:runner.app_shall_exit=True
            if '--ui-test-config' in sys.argv and interface.frames==5:
                from generation_config import save
                interface.current_operation='edit_animation';interface.page='Options'
                interface.values['edit_animation'].update(fps=60,speed=1.25,mirror=True)
                before=len(runtime.list_jobs(actor));value=common.current_recipe()
                assert value['operationId']=='edit_animation'
                path=ROOT/'data/reports/ui-configuration.json';save(path,value)
                interface.values['edit_animation']['fps']=24;common.load_current(path)
                assert interface.values['edit_animation']['fps']==60
                assert interface.values['edit_animation']['speed']==1.25
                assert len(runtime.list_jobs(actor))==before,'Loading a configuration started a job.'
            if '--smoke-generate' in sys.argv and interface.frames==5:interface.submit('text_to_animation',interface.values['text_to_animation'])
            if '--ui-test-exit-on-complete' in sys.argv and interface.job:
                terminal=interface.job['state'] in TERMINAL
                ready=interface.job['state']!='Completed' or (interface.player.motion is not None and interface.future is None and interface.player.frame>5)
                if terminal and ready:runner.app_shall_exit=True
            smoke=any(a in sys.argv for a in ('--smoke-test','--smoke-generate','--ui-test-options','--ui-test-models','--ui-test-logs','--ui-test-advanced'))
            frame_limit=int(next((a.split('=',1)[1] for a in sys.argv if a.startswith('--ui-test-frames=')),'90'))
            if smoke and interface.frames>frame_limit:runner.app_shall_exit=True
        common.bind_runtime(draw);runner.callbacks.show_gui=draw
        if interface.auto_check and interface.repo:interface.submit('check_updates',{})
        try:hello_imgui.run(runner)
        finally:
            interface.close();server.shutdown();server.server_close()
        if any(a.startswith('--smoke') or a.startswith('--ui-test') for a in sys.argv):
            from standalone_log import save_screenshot
            reports=ROOT/'data/reports';reports.mkdir(parents=True,exist_ok=True)
            suffix=interface.page.lower().replace(' ','-')+'-'+common.preferences.values['language']
            save_screenshot(reports/(suffix+'.png'),hello_imgui.final_app_window_screenshot())
            (reports/(suffix+'.json')).write_text(json.dumps({'page':interface.page,'frames':interface.frames,'error':interface.error,'player_frame':interface.player.frame,'job_state':interface.job['state'] if interface.job else None}),encoding='utf-8')

if __name__=='__main__':main()
