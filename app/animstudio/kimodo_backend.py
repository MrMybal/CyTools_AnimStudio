"""Pinned commercial SOMA Kimodo adapter with an explicitly installed encoder.

Inference is offline. Missing weights never trigger an implicit download.
"""
import os
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation

def generate(p,progress):
    from cytools_core import CyToolError
    try:
        import torch
        from omegaconf import OmegaConf
        from kimodo.model.loading import instantiate_from_dict
        from kimodo.skeleton import SOMASkeleton77
    except ImportError as exc:
        raise CyToolError('MissingDependency','Install the optional Kimodo engine in Installation.') from exc
    os.environ['HF_HUB_OFFLINE']='1';os.environ['TRANSFORMERS_OFFLINE']='1'
    from .compute import encoder_device,neural_resources
    device=p['device']
    text_device=encoder_device(p)
    if 'cuda' in (device,text_device) and not torch.cuda.is_available():raise CyToolError('UnsupportedGPU','This private Torch environment has no working CUDA device.')
    torch.manual_seed(p['seed']);torch.set_num_threads(neural_resources(p)['cpuThreads'])
    if 'cuda' in (device,text_device):torch.cuda.manual_seed_all(p['seed'])
    root=Path(p['_model_path'])
    if not root.is_dir():raise CyToolError('IncompatibleModel','Kimodo expects the complete model folder.')
    from .text_encoder import LocalTextEncoder
    if '_encoder_paths' not in p:raise CyToolError('MissingTextEncoder','Install the authorized Llama / LLM2Vec text encoder in Installation.')
    progress(5)
    encoder=LocalTextEncoder(p['_encoder_paths'],text_device)
    config=OmegaConf.load(root/'config.yaml')
    conf=OmegaConf.to_container(OmegaConf.merge(config,{'checkpoint_dir':str(root)}),resolve=True)
    conf.pop('checkpoint_dir',None);conf['text_encoder']=None
    model=instantiate_from_dict(conf,overrides={'device':device}).eval();model.text_encoder=encoder
    progress(15)
    def steps(values):
        values=list(values)
        for i,v in enumerate(values):progress(15+70*i/max(1,len(values)));yield v
    with torch.inference_mode():
        out=model(p['prompt'],num_frames=round(p['duration_seconds']*30)+1,num_denoising_steps=p['steps'],
                  cfg_weight=[p['guidance'],2.],return_numpy=True,post_processing=False,progress_bar=steps)
    skel=SOMASkeleton77();parents=skel.joint_parents.cpu().numpy().tolist()
    rest=skel.neutral_joints.cpu().numpy();offsets=rest.copy()
    for j,parent in enumerate(parents):
        if parent>=0:offsets[j]-=rest[parent]
    q=Rotation.from_matrix(out['local_rot_mats'].reshape(-1,3,3)).as_quat().reshape(-1,len(parents),4)
    root_positions=np.array(out['root_positions'])
    if p['in_place']:root_positions[:,[0,2]]=root_positions[0,[0,2]]
    from .motion import validate_motion,resample
    m=validate_motion({'skeleton':{'names':list(skel.bone_order_names),'parents':parents,'offsets':offsets.tolist()},
                      'fps':30,'rotations':q.tolist(),'root_positions':root_positions.tolist()})
    m=resample(m,p['fps']);m['metadata']={'engine':'kimodo-soma-rp-v1.2','device':device,'neural':True,
        'seed':p['seed'],'steps':p['steps'],'guidance':p['guidance'],'model_path':str(root),
        'source_revision':'0e3c89024d896064b6851201373f7834784a386b','text_encoder':'local-llm2vec-llama3-8b',
        'text_encoder_paths':p['_encoder_paths'],'text_encoder_dtype':'bfloat16',
        'text_encoder_device':text_device,'cpu_threads':neural_resources(p)['cpuThreads'],
        'post_processing':False,'license':'NVIDIA Open Model License'}
    return m
