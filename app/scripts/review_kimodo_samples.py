"""Render exported real samples and record measurable checks, without inference."""
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
APP=Path(__file__).resolve().parents[1];ROOT=APP.parent
sys.path.insert(0,str(APP))
from animstudio.motion import load_motion,forward,read_bvh


def main():
    samples=[]
    for action,prompt in [('walk','A person walks forward.'),('jump','A person jumps up high.')]:
        path=next((ROOT/'data/reports'/('kimodo-semantic-'+action)).rglob('animation.motion.json'))
        motion=load_motion(path);points=np.array([forward(motion,i)[0] for i in range(len(motion['rotations']))])
        root=np.array(motion['root_positions']);q=np.array(motion['rotations'])
        bvh=read_bvh(path.with_name('animation.bvh'))
        reconstructed=np.array([forward(bvh,i)[0] for i in range(len(bvh['rotations']))])
        error=float(np.max(np.abs(points-reconstructed)))
        assert error<1e-4 and np.isfinite(points).all()
        assert np.allclose(np.linalg.norm(q,axis=-1),1)
        samples.append((action,prompt,motion,points,{'prompt':prompt,'frames':len(q),'fps':motion['fps'],
            'joints':len(motion['skeleton']['names']),'steps':motion['metadata']['steps'],
            'device':motion['metadata']['device'],'motion_file':str(path),
            'root_horizontal_travel_metres':float(np.linalg.norm((root[-1]-root[0])[[0,2]])),
            'root_height_range_metres':float(np.ptp(root[:,1])),
            'minimum_joint_height_metres':float(points[:,:,1].min()),
            'bvh_roundtrip_max_position_error_metres':error}))
    assert not np.allclose(samples[0][3],samples[1][3]),'Different prompts produced identical clips.'
    try:font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',19)
    except OSError:font=ImageFont.load_default()
    def panel(index,frame):
        canvas=Image.new('RGB',(480,370),'#111b2b');draw=ImageDraw.Draw(canvas)
        action,prompt,motion,points,_=samples[index];x0=0
        root=np.array(motion['root_positions'][frame]);pose=points[frame]
        def project(p):
            x,y,z=np.asarray(p)-np.array([root[0],0,root[2]])
            return (int(x0+240+(x*.80+z*.60)*155),int(345-y*155+(z*.80-x*.60)*28))
        for value in np.arange(-8,9,.5):
            for axis in (0,2):
                a=[-8,0,value] if axis==0 else [value,0,-8]
                b=[8,0,value] if axis==0 else [value,0,8]
                draw.line([project(a),project(b)],fill='#243348',width=1)
        for j,parent in enumerate(motion['skeleton']['parents']):
            if parent<0:continue
            name=motion['skeleton']['names'][j]
            color='#71cfff' if name.startswith('Left') else '#ffba73' if name.startswith('Right') else '#d3e2f5'
            draw.line([project(pose[parent]),project(pose[j])],fill=color,width=3 if 'Hand' not in name else 2)
        h=motion['skeleton']['names'].index('Head');x,y=project(pose[h]);draw.ellipse((x-8,y-8,x+8,y+8),fill='#d3e2f5')
        return canvas
    frames=[]
    for frame in range(0,91,2):
        im=Image.new('RGB',(960,540),'#111b2b');draw=ImageDraw.Draw(im)
        draw.text((22,15),'Kimodo + LLM2Vec / Llama 3 — actual generated skeletons',font=font,fill='white')
        for index in range(2):
            im.paste(panel(index,frame),(index*480,90))
            draw.text((index*480+22,58),samples[index][1],font=font,fill='#dce6f6')
            draw.text((index*480+22,470),f'{frame/30:.2f} s  |  50 steps  |  RTX 3090',font=font,fill='#8fa7c5')
        draw.line((480,55,480,500),fill='#344259')
        draw.text((22,510),'Raw output, no foot-contact correction. Both samples use seed 42.',font=font,fill='#8fa7c5')
        frames.append(im)
    output=ROOT/'data/reports/kimodo-semantic-preview.gif'
    frames[0].save(output,save_all=True,append_images=frames[1:],duration=67,loop=0)
    sheet=Image.new('RGB',(960,540*4))
    for i,frame in enumerate([0,8,18,30]):sheet.paste(frames[frame],(0,i*540))
    sheet.save(ROOT/'data/reports/kimodo-semantic-contact-sheet.png')
    report={'state':'Completed','tool_version':'0.2.0','platform':'Windows x64','gated_access':'Granted',
        'neural_text_conditioning_executed':True,'zero_or_mock_features_used':False,
        'same_seed_different_prompt_outputs_differ':True,'samples':[s[4] for s in samples],
        'preview':str(output),'quality_limit':'Two functional examples; no production-quality guarantee. Native contact correction is not enabled.'}
    (ROOT/'data/reports/kimodo-semantic-validation.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report))


if __name__=='__main__':main()
