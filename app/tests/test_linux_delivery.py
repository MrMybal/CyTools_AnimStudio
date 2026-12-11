import hashlib
import json
from pathlib import Path
import tarfile

import pytest
from animstudio import platforms,updates


def wheel_fixture(root):
    folder=root/'runtime/packages';folder.mkdir(parents=True)
    name='cytools_core-0.15.1-py3-none-linux_x86_64.whl'
    content=b'verified Linux fixture';(folder/name).write_bytes(content)
    value={'Linux-x64':{'file':name,'size':len(content),'sha256':hashlib.sha256(content).hexdigest()}}
    (folder/'core-wheels.json').write_text(json.dumps(value))
    return folder/name


def test_platform_wheel_rejects_tampering_and_cross_platform(tmp_path):
    wheel=wheel_fixture(tmp_path)
    assert platforms.core_wheel(tmp_path,'Linux-x64')==wheel
    with pytest.raises((KeyError,RuntimeError)):platforms.core_wheel(tmp_path,'Windows-x64')
    wheel.write_bytes(b'Verified Linux fixture')
    with pytest.raises(RuntimeError):platforms.core_wheel(tmp_path,'Linux-x64')


def test_linux_runtime_is_separate_from_windows(tmp_path):
    linux=platforms.interpreter('kimodo-python',tmp_path,'Linux-x64')
    windows=platforms.interpreter('kimodo-python',tmp_path,'Windows-x64')
    assert linux==tmp_path/'runtime/linux/kimodo-python/bin/python'
    assert windows==tmp_path/'runtime/kimodo-python/Scripts/python.exe'
    with pytest.raises(RuntimeError):platforms.platform_id('Linux','aarch64')


def test_updater_selects_linux_and_rejects_windows(monkeypatch):
    monkeypatch.setattr(updates,'platform_id',lambda:'Linux-x64')
    monkeypatch.setattr(updates,'settings',lambda:{'repository':'example/app'})
    meta={'toolId':updates.TOOL_ID,'runtimeAbi':updates.ABI,'platform':'Linux-x64',
          'version':'0.3.0','archive':'linux.zip','sha256':'a'*64,'size':10}
    release={'assets':[{'name':'animstudio-release-Windows-x64.json','browser_download_url':'windows'},
                       {'name':'animstudio-release-Linux-x64.json','browser_download_url':'linux'},
                       {'name':'linux.zip','browser_download_url':'archive','size':10}]}
    monkeypatch.setattr(updates,'read_json_url',lambda url:release if url.startswith('https://api.') else meta)
    assert updates.check()['metadata']['platform']=='Linux-x64'
    meta['platform']='Windows-x64'
    with pytest.raises(ValueError,match='platform'):updates.check()


def test_linux_archive_excludes_environments_weights_and_user_settings(tmp_path):
    import importlib.util
    script=Path(__file__).resolve().parents[1]/'scripts/package_linux.py'
    spec=importlib.util.spec_from_file_location('package_linux',script);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    wheel_fixture(tmp_path)
    (tmp_path/'app').mkdir();(tmp_path/'LICENCES').mkdir()
    (tmp_path/'app/CyTool.json').write_text(json.dumps({'version':'0.3.0'}))
    (tmp_path/'app/desktop.py').write_text('pass')
    (tmp_path/'app/.env').write_text('PRIVATE_SETTING=fixture')
    (tmp_path/'LICENCES/SDK.txt').write_text('MIT notice')
    (tmp_path/'CyTools_AnimStudio.sh').write_bytes(b'#!/bin/sh\r\nexit 0\r\n')
    (tmp_path/'LISEZ-MOI.md').write_text('Guide')
    (tmp_path/'data/settings').mkdir(parents=True);(tmp_path/'data/settings/secret.json').write_text('private')
    (tmp_path/'runtime/python').mkdir();(tmp_path/'runtime/python/windows.exe').write_text('not portable')
    (tmp_path/'data/model.safetensors').write_text('weight fixture')
    result=module.build(tmp_path,tmp_path/'out')
    with tarfile.open(result['archive']) as archive:
        members=archive.getmembers();names=[m.name for m in members]
        assert not any('secret' in n or n.endswith('/.env') or n.endswith('.exe') or n.endswith('.safetensors') for n in names)
        shell=next(m for m in members if m.name.endswith('.sh'))
        assert shell.mode==0o755 and b'\r' not in archive.extractfile(shell).read()
        assert any(n.endswith('LICENCES/SDK.txt') for n in names)
        manifest=json.load(archive.extractfile(next(n for n in names if n.endswith('app/CyTool.json'))))
        assert manifest['standaloneExecutable']=='CyTools_AnimStudio.sh'
