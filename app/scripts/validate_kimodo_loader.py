"""Real checkpoint sampler smoke with ZERO text features, not semantic text validation.

No encoder service/weights or gated access are used. This is a technical loader test.
Run with the optional engine's private interpreter.
"""
import json
from pathlib import Path
import sys
from unittest.mock import patch,MagicMock
APP=Path(__file__).resolve().parents[1];ROOT=APP.parent
sys.path.insert(0,str(APP))
import torch
import numpy as np
from animstudio.kimodo_backend import generate
from animstudio.motion import export_bundle,forward

class ZeroFeatures:
    def __call__(self,texts):return torch.zeros((len(texts),1,4096)),[1]*len(texts)

def main():
    params={'prompt':'','duration_seconds':.4,'fps':30,'seed':42,'device':'cpu','steps':4,'guidance':2.,'in_place':True,
            '_model_path':str(ROOT/'data/models/kimodo-soma'),'_encoder_paths':{}}
    with patch('animstudio.text_encoder.LocalTextEncoder',return_value=ZeroFeatures()):
        motion=generate(params,lambda percent:None)
    motion['metadata'].update(validation_only=True,text_features='zero; semantic text NOT tested')
    out=export_bundle(ROOT/'data/reports/kimodo-loader-smoke',motion)
    points,_=forward(motion)
    assert np.isfinite(points).all();assert len(motion['skeleton']['names'])==77
    report={'state':'Completed','device':'cpu','frames':out['frames'],'joints':out['joints'],
            'actual_checkpoint_loaded':True,'real_sampler_executed':True,'text_encoder':'zero feature test fixture',
            'semantic_text_generation_validated':False,'source_revision':'0e3c89024d896064b6851201373f7834784a386b'}
    (ROOT/'data/reports/kimodo-loader-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report))

if __name__=='__main__':main()
