import json
from pathlib import Path
import zipfile
import pytest
from animstudio import updates

def fixture(tmp_path,monkeypatch):
    root=tmp_path/'product';app=root/'app';app.mkdir(parents=True)
    (app/'requirements.txt').write_text('same dependencies')
    (app/'CyTool.json').write_text(json.dumps({'id':updates.TOOL_ID,'version':'0.1.0'}))
    monkeypatch.setattr(updates,'APP',app);monkeypatch.setattr(updates,'ROOT',root)
    return root,app

@pytest.mark.parametrize('name',['../data/steal','/absolute','app/../../data/steal','app\\evil','data/settings.json','app/C:/evil'])
def test_archive_confinement(tmp_path,monkeypatch,name):
    root,app=fixture(tmp_path,monkeypatch);z=tmp_path/'bad.zip'
    with zipfile.ZipFile(z,'w') as archive:archive.writestr(name,'bad')
    with pytest.raises(ValueError):updates.extract(z,root/'stage',{'version':'0.2.0'})

def test_activation_and_rollback_preserve_data(tmp_path,monkeypatch):
    root,app=fixture(tmp_path,monkeypatch);data=root/'data';data.mkdir();(data/'keep.txt').write_text('user data')
    z=tmp_path/'update.zip'
    with zipfile.ZipFile(z,'w') as archive:
        archive.writestr('app/CyTool.json',json.dumps({'id':updates.TOOL_ID,'version':'0.2.0'}))
        archive.writestr('app/desktop.py','new application')
        archive.writestr('app/requirements.txt','same dependencies')
    stage='a'*32;previous='b'*32;folder=root/'runtime/updates';folder.mkdir(parents=True)
    updates.extract(z,folder/stage,{'version':'0.2.0'})
    (folder/'pending.json').write_text(json.dumps({'stage':stage,'previous':previous,'version':'0.2.0'}))
    updates.apply_pending();assert json.loads((app/'CyTool.json').read_text())['version']=='0.2.0'
    updates.request_rollback();updates.apply_pending()
    assert json.loads((app/'CyTool.json').read_text())['version']=='0.1.0';assert (data/'keep.txt').read_text()=='user data'
