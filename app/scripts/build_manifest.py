"""Build the portable business contract. No models or UI are imported."""
import json
from pathlib import Path
APP=Path(__file__).resolve().parents[1]

def scalar(kind,description,default=None,**bounds):
    value={'type':kind,'description':description,**bounds}
    if default is not None:value['default']=default
    return value

def file_field(description):return scalar('string',description+' Absolute local paths are imported automatically into the task.',minLength=1,**{'x-cy-kind':'File'})

def inputs(properties,required=()):return {'type':'object','properties':properties,'required':list(required),'additionalProperties':False}

def operation(id,name,description,properties,required=(),output=None,permissions=(),heavy=True):
    result={'id':id,'name':name,'description':description,'inputSchema':inputs(properties,required),
            'outputSchema':output or {'type':'object'},'outputs':[],
            'resourceRequirements':{'ramBytes':128*1024**2,'cpuThreads':1},'supportedBackends':[],
            'permissions':list(permissions),'canRunAsync':True,'canCancel':True,'supportsProgress':True}
    if heavy:result['exclusiveGroups']=['animation-engine']
    return result

path_output={k:{'type':'string','x-cy-kind':'File','description':d} for k,d in {
    'motion_file':'Versioned skeletal motion JSON, metres/Y-up, XYZW local quaternions.',
    'bvh_file':'BVH skeletal animation, metre offsets, intrinsic ZXY rotations.',
    'glb_file':'Self-contained glTF 2.0 animated skin with a bone preview mesh.',
    'report_file':'JSON provenance, quality limits and execution report.'}.items()}
output={'type':'object','properties':{**path_output,'frames':{'type':'integer'},'fps':{'type':'number'},
        'joints':{'type':'integer'},'duration_seconds':{'type':'number'}},
        'required':[*path_output,'frames','fps','joints','duration_seconds']}
fps=scalar('integer','Output frames per second.',30,enum=[24,25,30,50,60])
ops=[]
text=operation('text_to_animation','Text to animation',
    'Create game skeletal animation from text. Procedural is a six-preset keyword authoring engine, not AI. Kimodo uses a separately installed commercial model and offline Llama 3 / LLM2Vec encoder in its private worker.',
    {'prompt':scalar('string','English prompt for Kimodo; one walk/run/idle/jump/wave/crouch keyword (EN/FR) for procedural.',minLength=1,maxLength=4000,**{'x-cy-kind':'MultilineString'}),
     'engine':scalar('string','Actual generation engine; never silently falls back.', 'procedural',enum=['procedural','kimodo']),
     'duration_seconds':scalar('number','Requested clip duration in seconds; Kimodo maximum 10.',3.,minimum=.2,maximum=30),
     'fps':fps,'seed':scalar('integer','Random seed applied to the selected engine.',42,minimum=0,maximum=2147483647),
     'device':scalar('string','Applied compute device. Procedural is CPU only; CUDA requires a compatible private Torch build.','cpu',enum=['cpu','cuda']),
     'text_encoder_device':scalar('string','Kimodo text encoder placement. Auto follows the motion generator device. CPU keeps the full encoder in RAM and needs less VRAM.','auto',enum=['auto','cpu','cuda']),
     'in_place':scalar('boolean','Remove horizontal root translation from the result.',True),
     'intensity':scalar('number','Procedural motion amplitude; not applied by Kimodo.',1.,minimum=.1,maximum=1.5),
     'steps':scalar('integer','Kimodo DDIM denoising steps.',50,minimum=1,maximum=200),
     'guidance':scalar('number','Kimodo text classifier-free guidance.',2.,minimum=0,maximum=10)},('prompt',),output)
text['inputSchema']['allOf']=[
    {'if':{'properties':{'engine':{'const':'procedural'}}},'then':{'properties':{'device':{'const':'cpu'},'text_encoder_device':{'const':'auto'},'steps':{'const':50},'guidance':{'const':2}}}},
    {'if':{'properties':{'engine':{'const':'kimodo'}},'required':['engine']},'then':{'properties':{'duration_seconds':{'maximum':10},'intensity':{'const':1}}}}]
