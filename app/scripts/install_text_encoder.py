"""Explicit private installation of the pinned, authorized LLM2Vec encoder.

Run with the private Kimodo interpreter after accepting Meta's access terms.
No token is accepted on argv, written to a receipt, or printed.
"""
import hashlib
import argparse
import json
from pathlib import Path
import shutil
import sys
import uuid

APP = Path(__file__).resolve().parents[1]
ROOT = APP.parent
COMPONENTS = (
    ('llama3-instruct', 'meta-llama/Meta-Llama-3-8B-Instruct',
     '8afb486c1db24fe5011ec46dfbe5b5dccdb575c2',
     ['LICENSE', 'USE_POLICY.md', 'config.json', 'special_tokens_map.json',
      'tokenizer.json', 'tokenizer_config.json', 'model.safetensors.index.json',
      *[f'model-{i:05d}-of-00004.safetensors' for i in range(1, 5)]]),
    ('llm2vec-mntp', 'McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp',
     '31474e395ada192e8ed1586db6be79fb3b70c9c0',
     ['adapter_config.json', 'adapter_model.safetensors', 'config.json',
      'special_tokens_map.json', 'tokenizer.json', 'tokenizer_config.json']),
    ('llm2vec-supervised', 'McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp-supervised',
     'baa8ebf04a1c2500e61288e7dad65e8ae42601a7',
     ['adapter_config.json', 'adapter_model.safetensors']),
)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--accept-license',action='store_true',help='Confirm personally accepted Meta Llama 3 / LLM2Vec terms.')
    if not parser.parse_args().accept_license:raise RuntimeError('LicenseAcceptanceRequired: accept the official model terms before installation.')
    from cytools_core.model_hub import ModelHubClient
    from cytools_core import CyToolError
    from cytools_core.shared_installation import InstallationStorage
    InstallationStorage(ROOT).apply_environment()
    from huggingface_hub import get_token, hf_hub_download

    catalog = json.loads((APP / 'encoder-catalog.json').read_text('utf-8'))
    with ModelHubClient() as hub:
        for key, repo, revision, names in COMPONENTS:
            entry = catalog[key]
            if entry['repository'] != repo or entry['revision'] != revision:
                raise RuntimeError('Encoder catalogue identity mismatch.')
            files = {f['path']: f for f in entry['files']}
            if set(files) != set(names):
                raise RuntimeError('Encoder catalogue file mismatch.')
            print(f'Preparing {key} at {revision}', file=sys.stderr, flush=True)
            total = sum(files[n]['size'] for n in names)
            target = ROOT / 'data/models' / key
            root = target
            shared = False
            requirement = {'repository': repo, 'revision': revision,
                           'format': 'safetensors', 'integrity': 'hashes',
                           'files': entry['files']}
            try:
                verdict = hub.check(requirement)
                if verdict['status'] == 'ready':
                    root = hub.resolve_path(requirement)
                    shared = True
                elif verdict['status'] != 'absent':
                    raise RuntimeError(f'{key}: shared model {verdict["status"]}')
            except CyToolError as exc:
                if exc.code != 'ServiceUnavailable':
                    raise
                print('Model Hub unavailable; explicitly authorized private installation.', file=sys.stderr)
            if not shared and shutil.disk_usage(ROOT).free < total + 5 * 1024**3:
                raise RuntimeError('Insufficient free disk space for this component.')
            records = []
            for name in names:
                if not shared:
                    path = Path(hf_hub_download(repo, name, revision=revision,
                                               local_dir=target, token=get_token()))
                else:
                    path = root / name
                if path.stat().st_size != files[name]['size']:
                    raise RuntimeError(f'Size mismatch: {key}/{name}')
                with path.open('rb') as stream:
                    sha = hashlib.file_digest(stream, 'sha256').hexdigest()
                expected = files[name]['sha256']
                if expected and sha != expected:
                    raise RuntimeError(f'SHA256 mismatch: {key}/{name}')
                records.append({'path': name, 'size': path.stat().st_size, 'sha256': sha})
                print(f'Verified {key}/{name}', file=sys.stderr, flush=True)
            settings = ROOT / 'data/settings/text-encoder.json'
            settings.parent.mkdir(parents=True, exist_ok=True)
            existing = json.loads(settings.read_text('utf-8')) if settings.exists() else {}
            existing[key] = str(root)
            temporary=settings.with_name(uuid.uuid4().hex+'.tmp')
            temporary.write_text(json.dumps(existing, indent=2) + '\n', encoding='utf-8')
            temporary.replace(settings)
    print(json.dumps({'state': 'Installed', 'components': list(catalog),
                      'bytes': sum(f['size'] for c in catalog.values() for f in c['files'])}))


if __name__ == '__main__':
    main()
