from dataclasses import asdict, dataclass

from ..dataclass import Statement
from ..utils import get_all_files, get_yml_data, yml_to_learn_format


@dataclass
class CorpusStatement(Statement):
    """A dataclass to represent a statement in a corpus.

    Attributes:
        context (str): Context of the statement.
        question (str): Question of the statement.
        answer (str): Answer of the statement.
    """
    context: str
    question: str
    answer: str


class Corpus:
    def load(self):
        self.statement = self._to_statement()
        return self

    def _to_statement(self):
        raise NotImplementedError("Subclasses must implement _to_statement()")

    def to_dict(self):
        return [asdict(stmt) for stmt in self.statement]


class YMLCorpus(Corpus):
    def __init__(self, corpus_path: str) -> None:
        self.corpus_path = corpus_path

    def load(self) -> 'YMLCorpus':
        self.filepaths = get_all_files(self.corpus_path)
        self.data_list = get_yml_data(self.filepaths)
        self.corpus = yml_to_learn_format(self.data_list)
        self.statement = self._to_statement()
        return self

    def _to_statement(self):
        return [
            CorpusStatement(
                context=cs.get('context', ''),
                question=cs.get('question', ''),
                answer=cs.get('answer', '')
            )
            for cs in self.corpus
        ]

    def to_dict(self):
        return super().to_dict()