ops.append(text)
ops.append(operation('video_to_animation','Video to animation',
    'Capture one human from a local video using MediaPipe Pose Lite on CPU; recover joint swing, preserve bone lengths and export hip-centred motion. No camera-space root travel, facial motion or fingers.',
    {'video_file':file_field('Input MP4/AVI/MOV/WebM video, at most 2 GiB.'),'fps':fps,
     'start_seconds':scalar('number','First source time in seconds.',0.,minimum=0,maximum=86400),
     'end_seconds':scalar('number','Last source time; zero uses the end. Selected range maximum 120 seconds.',0.,minimum=0,maximum=86400),
     'smoothing_seconds':scalar('number','Gaussian smoothing sigma in seconds, zero disables.',.06,minimum=0,maximum=.5),
     'min_confidence':scalar('number','Detection, presence, tracking and per-frame confidence threshold.',.5,minimum=.1,maximum=.99)},('video_file',),output))
ops.append(operation('edit_animation','Edit animation','Crop, resample, change speed, mirror or blend the end into the first pose for a game animation loop.',
    {'motion_file':file_field('BVH or cytools-motion JSON.'),'fps':fps,
     'start_seconds':scalar('number','First time in seconds.',0.,minimum=0),
     'end_seconds':scalar('number','Last time in seconds; zero uses the end.',0.,minimum=0),
     'speed':scalar('number','Playback speed multiplier.',1.,minimum=.1,maximum=4),
     'mirror':scalar('boolean','Reflect X and swap matching Left/Right joint names.',False),
     'in_place':scalar('boolean','Keep horizontal root position fixed.',False),
     'loop_blend_seconds':scalar('number','Blend the final interval to the first pose; zero disables.',0.,minimum=0,maximum=2)},('motion_file',),output))
ops.append(operation('retarget_animation','Retarget animation','Transfer observed joint directions to a target BVH/JSON skeleton while retaining target bone lengths. Swing retargeting estimates twist; inspect before game import.',
    {'motion_file':file_field('Source BVH or motion JSON.'),'skeleton_file':file_field('Target BVH or skeleton JSON with names, parents, offsets in metres.'),
     'joint_mapping':{'type':'object','description':'Target joint name to source joint name. Empty uses exact names.','additionalProperties':{'type':'string'},'default':{}},
     'scale':scalar('number','Source position scale, including root motion; use 0.01 for centimetres.',1.,minimum=.001,maximum=100)},('motion_file','skeleton_file'),output))
ops.append(operation('inspect_animation','Inspect animation','Read verified motion dimensions, skeleton, FPS, units and provenance.',
    {'motion_file':file_field('BVH or motion JSON to inspect.')},('motion_file',)))
ops.append(operation('inspect_video','Inspect source video','Read actual source dimensions, FPS, duration and planned bounded pose-processing dimensions without running pose inference.',
    {'video_file':file_field('Local source video.')},('video_file',)))
ops.append(operation('models_status','Models and storage','List exact model packages, local presence, Hub availability, disk free space and download limits.',{},heavy=False))
ops.append(operation('install_model','Install model','Explicit bounded, hash-verified model install/reuse. Shared installation uses native CyModelHub. Private is an explicit choice, never an automatic fallback.',
    {'model':scalar('string','Pinned package ID.','pose-lite',enum=['pose-lite','kimodo-soma']),
     'storage':scalar('string','Shared model store or explicit private install.','shared',enum=['shared','private']),
     'license_accepted':scalar('boolean','Personal acknowledgement of the linked model license; never implied by configuration loading.',False),
     'max_download_bytes':scalar('integer','Hard model package download budget in bytes.',2*1024**3,minimum=1,maximum=4*1024**3)},
    permissions=['network','filesystemExternal']))
