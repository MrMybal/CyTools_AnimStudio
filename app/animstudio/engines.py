"""CPU motion authoring and video pose recovery. No implicit downloads."""
import re
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation
from .motion import empty_motion, humanoid, forward, validate_motion, resample

ACTIONS = {
    'walk': ('walk','walks','walking','marche','marcher'),
    'run': ('run','runs','running','court','courir','course'),
    'idle': ('idle','stand','standing','attente','debout','respire'),
    'jump': ('jump','jumping','saute','sauter','saut'),
    'wave': ('wave','waving','salut','saluer'),
    'crouch': ('crouch','crouching','accroupir','accroupit','accroupi'),
}


def procedural(prompt, duration=3, fps=30, seed=42, in_place=True, intensity=1):
    """Authored presets selected by keywords; deliberately not advertised as AI."""
    words=set(re.findall(r'\w+',prompt.lower())); matches=[k for k,v in ACTIONS.items() if words.intersection(v)]
    if len(matches)!=1: raise ValueError('Choose one preset: walk, run, idle, jump, wave or crouch. Free text requires the Kimodo AI engine.')
    action=matches[0]; frames=int(round(duration*fps))+1; m=empty_motion(frames=frames,fps=fps)
    t=np.arange(frames)/fps; e=np.zeros((frames,len(m['skeleton']['names']),3)); root=np.array(m['root_positions'])
    rng=np.random.default_rng(seed); pace=(1.65 if action=='run' else 1.0)*rng.uniform(.96,1.04)
    phase=2*np.pi*t*pace; scale=float(intensity)
    # Relaxed arm baseline from the canonical T pose.
    e[:,6,2]=-68; e[:,10,2]=68
    if action in ('walk','run'):
        amplitude=(48 if action=='run' else 28)*scale; swing=np.sin(phase)
        e[:,13,0]=amplitude*swing; e[:,17,0]=-amplitude*swing
        e[:,14,0]=np.maximum(0,-swing)*(80 if action=='run' else 48)*scale
        e[:,18,0]=np.maximum(0,swing)*(80 if action=='run' else 48)*scale
        e[:,6,0]=-swing*amplitude*.65; e[:,10,0]=swing*amplitude*.65
        root[:,1]+=.025*scale*(1-np.cos(phase*2))
        if not in_place: root[:,2]=t*(2.8 if action=='run' else 1.15)*scale
    elif action=='idle': e[:,1,0]=np.sin(t*2)*1.5*scale; root[:,1]+=.004*np.sin(t*2)
    elif action=='jump':
        p=t/duration; lift=np.sin(np.pi*p)**2
        root[:,1]+=.5*scale*lift; e[:,14,0]=25*scale*lift; e[:,18,0]=25*scale*lift
        e[:,13,0]=-12*scale*lift; e[:,17,0]=-12*scale*lift
        e[:,6,2]-=70*lift; e[:,10,2]+=70*lift
    elif action=='wave':
        e[:,10,2]=145; e[:,11,2]=25+25*np.sin(t*9)*scale; e[:,12,2]=12*np.sin(t*9)*scale
    elif action=='crouch':
        v=np.sin(np.pi*t/duration)**2*scale
        e[:,13,0]=-55*v; e[:,17,0]=-55*v; e[:,14,0]=105*v; e[:,18,0]=105*v
        e[:,15,0]=-50*v; e[:,19,0]=-50*v; root[:,1]-=.30*v; e[:,1,0]=15*v
    m['rotations']=Rotation.from_euler('XYZ',e.reshape(-1,3),degrees=True).as_quat().reshape(frames,-1,4).tolist()
    m['root_positions']=root.tolist(); m['metadata']={'engine':'procedural','action':action,'seed':seed,'device':'cpu','neural':False}
    return validate_motion(m)


