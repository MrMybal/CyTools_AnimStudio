import json
from pathlib import Path
import time
import numpy as np
import pytest
from cytools_core import CyToolError,load_manifest,validate_parameters
from tool import create_runtime,APP
from animstudio.motion import load_motion,humanoid
from animstudio import models
from generation_config import recipe,save,load,submit_config

@pytest.fixture
def runtime(tmp_path):
    with create_runtime(tmp_path/'runtime') as r:yield r

def actor_session(r):
    a=r.authenticate(r.create_client('test',['filesystemExternal','network'])['token'])
    return a,r.create_session(a)['sessionId']

def invoke(r,a,s,op,p):
    j=r.submit(a,s,op,p);done=r.wait(a,j['jobId'],timeout=60)
    assert done['state']=='Completed',done.get('error');return done

def test_private_jobs_exports_and_task_cleanup(runtime,tmp_path):
    r=runtime;a,s=actor_session(r);b,_=actor_session(r)
    done=invoke(r,a,s,'text_to_animation',{'prompt':'walk','duration_seconds':.3})
    path=Path(done['outputs']['motion_file']);assert path.is_file()
    assert r.list_jobs(b)==[]
    with pytest.raises(CyToolError):r.get_job(b,done['jobId'])
    exported=r.export_job(a,done['jobId'],str((tmp_path/'exports').resolve()))
    r.finish_task(a,s)
    assert not path.exists();assert Path(exported['outputs']['motion_file']).is_file()

def test_automatic_external_input_edit_and_retarget(runtime,tmp_path):
    r=runtime;a,s=actor_session(r)
    first=invoke(r,a,s,'text_to_animation',{'prompt':'wave','duration_seconds':1})
    exported=r.export_job(a,first['jobId'],str((tmp_path/'external space é').resolve()))
    src=Path(exported['outputs']['motion_file']);original=src.read_bytes()
    edited=invoke(r,a,s,'edit_animation',{'motion_file':str(src),'start_seconds':.2,'end_seconds':.8,'fps':60,'speed':1.,'mirror':True,'loop_blend_seconds':.1})
    m=load_motion(edited['outputs']['motion_file']);assert len(m['rotations'])==37
    assert np.allclose(m['rotations'][0],m['rotations'][-1]);assert src.read_bytes()==original
    skel=tmp_path/'target.json';skel.write_text(json.dumps(humanoid()))
    target=invoke(r,a,s,'retarget_animation',{'motion_file':str(src),'skeleton_file':str(skel)})
    assert target['outputs']['mapped_joints']==21
    info=invoke(r,a,s,'inspect_animation',{'motion_file':target['outputs']['bvh_file']})
    assert len(info['outputs']['skeleton']['names'])==21

def test_bad_input_and_compute_are_useful_failures(runtime,tmp_path):
    r=runtime;a,s=actor_session(r)
    with pytest.raises(CyToolError):r.submit(a,s,'text_to_animation',{'prompt':'walk','device':'cuda'})
    p=tmp_path/'bad.bvh';p.write_text('broken')
    j=r.submit(a,s,'inspect_animation',{'motion_file':str(p)});done=r.wait(a,j['jobId'])
    assert done['state']=='Failed';assert done['error']['code']=='InvalidInput'

def test_cancel_waits_for_worker_stop(runtime):
    r=runtime;a,s=actor_session(r)
    j=r.submit(a,s,'text_to_animation',{'prompt':'run','duration_seconds':30,'fps':60})
    for _ in range(100):
        state=r.get_job(a,j['jobId'])['state']
        if state=='Running':break
        time.sleep(.005)
    r.cancel(a,j['jobId']);done=r.wait(a,j['jobId'],timeout=20)
    assert done['state']=='Cancelled';assert r._workers['animation'].process is None
    r.finish_task(a,s)

def test_generation_recipe_restores_exact_business_fields(runtime,tmp_path):
    value=recipe(runtime.descriptor,'text_to_animation',{'prompt':'jump','fps':60,'seed':777})
    p=tmp_path/'recipe.json';save(p,value);restored=load(p,runtime.descriptor)
    assert restored['parameters']['prompt']=='jump';assert restored['parameters']['seed']==777
    a,s=actor_session(runtime);j=submit_config(runtime,a,s,p);assert runtime.wait(a,j['jobId'])['state']=='Completed'

def test_download_license_and_budget_before_network(runtime):
    a,s=actor_session(runtime)
    for p,code in [({'license_accepted':False},'LicenseAcceptanceRequired'),({'license_accepted':True,'max_download_bytes':1},'DownloadBudgetExceeded')]:
        j=runtime.submit(a,s,'install_model',p);done=runtime.wait(a,j['jobId'])
        assert done['error']['code']==code

def test_shared_service_unavailable_is_not_absent(monkeypatch):
    class Hub:
        def check(self,r):raise CyToolError('ServiceUnavailable','offline')
    monkeypatch.setattr(models,'complete',lambda *args,**kwargs:False)
    with pytest.raises(CyToolError) as exc:models.resolve('kimodo-soma',Hub())
    assert exc.value.code=='ServiceUnavailable'

def test_model_package_and_install_contract():
    from cytools_core.model_hub import contract
    from cytools_core.schema import schema
    for entry in models.catalogue().values():
        validate_parameters(models.package(entry),contract('package'))
        validate_parameters(models.requirement(entry),contract('requirement'))
    e=models.catalogue()['kimodo-soma']
    validate_parameters({'command':'install_start','arguments':{'repository':e['repository'],'revision':e['revision'],'package':models.package(e)}},schema('model-hub'))

def test_real_video_inference_when_lite_installed(runtime):
    video=APP.parent/'data/tests/fixtures/pose-motion.avi'
    if not video.is_file():pytest.skip('Real-person pipeline fixture not installed.')
    a,s=actor_session(runtime);done=invoke(runtime,a,s,'video_to_animation',{'video_file':str(video.resolve())})
    out=done['outputs'];assert out['detected_frames']==30;assert out['device']=='cpu';assert out['source_width']==1000
    assert out['frames']==59;assert out['mean_confidence']>.5

def test_video_dimensions_before_inference(runtime):
    video=APP.parent/'data/tests/fixtures/pose-motion.avi'
    if not video.is_file():pytest.skip('Real-person pipeline fixture not installed.')
    a,s=actor_session(runtime);done=invoke(runtime,a,s,'inspect_video',{'video_file':str(video.resolve())})
    out=done['outputs'];assert (out['source_width'],out['source_height'])==(1000,666)
    assert (out['processed_width'],out['processed_height'])==(1000,666)
    assert out['source_fps']==15;assert out['duration_seconds']==2
