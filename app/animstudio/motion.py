"""Skeletal motion: metres, seconds, Y up, quaternion order XYZW."""
from copy import deepcopy
import json
from pathlib import Path
import re
import struct
import warnings
import numpy as np
from scipy.spatial.transform import Rotation, Slerp

MAX_FRAMES, MAX_JOINTS = 18000, 256


def humanoid():
    rows = [('Hips', -1, [0,.95,0]), ('Spine',0,[0,.18,0]), ('Chest',1,[0,.18,0]),
            ('Neck',2,[0,.16,0]), ('Head',3,[0,.14,0]), ('LeftShoulder',2,[.12,.08,0]),
            ('LeftArm',5,[.14,0,0]), ('LeftForeArm',6,[.28,0,0]), ('LeftHand',7,[.25,0,0]),
            ('RightShoulder',2,[-.12,.08,0]), ('RightArm',9,[-.14,0,0]),
            ('RightForeArm',10,[-.28,0,0]), ('RightHand',11,[-.25,0,0]),
            ('LeftUpLeg',0,[.1,-.04,0]), ('LeftLeg',13,[0,-.43,0]),
            ('LeftFoot',14,[0,-.43,0]), ('LeftToeBase',15,[0,-.05,.16]),
            ('RightUpLeg',0,[-.1,-.04,0]), ('RightLeg',17,[0,-.43,0]),
            ('RightFoot',18,[0,-.43,0]), ('RightToeBase',19,[0,-.05,.16])]
    return {'names':[r[0] for r in rows], 'parents':[r[1] for r in rows], 'offsets':[r[2] for r in rows]}


def validate_skeleton(s):
    names, parents, offsets = s['names'], s['parents'], np.asarray(s['offsets'],float)
    n = len(names)
    if not 1 <= n <= MAX_JOINTS or len(parents)!=n or offsets.shape!=(n,3):
        raise ValueError('Invalid skeleton dimensions (maximum 256 joints).')
    if len(set(names))!=n or any(not isinstance(x,str) or not re.fullmatch(r'[\w.:\-]+',x) for x in names):
        raise ValueError('Joint names must be unique identifiers without spaces.')
    if parents[0]!=-1 or any(type(p) is not int or p<0 or p>=j for j,p in enumerate(parents[1:],1)):
        raise ValueError('Skeleton needs one root and parents before children.')
    if not np.isfinite(offsets).all() or np.abs(offsets).max()>10000:
        raise ValueError('Offsets must be finite metres, within 10 km.')
    return {'names':list(names), 'parents':list(parents), 'offsets':offsets.tolist()}


def validate_motion(m):
    s=validate_skeleton(m['skeleton']); q=np.asarray(m['rotations'],float); root=np.asarray(m['root_positions'],float)
    fps=float(m['fps'])
    if q.ndim!=3 or q.shape[1:]!=(len(s['names']),4) or not 1<=len(q)<=MAX_FRAMES:
        raise ValueError('Invalid quaternion dimensions or frame budget.')
    if len(q)*len(s['names'])>1000000:raise ValueError('Animation exceeds the million joint-samples budget.')
    if root.shape!=(len(q),3) or not np.isfinite(root).all() or not np.isfinite(q).all():
        raise ValueError('Motion contains invalid positions or rotations.')
    lengths=np.linalg.norm(q,axis=-1)
    if np.any(lengths<1e-8) or not 1<=fps<=240: raise ValueError('Invalid quaternion length or FPS.')
    q=q/lengths[...,None]
    for i in range(1,len(q)): q[i,np.sum(q[i]*q[i-1],axis=-1)<0]*=-1
    return {**m,'format':'cytools-motion','schemaVersion':1,'units':'metres','upAxis':'Y',
            'fps':fps,'skeleton':s,'rotations':q.tolist(),'root_positions':root.tolist()}


def empty_motion(s=None,frames=60,fps=30):
    s=validate_skeleton(s or humanoid()); q=np.zeros((frames,len(s['names']),4)); q[...,3]=1
    if frames*len(s['names'])>1000000:raise ValueError('Animation exceeds the million joint-samples budget.')
    return {'skeleton':s,'fps':fps,'rotations':q.tolist(),
            'root_positions':np.repeat([s['offsets'][0]],frames,axis=0).tolist()}


