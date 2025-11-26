from typing import Self

from langchain_huggingface import HuggingFaceEmbeddings


class VectorModelLoader:
    def __init__(self, model_name: str = 'model') -> None:
        self.model_name = model_name
        self.model = None

    def load(self) -> Self:
        if self.model is None:
            self.model = self._load()
        return self

    def _load(self):
        raise NotImplementedError("Subclasses must implement _load()")


class FasttextLoader(VectorModelLoader):
    def __init__(self, model_name: str = 'facebook/fasttext-th-vectors', filename: str = "model.bin", cache_dir: str = "/") -> None:
        super().__init__(model_name)
        self.filename = filename
        self.cache_dir = cache_dir

    def _load(self):
        from huggingface_hub import hf_hub_download
        import fasttext
        model_path = hf_hub_download(
            repo_id=self.model_name, filename=self.filename, cache_dir=self.cache_dir)
        return fasttext.load_model(model_path)


class HuggingFaceEmbeddingsLoader(VectorModelLoader):
    def __init__(self, model_name: str = 'sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2') -> None:
        super().__init__(model_name)

    def _load(self):
        return HuggingFaceEmbeddings(model_name=self.model_name)
