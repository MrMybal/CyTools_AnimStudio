"""Platform-specific installation paths; no Core, UI or AI imports."""
import hashlib
import json
from pathlib import Path
import platform
import sys

ROOT=Path(__file__).resolve().parents[2]
CORE_VERSION='0.15.1'


def platform_id(system=None,machine=None):
    system=system or platform.system();machine=(machine or platform.machine()).lower()
    if system in ('Windows','Linux') and machine in ('amd64','x86_64'):
        return system+'-x64'
    raise RuntimeError(f'Unsupported installation platform: {system} {machine}')


def environment_root(component='python',root=None,target=None):
    root=Path(root or ROOT);target=target or platform_id()
    return root/'runtime'/component if target=='Windows-x64' else root/'runtime/linux'/component


def interpreter(component='python',root=None,target=None):
    target=target or platform_id()
    return environment_root(component,root,target)/('Scripts/python.exe' if target=='Windows-x64' else 'bin/python')


def core_wheel(root=None,target=None):
    root=Path(root or ROOT);target=target or platform_id()
    tag={'Windows-x64':'win_amd64','Linux-x64':'linux_x86_64'}[target]
    path=root/'runtime/packages'/f'cytools_core-{CORE_VERSION}-py3-none-{tag}.whl'
    index=json.loads((path.parent/'core-wheels.json').read_text('utf-8'))
    entry=index[target]
    if entry['file']!=path.name or not path.is_file() or path.stat().st_size!=entry['size']:
        raise RuntimeError('Missing or incompatible Core platform wheel; reinstall the application package.')
    with path.open('rb') as stream:
        digest=hashlib.file_digest(stream,'sha256').hexdigest()
    if digest!=entry['sha256']:
        raise RuntimeError('Core platform wheel checksum mismatch.')
    return path
