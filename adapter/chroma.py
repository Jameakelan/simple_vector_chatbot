try:
    from typing import Self
except ImportError:
    from typing_extensions import Self

import pandas as pd
from . import Adapter
from ..corpus import YMLCorpus
from langchain.schema import Document
from langchain_chroma import Chroma
from ..loader.model import HuggingFaceEmbeddingsLoader


class ChromaAdapter(Adapter):
    def __init__(self, persist_directory: str = "vec_chrom_db", corpus_path: str = "app/data/corpus") -> None:
        super().__init__(adapter_path=persist_directory)
        self.collection_name: str = "vec_chatbot"
        self.vector_model_loader = HuggingFaceEmbeddingsLoader().load()
        self.corpus_path: str = corpus_path
        self.corpus = None

    def create(self) -> Self:
        self.corpus = YMLCorpus(self.corpus_path).load()
        self.adapter = Chroma.from_documents(
            documents=self._build_docs(),
            embedding=self.vector_model_loader.model,
            collection_name=self.collection_name,
            persist_directory=self.adapter_path
        )
        return self

    def _build_docs(self) -> list:
        if self.corpus is None:
            raise ValueError("Corpus not loaded. Call create() first or ensure corpus is loaded.")
        
        df = pd.DataFrame(self.corpus.to_dict())
        docs = [
            Document(
                page_content=row['question'],
                metadata={
                    'context': row.get('context'),
                    'answer': row.get('answer')
                }
            )
            for _, row in df.iterrows()
        ]
        return docs

    def load(self) -> Self:
        self.adapter = Chroma(
            embedding_function=self.vector_model_loader.model,
            collection_name=self.collection_name,
            persist_directory=self.adapter_path
        )
        return self

    def similarity_search(self, query: str):
        return self.adapter.similarity_search(query)

    def similarity_search_with_score(self, query: str):
        return self.adapter.similarity_search_with_score(query)