def align(a,b):
    a=np.asarray(a,float); b=np.asarray(b,float); a/=max(np.linalg.norm(a),1e-12); b/=max(np.linalg.norm(b),1e-12)
    dot=float(np.clip(a@b,-1,1)); cross=np.cross(a,b)
    if dot<-.999999:
        axis=np.cross(a,[1,0,0] if abs(a[0])<.9 else [0,1,0]); axis/=np.linalg.norm(axis)
        return Rotation.from_rotvec(axis*np.pi).as_matrix()
    return Rotation.from_quat([*cross,1+dot]).as_matrix()


def solve_positions(positions,skeleton,fps,in_place=True):
    """Solve joint swing from observed child directions, preserving target lengths.

    Leaves inherit their parent's frame. Monocular positions do not identify bone twist.
    """
    frames,n,_=positions.shape; m=empty_motion(skeleton,frames,fps)
    q=np.zeros((frames,n,4)); parents=skeleton['parents']; offsets=np.array(skeleton['offsets'])
    children=[[j for j,p in enumerate(parents) if p==i] for i in range(n)]
    for f in range(frames):
        world=np.repeat(np.eye(3)[None],n,axis=0)
        for j in range(n):
            parent=world[parents[j]] if parents[j]>=0 else np.eye(3)
            ch=[c for c in children[j] if np.linalg.norm(offsets[c])>1e-8 and np.linalg.norm(positions[f,c]-positions[f,j])>1e-8]
            if ch:
                a=offsets[ch]; b=positions[f,ch]-positions[f,j]
                a=a/np.linalg.norm(a,axis=1)[:,None]; b=b/np.linalg.norm(b,axis=1)[:,None]
                if len(ch)>1 and np.linalg.matrix_rank(a)>1:
                    world[j]=Rotation.align_vectors(b,a)[0].as_matrix()
                else:
                    # Preserve the inherited twist when only one direction is observable.
                    world[j]=align(parent@a[0],b[0])@parent
            else: world[j]=parent
            q[f,j]=Rotation.from_matrix(parent.T@world[j]).as_quat()
    root=positions[:,0].copy()
    if in_place: root[:,[0,2]]=0
    m.update(rotations=q.tolist(),root_positions=root.tolist()); return validate_motion(m)


