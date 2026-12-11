"""Actual component placement and conservative reservations for Kimodo."""
import os
import sys


def encoder_device(parameters):
    value=parameters.get('text_encoder_device','auto')
    return parameters['device'] if value=='auto' else value


def neural_resources(parameters):
    motion=parameters['device'];encoder=encoder_device(parameters)
    vram=(20 if motion=='cuda' else 18) if encoder=='cuda' else (4 if motion=='cuda' else 0)
    return {'ramBytes':(48 if encoder=='cpu' or motion=='cpu' else 24)*1024**3,
            'cpuThreads':min(8,os.cpu_count() or 1) if encoder=='cpu' else 2,
            'vramBytes':{'auto':vram*1024**3} if vram else {}}


def engine_install_resources(parameters):
    disk=(14 if sys.platform=='linux' else 10) if parameters.get('device','cpu')=='cuda' else 8
    return {'ramBytes':1024**3,'diskBytes':disk*1024**3,'cpuThreads':2}
