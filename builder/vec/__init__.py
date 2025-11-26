from dataclasses import asdict, dataclass
from typing import Self

from chatbot.corpus import Corpus
from chatbot.dataclass import Statement
from chatbot.loader.model import FasttextLoader, VectorModelLoader


@dataclass
class VecBuilderStatement(Statement):
    text: str
    search_text: str
    context: str
    answer: str
    vector_search: list


class VecBuilder:
    def __init__(self, loader: VectorModelLoader, corpus: Corpus) -> None:
        """
        Initialize the VecBuilder with a loader instance.
        """
        self.loader = loader.load()
        self.corpus = corpus
        self.corpus.load()
        self.statements = []

    def build(self):
        """
        Build the vector representation for each statement in the corpus.
        """
        raise NotImplementedError("Subclasses must implement build()")

    def to_dict(self):
        return [asdict(stmt) for stmt in self.statements]


class FasttextBuilder(VecBuilder):
    def __init__(self, corpus: Corpus) -> None:
        """
        Initialize the FasttextBuilder with a FasttextLoader instance.
        """
        super().__init__(FasttextLoader(), corpus)

    def build(self) -> Self:
        """
        Build the vector representation for each statement in the corpus.
        """
        for statement in self.corpus.to_dict():
            vector_search = self.loader.model.get_sentence_vector(
                statement['question'])
            self.statements.append(
                VecBuilderStatement(
                    text=statement['question'],
                    search_text=statement['question'],
                    context=statement['context'],
                    answer=statement['answer'],
                    vector_search=vector_search
                )
            )
        return self