def video_motion(path,model,*,start_seconds=0,end_seconds=0,fps=30,smoothing=.06,
                 min_confidence=.5,in_place=True,max_seconds=120,progress=None):
    import cv2
    import mediapipe as mp
    from mediapipe.tasks.python import vision
    from mediapipe.tasks.python.core.base_options import BaseOptions
    cap=cv2.VideoCapture(str(path))
    if not cap.isOpened(): raise ValueError('Video cannot be decoded.')
    source_fps=float(cap.get(cv2.CAP_PROP_FPS)); width=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); height=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    if not np.isfinite(source_fps) or not 1<=source_fps<=240 or max(width,height)>8192:
        cap.release(); raise ValueError('Unsupported video FPS or dimensions.')
    total=int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); source_duration=total/source_fps
    end=end_seconds or source_duration
    if end<=start_seconds or end-start_seconds>max_seconds or end>source_duration+.1:
        cap.release(); raise ValueError('Select a video range of at most 120 seconds, within the source.')
    first=int(round(start_seconds*source_fps)); last=min(total,int(round(end*source_fps)))
    cap.set(cv2.CAP_PROP_POS_FRAMES,first)
    options=vision.PoseLandmarkerOptions(base_options=BaseOptions(model_asset_path=str(model),delegate=BaseOptions.Delegate.CPU),
        running_mode=vision.RunningMode.VIDEO,num_poses=1,min_pose_detection_confidence=min_confidence,
        min_pose_presence_confidence=min_confidence,min_tracking_confidence=min_confidence,output_segmentation_masks=False)
    positions=[]; valid=[]; confidences=[]
    try:
        with vision.PoseLandmarker.create_from_options(options) as detector:
            for frame in range(first,last):
                ok,bgr=cap.read()
                if not ok: break
                if progress: progress(5+75*(frame-first)/max(1,last-first))
                resize=min(1.,1280/max(width,height)); image=cv2.resize(bgr,None,fx=resize,fy=resize) if resize<1 else bgr
                image=mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(cv2.cvtColor(image,cv2.COLOR_BGR2RGB)))
                found=detector.detect_for_video(image,int(round((frame-first)*1000/source_fps)))
                if found.pose_world_landmarks:
                    lm=found.pose_world_landmarks[0]; xyz=np.array([[p.x,-p.y,-p.z] for p in lm])
                    confidence=float(np.mean([lm[k].visibility for k in [11,12,13,14,15,16,23,24,25,26,27,28]]))
                    hip=(xyz[23]+xyz[24])/2; shoulder=(xyz[11]+xyz[12])/2
                    pts=[hip,hip+(shoulder-hip)*.4,shoulder,shoulder+(xyz[0]-shoulder)*.45,xyz[0],
                         shoulder+(xyz[11]-shoulder)*.45,xyz[11],xyz[13],xyz[15],
                         shoulder+(xyz[12]-shoulder)*.45,xyz[12],xyz[14],xyz[16],
                         xyz[23],xyz[25],xyz[27],xyz[31],xyz[24],xyz[26],xyz[28],xyz[32]]
                    positions.append(pts); valid.append(confidence>=min_confidence); confidences.append(confidence)
                else:
                    positions.append(np.zeros((21,3))); valid.append(False); confidences.append(0.)
    finally: cap.release()
    if len(positions)<2 or np.mean(valid)<.3: raise ValueError('Not enough visible body poses. Use a single person with the full body visible.')
    positions=np.array(positions); good=np.flatnonzero(valid); timeline=np.arange(len(positions))
    for j in range(21):
        for k in range(3): positions[:,j,k]=np.interp(timeline,good,positions[good,j,k])
    # Hip-centred MediaPipe world coordinates cannot recover camera-space travel.
    positions-=positions[:,0,None,:]; positions[:,:,1]+=.95
    if smoothing: positions=gaussian_filter1d(positions,smoothing*source_fps,axis=0,mode='nearest')
    m=solve_positions(positions,humanoid(),source_fps,in_place=in_place); m=resample(m,fps)
    m['metadata']={'engine':'mediapipe-pose-lite','device':'cpu','neural':True,
        'source_width':width,'source_height':height,'source_fps':source_fps,
        'processed_width':int(round(width*min(1.,1280/max(width,height)))),
        'processed_height':int(round(height*min(1.,1280/max(width,height)))),
        'detected_frames':int(sum(valid)),'decoded_frames':len(valid),
        'mean_confidence':float(np.mean(confidences)),'root_motion':'hip-centred; camera travel unavailable',
        'limitations':['single person','no fingers or face','bone twist estimated','occluded frames interpolated']}
    return validate_motion(m)


def retarget(m,target,mapping=None,scale=1):
    source=m['skeleton']; mapping=mapping or {name:name for name in target['names'] if name in source['names']}
    if not mapping: raise ValueError('No matching joint names. Supply a target-name to source-name mapping.')
    if any(t not in target['names'] or s not in source['names'] for t,s in mapping.items()):
        raise ValueError('Joint mapping references an unknown joint.')
    source_rest,_=forward(empty_motion(source,1)); target_rest,_=forward(empty_motion(target,1))
    positions=[]
    for frame in range(len(m['rotations'])):
        posed,_=forward(m,frame); points=target_rest.copy()
        for t,s in mapping.items(): points[target['names'].index(t)]=posed[source['names'].index(s)]*scale
        positions.append(points)
    out=solve_positions(np.array(positions),target,m['fps'],False)
    out['metadata']={**m.get('metadata',{}),'retargeted':True,'mapped_joints':len(mapping),'retarget_method':'position swing; target lengths preserved'}
    return out