def forward(m,frame=0):
    s=m['skeleton']; local=Rotation.from_quat(m['rotations'][frame]).as_matrix()
    points=np.zeros((len(local),3)); mats=np.zeros((len(local),3,3))
    for j,p in enumerate(s['parents']):
        if p<0: points[j]=m['root_positions'][frame]; mats[j]=local[j]
        else: points[j]=points[p]+mats[p]@s['offsets'][j]; mats[j]=mats[p]@local[j]
    return points,mats


def load_motion(path):
    path=Path(path)
    if path.stat().st_size>128*1024**2: raise ValueError('Motion exceeds 128 MiB.')
    if path.suffix.lower()=='.bvh': return read_bvh(path)
    value=json.loads(path.read_text('utf-8-sig'))
    if value.get('format')!='cytools-motion' or value.get('schemaVersion')!=1 or value.get('units')!='metres' or value.get('upAxis')!='Y':
        raise ValueError('Unsupported motion format, version or coordinates.')
    return validate_motion(value)


def load_skeleton(path):
    if not path: return humanoid()
    path=Path(path)
    if path.stat().st_size>128*1024**2:raise ValueError('Skeleton exceeds 128 MiB.')
    if path.suffix.lower()=='.bvh': return read_bvh(path)['skeleton']
    value=json.loads(path.read_text('utf-8-sig'))
    return validate_skeleton(value.get('skeleton',value))


def read_bvh(path):
    tokens=re.findall(r'[^\s{}]+|[{}]',Path(path).read_text('utf-8-sig'))
    idx=0; names=[]; parents=[]; offsets=[]; channels=[]
    def take(expected=None):
        nonlocal idx
        if idx>=len(tokens): raise ValueError('Truncated BVH.')
        t=tokens[idx]; idx+=1
        if expected and t!=expected: raise ValueError(f'Expected {expected} in BVH.')
        return t
    def joint(parent):
        j=len(names)
        if j>=MAX_JOINTS: raise ValueError('Too many BVH joints.')
        names.append(take()); parents.append(parent); offsets.append([0,0,0]); channels.append([])
        take('{'); take('OFFSET'); offsets[j]=[float(take()) for _ in range(3)]
        take('CHANNELS'); count=int(take())
        if not 0<=count<=6: raise ValueError('Invalid BVH channel count.')
        channels[j]=[take() for _ in range(count)]
        while idx<len(tokens) and tokens[idx]!='}':
            kind=take()
            if kind=='JOINT': joint(j)
            elif kind=='End':
                take('Site'); take('{'); take('OFFSET'); [float(take()) for _ in range(3)]; take('}')
            else: raise ValueError('Unknown BVH hierarchy token.')
        take('}')
    take('HIERARCHY'); take('ROOT'); joint(-1); take('MOTION'); take('Frames:'); count=int(take())
    take('Frame'); take('Time:'); dt=float(take())
    if not 1<=count<=MAX_FRAMES or not 1/240<=dt<=1: raise ValueError('BVH frame budget or FPS invalid.')
    width=sum(map(len,channels))
    if len(tokens)-idx!=count*width: raise ValueError('BVH sample count differs from header.')
    raw=np.array([float(x) for x in tokens[idx:]],float).reshape(count,width)
    s=validate_skeleton({'names':names,'parents':parents,'offsets':offsets})
    m=empty_motion(s,count,1/dt); q=np.array(m['rotations']); root=np.array(m['root_positions']); cursor=0
    for j,ch in enumerate(channels):
        if len(set(ch))!=len(ch) or any(c not in [a+k for a in 'XYZ' for k in ('position','rotation')] for c in ch):
            raise ValueError('Unknown or duplicate BVH channels.')
        rch=[c for c in ch if c.endswith('rotation')]
        if rch:
            if len(rch)!=3 or len({c[0] for c in rch})!=3: raise ValueError('BVH needs three distinct rotation axes.')
            q[:,j]=Rotation.from_euler(''.join(c[0] for c in rch),raw[:,[cursor+ch.index(c) for c in rch]],degrees=True).as_quat()
        for axis in 'XYZ':
            channel=axis+'position'
            if channel in ch:
                if j!=0: raise ValueError('Animated non-root translation is unsupported.')
                root[:,'XYZ'.index(axis)]+=raw[:,cursor+ch.index(channel)]
        cursor+=len(ch)
    m.update(rotations=q.tolist(),root_positions=root.tolist()); return validate_motion(m)