ops.append(operation('register_model_reference','Reference local model','Verify every file against the pinned model package and register its persistent directory in place; no weights are copied or imported into a task.',
    {'model':scalar('string','Compatible exact model.','pose-lite',enum=['pose-lite','kimodo-soma']),
     'path':scalar('string','Persistent absolute package directory, not an input artifact.',minLength=1)},('path',),permissions=['filesystemExternal']))
ops.append(operation('check_updates','Check application update','Check the configured application GitHub release; never uses an engine repository implicitly.',{},permissions=['network'],heavy=False))
ops.append(operation('stage_update','Stage application update','Download and verify the configured application update, ready for restart; preserve data and previous version.',{},permissions=['network','filesystemExternal']))
ops.append(operation('rollback_update','Restore previous version','Stage the previous application version for the next launch; data is preserved.',{},permissions=['filesystemExternal']))
ops.append(operation('configure_updates','Configure application updates','Save the application GitHub repository and optional startup checking; no publication is performed.',
    {'repository':scalar('string','GitHub owner/repository. Empty disables checks.',''),
     'check_on_startup':scalar('boolean','Check on application startup.',False)},permissions=['filesystemExternal'],heavy=False))
ops.append(operation('install_kimodo_engine','Install optional Kimodo engine','Create a private CPU or CUDA Python environment with pinned inference dependencies. Downloads no model weights, gated encoder, driver or dataset.',
    {'device':scalar('string','PyTorch build to install in the private engine environment.','cpu',enum=['cpu','cuda'])},permissions=['network','filesystemExternal']))
ops.append(operation('install_kimodo_text_encoder','Install authorized Llama / LLM2Vec encoder','Explicit persistent private installation of the pinned Llama 3 base and two LLM2Vec adapters. Uses stored Hugging Face login, verifies hashes and reuses exact shared Hub references when available. No secrets in operation parameters.',
    {'license_accepted':scalar('boolean','Personally accepted Meta Llama 3 / LLM2Vec terms. Hugging Face access must already be granted.',False)},permissions=['network','filesystemExternal']))
ops[-1]['resourceRequirements']={'ramBytes':1024**3,'diskBytes':17*1024**3,'cpuThreads':2}
manifest={'schemaVersion':1,'protocolVersion':'1.0','id':'cy.tools.animstudio','name':'CyTools_AnimStudio','version':'0.3.0',
          'description':'Skeletal animation authoring: text, single-person video capture, retarget, edit and BVH/glTF export.',
          'vendor':'Cyberalien','author':'Cyberalien','license':'MIT','categories':['animation','3d','game-development'],
          'repository':'https://github.com/MrMybal/CyTools_AnimStudio',
          'documentation':'Documentation/Documentation.html',
          'tags':['motion','bvh','gltf','mocap','skeleton','text-to-animation','video-to-animation'],
          'executable':'runtime/python/Scripts/python.exe app/tool.py','standaloneExecutable':'CyTools_AnimStudio.exe',
          'interfaces':['ImGui','CLI','JSONL','HTTP','MCP'],'capabilities':['jobs','cancellation','progress','task-files'],
          'platforms':[{'os':name,'architecture':arch,'status':status,'computeBackends':['CPU','CUDA'] if name in ('Windows','Linux') else ['CPU']} for name,arch,status in
                       [('Windows','x64','Experimental'),('Linux','x64','Experimental'),('macOS','ARM64','Unknown')]],
          'concurrency':{'policy':'Concurrent','maxWorkers':2},'backends':[],'runtimeRequirements':[],
          'operations':ops,'distributionStatus':'Windows and Linux x64 application; Linux validation is recorded separately. Kimodo uses explicitly installed offline Llama / LLM2Vec weights.'}
for op in ops:
    if op.get('outputSchema') is output:
        op['outputs']=[{'id':k,'type':'File','name':k,'description':v['description']} for k,v in path_output.items()]
(APP/'CyTool.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
