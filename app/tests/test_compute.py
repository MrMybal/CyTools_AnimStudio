from animstudio.compute import encoder_device,neural_resources


def test_encoder_cpu_does_not_reserve_gpu_weights():
    parameters={'device':'cuda','text_encoder_device':'cpu'}
    resources=neural_resources(parameters)
    assert encoder_device(parameters)=='cpu'
    assert resources['ramBytes']==48*1024**3
    assert resources['vramBytes']=={'auto':4*1024**3}


def test_existing_recipes_keep_their_component_placement():
    assert encoder_device({'device':'cuda'})=='cuda'
    assert neural_resources({'device':'cpu'})['vramBytes']=={}
    assert neural_resources({'device':'cuda'})['vramBytes']=={'auto':20*1024**3}
