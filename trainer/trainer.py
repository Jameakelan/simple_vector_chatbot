from typing import Self, Optional
from ..adapter import Adapter
from ..adapter.chroma import ChromaAdapter


class Trainer:

    def __init__(self, adapter: Optional[Adapter] = None) -> None:
        self.adapter = adapter

    def train(self) -> Self:
        return self


class VecTrainer(Trainer):
    def __init__(self, corpus_path: str, adapter=None) -> None:
        self.corpus_path = corpus_path
        if adapter is None:
            self.adapter = ChromaAdapter(corpus_path=self.corpus_path)
        else:
            self.adapter = adapter(corpus_path=self.corpus_path)
        super().__init__(self.adapter)

    def train(self) -> Self:
        if self.adapter:
            self.adapter.create()
        return self
