import json
from pathlib import Path
import sys
import venv

import pytest
from animstudio import platforms,cyinstaller


def test_relocation_keeps_installed_packages(tmp_path):
    base=platforms.environment_root('python',tmp_path);base.mkdir(parents=True)
    (base/'animstudio-bundled.json').write_text('{}')
    folder=platforms.environment_root('kimodo-python',tmp_path)
    venv.EnvBuilder(with_pip=False).create(folder)
    (folder/'animstudio-ready.txt').write_text('verified')
    package=folder/'preserved-torch-library.bin';package.write_bytes(b'installed-package')
    cfg=folder/'pyvenv.cfg';lines=cfg.read_text('utf-8').splitlines()
    cfg.write_text('\n'.join('home = '+str(tmp_path/'old-portable') if l.startswith('home = ') else l for l in lines)+'\n')
    assert platforms.relocate_private_engine(tmp_path)
    assert package.read_bytes()==b'installed-package'
    assert not platforms.relocate_private_engine(tmp_path)


def test_cyinstaller_confines_engine_and_checks_portable_identity(tmp_path,monkeypatch):
    monkeypatch.setattr(cyinstaller,'ROOT',tmp_path)
    with pytest.raises(RuntimeError,match='missing'):cyinstaller.command()
    folder=tmp_path/'_cyinstall';folder.mkdir()
    name='cyinstall.exe' if sys.platform=='win32' else 'cyinstall';(folder/name).write_text('fixture')
    (folder/'portable.json').write_text(json.dumps({'portable_format':1,'app_id':'wrong-app'}))
    with pytest.raises(ValueError,match='identity'):cyinstaller.command()
    (folder/'portable.json').write_text(json.dumps({'portable_format':1,'app_id':cyinstaller.APP_ID}))
    assert cyinstaller.command()[-2:]==['--portable-dir',str(tmp_path)]


def test_bundled_windows_python_is_selected(tmp_path):
    p=tmp_path/'runtime/python/python.exe';p.parent.mkdir(parents=True);p.write_text('fixture')
    assert platforms.interpreter(root=tmp_path,target='Windows-x64')==p
    assert platforms.interpreter('kimodo-python',tmp_path,'Windows-x64')==tmp_path/'runtime/kimodo-python/Scripts/python.exe'