def write_bvh(path,m):
    s=m['skeleton']; lines=['HIERARCHY']; order=[]
    def joint(j,depth):
        tab='  '*depth; order.append(j)
        lines.extend([f'{tab}{"ROOT" if j==0 else "JOINT"} {s["names"][j]}',tab+'{',
                      tab+'  OFFSET '+' '.join(f'{v:.8f}' for v in s['offsets'][j]),
                      tab+('  CHANNELS 6 Xposition Yposition Zposition Zrotation Xrotation Yrotation' if j==0
                           else '  CHANNELS 3 Zrotation Xrotation Yrotation')])
        children=[i for i,p in enumerate(s['parents']) if p==j]
        for c in children: joint(c,depth+1)
        if not children: lines.extend([tab+'  End Site',tab+'  {',tab+'    OFFSET 0 0 0',tab+'  }'])
        lines.append(tab+'}')
    joint(0,0); q=np.asarray(m['rotations']); frames=len(q)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore'); angles=Rotation.from_quat(q.reshape(-1,4)).as_euler('ZXY',degrees=True).reshape(frames,-1,3)
    lines+=['MOTION',f'Frames: {frames}',f'Frame Time: {1/m["fps"]:.10f}']
    for f in range(frames):
        values=list(np.array(m['root_positions'][f])-s['offsets'][0])
        for j in order: values.extend(angles[f,j])
        lines.append(' '.join(f'{v:.8f}' for v in values))
    Path(path).write_text('\n'.join(lines)+'\n',encoding='utf-8')


