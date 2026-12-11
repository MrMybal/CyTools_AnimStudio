"""One-shot inference protocol; all artifacts belong to the job workspace."""
import contextlib
import json
from pathlib import Path
import sys
import traceback

def execute(request):
    from animstudio.motion import load_motion,load_skeleton,export_bundle,resample,validate_motion
    from animstudio.engines import procedural,video_motion,retarget
    import numpy as np
    from scipy.spatial.transform import Rotation,Slerp
    workspace=Path(request['workspace']); p=request['parameters']; operation=p.pop('_operation')
    def progress(value):
        # Readers tolerate partial JSON. Replacing an open file can fail on Windows.
        (workspace/'progress.json').write_text(json.dumps({'percent':value}),encoding='utf-8')
    progress(2)
    if operation=='text_to_animation':
        if p['engine']=='procedural':m=procedural(p['prompt'],p['duration_seconds'],p['fps'],p['seed'],p['in_place'],p['intensity'])
        else:
            from animstudio.kimodo_backend import generate
            m=generate(p,progress)
    elif operation=='video_to_animation':
        m=video_motion(p['video_file'],p.pop('_model_path'),start_seconds=p['start_seconds'],end_seconds=p['end_seconds'],
                       fps=p['fps'],smoothing=p['smoothing_seconds'],min_confidence=p['min_confidence'],in_place=True,progress=progress)
    elif operation=='retarget_animation':m=retarget(load_motion(p['motion_file']),load_skeleton(p['skeleton_file']),p['joint_mapping'],p['scale'])
    elif operation=='edit_animation':
        m=load_motion(p['motion_file']); first=round(p['start_seconds']*m['fps'])
        last=round(p['end_seconds']*m['fps'])+1 if p['end_seconds'] else len(m['rotations'])
        if first>=last or first>=len(m['rotations']) or last>len(m['rotations']): raise ValueError('Crop range is outside the animation.')
        m['rotations']=m['rotations'][first:last]; m['root_positions']=m['root_positions'][first:last]
        m['fps']*=p['speed']; m=resample(m,p['fps']); q=np.array(m['rotations']); root=np.array(m['root_positions'])
        if p['in_place']: root[:,[0,2]]=root[0,[0,2]]
        if p['mirror']:
            root[:,0]*=-1; reflect=np.diag([-1,1,1]); mats=Rotation.from_quat(q.reshape(-1,4)).as_matrix()
            q=Rotation.from_matrix(reflect@mats@reflect).as_quat().reshape(q.shape); names=m['skeleton']['names']; old=q.copy()
            for j,name in enumerate(names):
                other=name.replace('Left','TEMP').replace('Right','Left').replace('TEMP','Right')
                if other in names:q[:,j]=old[:,names.index(other)]
        blend=min(round(p['loop_blend_seconds']*p['fps']),len(q)//2)
        for k in range(blend):
            alpha=(k+1)/blend; f=len(q)-blend+k
            for j in range(q.shape[1]):q[f,j]=Slerp([0,1],Rotation.from_quat([q[f,j],q[0,j]]))([alpha]).as_quat()[0]
            root[f]=root[f]*(1-alpha)+root[0]*alpha
        m.update(rotations=q.tolist(),root_positions=root.tolist())
        m['metadata']={**m.get('metadata',{}),'edited':True,'speed':p['speed'],'mirrored':p['mirror'],'loop_blend_frames':blend}
    elif operation=='inspect_animation':
        m=load_motion(p['motion_file']); progress(100)
        return {'frames':len(m['rotations']),'fps':m['fps'],'duration_seconds':(len(m['rotations'])-1)/m['fps'],
                'skeleton':m['skeleton'],'metadata':m.get('metadata',{})}
    elif operation=='inspect_video':
        import cv2
        cap=cv2.VideoCapture(p['video_file'])
        try:
            if not cap.isOpened():raise ValueError('Video cannot be decoded.')
            width=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH));height=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT));rate=float(cap.get(cv2.CAP_PROP_FPS))
            if not 1<=rate<=240 or max(width,height)>8192:raise ValueError('Unsupported video FPS or dimensions.')
            scale=min(1.,1280/max(width,height));progress(100)
            return {'source_width':width,'source_height':height,'source_fps':rate,'duration_seconds':cap.get(cv2.CAP_PROP_FRAME_COUNT)/rate,
                    'processed_width':round(width*scale),'processed_height':round(height*scale),'device':'cpu'}
        finally:cap.release()
    else: raise ValueError('Unknown worker operation.')
    progress(90); result=export_bundle(workspace/'outputs',validate_motion(m)); progress(100); return result

def main():
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
    sys.stderr.reconfigure(encoding='utf-8',errors='replace')
    request=json.loads(sys.stdin.read())
    try:
        with contextlib.redirect_stdout(sys.stderr):result=execute(request)
        response={'ok':True,'result':result}
    except Exception as exc:
        traceback.print_exc(file=sys.stderr)
        response={'ok':False,'error':{'code':getattr(exc,'code','InvalidInput') if not isinstance(exc,ImportError) else 'MissingDependency','message':str(exc)}}
    sys.stdout.write(json.dumps(response,allow_nan=False));sys.stdout.flush()

if __name__=='__main__':main()
