import hashlib
import json

import pytest
from cytools_core import CyToolError, validate_parameters
from cytools_core.model_hub import contract
from animstudio import models
from tool import create_runtime


def test_encoder_requires_all_three_verified_components(monkeypatch, tmp_path):
    entries={};paths={}
    for key in ('llama3-instruct','llm2vec-mntp','llm2vec-supervised'):
        root=tmp_path/key;root.mkdir();(root/'weights').write_bytes(b'original')
        paths[key]=str(root)
        entries[key]={'repository':'test/'+key,'revision':'a'*40,'format':'safetensors',
                      'modality':'text','entry':'','name':key,
                      'files':[{'path':'weights','size':8,'sha256':hashlib.sha256(b'original').hexdigest()}]}
    monkeypatch.setattr(models,'encoder_catalogue',lambda:entries)
    monkeypatch.setattr(models,'encoder_paths',lambda:paths)
    assert models.resolve_encoder()==paths
    # Same size is insufficient: inference verifies against the pinned digest.
    (tmp_path/'llm2vec-supervised/weights').write_bytes(b'tampered')
    with pytest.raises(CyToolError,match='repair'):models.resolve_encoder()
    entries.pop('llm2vec-mntp')
    assert models.encoder_status()['state']=='Missing'


def test_encoder_catalogue_has_complete_portable_packages():
    entries=models.encoder_catalogue()
    assert len(entries)==3
    for entry in entries.values():
        validate_parameters(models.package(entry),contract('package'))
        validate_parameters(models.requirement(entry),contract('requirement'))
        assert models.package(entry)['classification']['modality']=='text'


def test_encoder_install_requires_explicit_terms_before_network(tmp_path):
    with create_runtime(tmp_path/'runtime') as runtime:
        actor=runtime.authenticate(runtime.create_client('test',['network','filesystemExternal'])['token'])
        session=runtime.create_session(actor)['sessionId']
        job=runtime.submit(actor,session,'install_kimodo_text_encoder',{})
        done=runtime.wait(actor,job['jobId'],timeout=20)
        assert done['error']['code']=='LicenseAcceptanceRequired'


def test_missing_shared_encoder_preserves_service_failure(monkeypatch):
    class Hub:
        def check(self,requirement):raise CyToolError('ServiceUnavailable','Hub offline')
    monkeypatch.setattr(models,'complete',lambda *args,**kwargs:False)
    with pytest.raises(CyToolError) as error:models.resolve_encoder(Hub())
    assert error.value.code=='ServiceUnavailable'