def write_glb(path,m):
    """Export an animated skin with a small weighted bone mesh, fully embedded."""
    s=m['skeleton']; n=len(s['names']); blob=bytearray()
    doc={'asset':{'version':'2.0','generator':'CyTools_AnimStudio 0.3.0'},'scene':0,
         'scenes':[{'nodes':[0,n]}],'nodes':[],'buffers':[],'bufferViews':[],'accessors':[],'animations':[],'skins':[]}
    def accessor(values,dtype,ctype,typ,limits=False):
        data=np.asarray(values,dtype=dtype)
        while len(blob)%4: blob.append(0)
        view=len(doc['bufferViews']); start=len(blob); blob.extend(data.tobytes())
        doc['bufferViews'].append({'buffer':0,'byteOffset':start,'byteLength':data.nbytes})
        a={'bufferView':view,'componentType':ctype,'count':len(data),'type':typ}
        if limits: a.update(min=data.min(axis=0).reshape(-1).tolist(),max=data.max(axis=0).reshape(-1).tolist())
        index=len(doc['accessors']); doc['accessors'].append(a); return index
    for j,name in enumerate(s['names']):
        node={'name':name,'translation':s['offsets'][j]}; children=[i for i,p in enumerate(s['parents']) if p==j]
        if children: node['children']=children
        doc['nodes'].append(node)
    rest,_=forward(empty_motion(s,1)); vertices=[]; weights=[]; joints=[]; indices=[]
    for j,p in enumerate(s['parents']):
        if p<0: continue
        a,b=rest[p],rest[j]; d=b-a; length=np.linalg.norm(d)
        if length<1e-6: continue
        cross=np.cross(d/length,[0,1,0] if abs(d[1]/length)<.9 else [1,0,0])
        u=cross/np.linalg.norm(cross)*min(.025,length*.12); v=np.cross(d/length,u); center=a+d*.25; base=len(vertices)
        vertices.extend([a,b,center+u,center+v,center-u,center-v])
        for face in [(0,2,3),(0,3,4),(0,4,5),(0,5,2),(1,3,2),(1,4,3),(1,5,4),(1,2,5)]: indices.extend(base+k for k in face)
        joints.extend([[p,0,0,0]]*6); weights.extend([[1,0,0,0]]*6)
    if vertices:
        attrs={'POSITION':accessor(vertices,'<f4',5126,'VEC3',True),'JOINTS_0':accessor(joints,'<u2',5123,'VEC4'),
               'WEIGHTS_0':accessor(weights,'<f4',5126,'VEC4')}
        doc['materials']=[{'pbrMetallicRoughness':{'baseColorFactor':[.65,.68,.72,1],'metallicFactor':0,'roughnessFactor':.7},'doubleSided':True}]
        doc['meshes']=[{'primitives':[{'attributes':attrs,'indices':accessor(indices,'<u4',5125,'SCALAR'),'material':0}]}]
        inv=np.repeat(np.eye(4)[None],n,axis=0); inv[:,:3,3]=-rest
        doc['skins']=[{'joints':list(range(n)),'skeleton':0,'inverseBindMatrices':accessor(inv.transpose(0,2,1).reshape(n,16),'<f4',5126,'MAT4')}]
        doc['nodes'].append({'name':'Skeleton preview','mesh':0,'skin':0})
    else: doc['nodes'].append({'name':'Empty preview'})
    time_id=accessor((np.arange(len(m['rotations']))/m['fps']).reshape(-1,1),'<f4',5126,'SCALAR',True)
    samplers=[]; channels=[]
    for j in range(n):
        target=accessor(np.asarray(m['rotations'])[:,j],'<f4',5126,'VEC4')
        samplers.append({'input':time_id,'output':target,'interpolation':'LINEAR'})
        channels.append({'sampler':len(samplers)-1,'target':{'node':j,'path':'rotation'}})
    target=accessor(m['root_positions'],'<f4',5126,'VEC3'); samplers.append({'input':time_id,'output':target,'interpolation':'LINEAR'})
    channels.append({'sampler':len(samplers)-1,'target':{'node':0,'path':'translation'}})
    doc['animations']=[{'name':'Animation','samplers':samplers,'channels':channels}]; doc['buffers']=[{'byteLength':len(blob)}]
    meta=json.dumps(doc,separators=(',',':'),allow_nan=False).encode(); meta+=b' '*((-len(meta))%4); blob.extend(b'\0'*((-len(blob))%4))
    data=struct.pack('<III',0x46546C67,2,12+8+len(meta)+8+len(blob))
    data+=struct.pack('<II',len(meta),0x4E4F534A)+meta+struct.pack('<II',len(blob),0x004E4942)+blob
    Path(path).write_bytes(data)


def resample(m,fps):
    m=deepcopy(m); old=float(m['fps']); n=len(m['rotations'])
    if old==fps or n==1: m['fps']=fps; return m
    count=int(round((n-1)*fps/old))+1
    if count>MAX_FRAMES or count*len(m['skeleton']['names'])>1000000:raise ValueError('Resampled animation exceeds the frame budget.')
    t=np.arange(n)/old; dest=np.minimum(np.arange(count)/fps,t[-1])
    q=np.array(m['rotations']); root=np.array(m['root_positions'])
    m['rotations']=np.stack([Slerp(t,Rotation.from_quat(q[:,j]))(dest).as_quat() for j in range(q.shape[1])],axis=1).tolist()
    m['root_positions']=np.stack([np.interp(dest,t,root[:,k]) for k in range(3)],axis=1).tolist(); m['fps']=fps
    return m


def export_bundle(directory,m,metadata=None):
    directory=Path(directory); directory.mkdir(parents=True,exist_ok=True); m=validate_motion(m)
    m['metadata']=metadata or m.get('metadata',{})
    j=directory/'animation.motion.json'; j.write_text(json.dumps(m,allow_nan=False),encoding='utf-8')
    b=directory/'animation.bvh'; write_bvh(b,m); g=directory/'animation.glb'; write_glb(g,m)
    report=directory/'report.json'
    info={'frames':len(m['rotations']),'fps':m['fps'],'duration_seconds':(len(m['rotations'])-1)/m['fps'],
          'joints':len(m['skeleton']['names']),'units':'metres','up_axis':'Y',**m['metadata']}
    report.write_text(json.dumps(info,indent=2,allow_nan=False),encoding='utf-8')
    return {'motion_file':str(j),'bvh_file':str(b),'glb_file':str(g),'report_file':str(report),**info}
