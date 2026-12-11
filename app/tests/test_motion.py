import json
import struct
import numpy as np
import pytest
from scipy.spatial.transform import Rotation
from animstudio.motion import humanoid,empty_motion,forward,validate_motion,validate_skeleton,write_bvh,read_bvh,write_glb,resample,load_motion,export_bundle
from animstudio.engines import procedural,retarget,solve_positions

@pytest.mark.parametrize('action',['walk','run','idle','jump','wave','crouch'])
def test_real_motion_and_lengths(action):
    m=procedural(action,1,30);q=np.array(m['rotations'])
    assert q.shape==(31,21,4);assert np.allclose(np.linalg.norm(q,axis=-1),1)
    assert np.std(q)>0
    for frame in [0,12,30]:
        points,_=forward(m,frame)
        for j,p in enumerate(m['skeleton']['parents']):
            if p>=0:assert np.linalg.norm(points[j]-points[p])==pytest.approx(np.linalg.norm(m['skeleton']['offsets'][j]))

def test_bvh_roundtrip_uses_hierarchy_order(tmp_path):
    # Chest children interleave with leg indices; BVH must serialize DFS, not index order.
    m=procedural('run',1);p=tmp_path/'motion.bvh';write_bvh(p,m);other=read_bvh(p)
    for f in [0,7,30]:
        a,_=forward(m,f);b,_=forward(other,f)
        for name in m['skeleton']['names']:
            assert np.allclose(a[m['skeleton']['names'].index(name)],b[other['skeleton']['names'].index(name)],atol=1e-6)

def test_glb_skin_animation_and_accessor_bounds(tmp_path):
    m=procedural('wave',1);p=tmp_path/'wave.glb';write_glb(p,m);data=p.read_bytes()
    magic,version,length=struct.unpack_from('<III',data);assert magic==0x46546c67 and version==2 and length==len(data)
    size,kind=struct.unpack_from('<II',data,12);doc=json.loads(data[20:20+size]);assert kind==0x4e4f534a
    assert len(doc['skins'][0]['joints'])==21;assert len(doc['animations'][0]['channels'])==22
    assert doc['accessors'][doc['animations'][0]['samplers'][0]['input']]['count']==31
    binary_size=struct.unpack_from('<I',data,20+size)[0]
    for v in doc['bufferViews']:assert v['byteOffset']+v['byteLength']<=binary_size

def test_sampling_is_repeatable_and_fps_preserves_duration():
    m=procedural('walk',1,30,123);assert m==procedural('walk',1,30,123)
    out=resample(m,60);assert len(out['rotations'])==61;assert np.allclose(out['rotations'][-1],m['rotations'][-1])

def test_root_motion_and_invalid_prompts():
    moving=procedural('walk',1,in_place=False);assert moving['root_positions'][-1][2]>1
    fixed=procedural('walk',1,in_place=True);assert fixed['root_positions'][-1][2]==0
    with pytest.raises(ValueError):procedural('jump then walk')
    with pytest.raises(ValueError):procedural('a dragon somersaults')

def test_swing_solver_identity_and_retarget_target_lengths():
    s=humanoid();rest,_=forward(empty_motion(s,1));m=solve_positions(np.repeat(rest[None],3,0),s,30)
    assert np.allclose(forward(m)[0],rest)
    target=humanoid();target['offsets']=(np.array(target['offsets'])*1.5).tolist()
    out=retarget(procedural('wave',.5),target,scale=1.5)
    p,_=forward(out,5)
    for j,parent in enumerate(target['parents']):
        if parent>=0:assert np.linalg.norm(p[j]-p[parent])==pytest.approx(np.linalg.norm(target['offsets'][j]))

@pytest.mark.parametrize('mutation',[lambda s:s['parents'].__setitem__(2,3),lambda s:s['names'].__setitem__(2,s['names'][0]),lambda s:s['offsets'].__setitem__(2,[float('nan'),0,0])])
def test_bad_skeletons_rejected(mutation):
    s=humanoid();mutation(s)
    with pytest.raises(ValueError):validate_skeleton(s)

def test_unknown_coordinates_and_version_rejected(tmp_path):
    m=validate_motion(empty_motion());m['units']='cm';p=tmp_path/'bad.json';p.write_text(json.dumps(m))
    with pytest.raises(ValueError):load_motion(p)

def test_export_json_and_bvh_loadable(tmp_path):
    out=export_bundle(tmp_path,procedural('jump',1))
    assert len(load_motion(out['motion_file'])['rotations'])==31
    assert len(load_motion(out['bvh_file'])['rotations'])==31

def test_portable_output_schema():
    from pathlib import Path
    from jsonschema import Draft202012Validator
    schema=json.loads((Path(__file__).resolve().parents[1]/'schemas/motion.schema.json').read_text('utf-8'))
    Draft202012Validator(schema).validate(procedural('wave',.3))
