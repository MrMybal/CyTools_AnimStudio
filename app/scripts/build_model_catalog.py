"""Refresh immutable model metadata only; never download weight files."""
import hashlib
import json
from pathlib import Path
import urllib.request
APP=Path(__file__).resolve().parents[1]
rev='0e3c89024d896064b6851201373f7834784a386b'
repo='nvidia/Kimodo-SOMA-RP-v1.2'
metadata=json.load(urllib.request.urlopen('https://huggingface.co/api/models/'+repo+'/revision/'+rev+'?blobs=true',timeout=30))
files=[]
for f in metadata['siblings']:
    name=f['rfilename']
    if name not in ('config.yaml','model.safetensors','LICENSE') and not name.startswith('stats/'):continue
    url=f'https://huggingface.co/{repo}/resolve/{rev}/{name}'
    digest=f.get('lfs',{}).get('sha256')
    if not digest:digest=hashlib.sha256(urllib.request.urlopen(url,timeout=30).read()).hexdigest()
    files.append({'path':name,'size':f['size'],'sha256':digest,'url':url})
catalog={'pose-lite':{'name':'MediaPipe Pose Landmarker Lite','repository':'google/mediapipe-pose-landmarker-lite',
    'revision':'float16-1','format':'mediapipe-task','entry':'pose_landmarker_lite.task','license':'Apache-2.0',
    'license_url':'https://github.com/google-ai-edge/mediapipe/blob/master/LICENSE',
    'source':'https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker',
    'files':[{'path':'pose_landmarker_lite.task','size':5777746,'sha256':'59929e1d1ee95287735ddd833b19cf4ac46d29bc7afddbbf6753c459690d574a',
              'url':'https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task'}]},
    'kimodo-soma':{'name':'Kimodo SOMA RP v1.2','repository':repo,'revision':rev,'format':'safetensors','entry':'',
       'license':'NVIDIA Open Model License','license_url':'https://huggingface.co/'+repo+'/blob/'+rev+'/LICENSE',
       'source':'https://huggingface.co/'+repo,'files':files,
       'requirements':'Explicitly installed offline Llama 3 / LLM2Vec base and two adapters, authorized through Hugging Face. No separate service; no generation-time downloads.'}}
(APP/'model-catalog.json').write_text(json.dumps(catalog,indent=2)+'\n',encoding='utf-8')
print('Pinned catalogue written; no weights downloaded.')
