"""Offline LLM2Vec with explicit local base and two official adapters.

Keeping base and adapter directories separate avoids PEFT resolving an unpinned
remote base through adapter_config.json. No provider code is executed.
"""


class LocalTextEncoder:
    def __init__(self, paths, device):
        import torch
        from peft import PeftModel
        from transformers import AutoTokenizer
        from kimodo.model.llm2vec import LLM2Vec
        from kimodo.model.llm2vec.models.bidirectional_llama import LlamaBiModel

        tokenizer = AutoTokenizer.from_pretrained(paths['llm2vec-mntp'], local_files_only=True)
        tokenizer.pad_token = tokenizer.eos_token
        tokenizer.padding_side = 'left'
        model = LlamaBiModel.from_pretrained(
            paths['llama3-instruct'], torch_dtype=torch.bfloat16,
            local_files_only=True, low_cpu_mem_usage=True, attn_implementation='eager')
        model = PeftModel.from_pretrained(model, paths['llm2vec-mntp'], local_files_only=True)
        model = model.merge_and_unload()
        model = PeftModel.from_pretrained(model, paths['llm2vec-supervised'], local_files_only=True)
        # LLM2Vec uses this identity to apply the exact Llama 3 instruction format.
        model.config._name_or_path = 'meta-llama/Meta-Llama-3-8B-Instruct'
        self.model = LLM2Vec(model, tokenizer).to(device).eval()
        self.device = device
        for parameter in self.model.parameters():
            parameter.requires_grad = False

    def __call__(self, texts):
        import torch
        if isinstance(texts, str):
            texts = [texts]
        with torch.inference_mode():
            values = self.model.encode(texts, batch_size=1, show_progress_bar=False,
                                       device=self.device, convert_to_tensor=True)
        return values[:, None].to(device=self.device, dtype=torch.float32), [1] * len(texts)
