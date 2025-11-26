
import time
from typing import Optional
from .middleware import Gateway
from .tool import ResponseStatement
from .trainer.trainer import Trainer, VecTrainer


class Chatbot:
    def __init__(self, tools=[], default_response=None,  **kwargs) -> None:
        self.tools = tools
        self.default_response = default_response
        self.gateway_adapter = kwargs.get('gateway_adapter', Gateway(
            tools=self.tools, default_response=self.default_response, **kwargs
        ))
        self.trainer = None

    def get_response(self, text: str) -> ResponseStatement:
        return self.gateway_adapter.immigrate(text)

    def train(self, corpus_path: str, trainer: Optional[Trainer] = VecTrainer): # type: ignore
        self.trainer = VecTrainer(corpus_path=corpus_path)
        self.trainer.train()
