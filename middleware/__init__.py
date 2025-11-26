from typing import Optional
from ..classifier import Classifier, IntentClassifier
from ..tool import ResponseStatement


class Middleware:
    def __init__(self):
        pass


class Gateway(Middleware):
    def __init__(self, **kwargs) -> None:
        self.tools = kwargs.get('tools', [])
        self.default_response = kwargs.get('default_response', None)
        self.classifier: Classifier = kwargs.get('classifier', IntentClassifier(
            tools=self.tools, default_response=self.default_response))
        self.prev_statement: Optional[ResponseStatement] = None

    def immigrate(self, text: str) -> ResponseStatement:
        new_statement = self.classifier.classify(text)
        new_statement.prev_response = self.prev_statement.text if self.prev_statement else None
        new_statement.prev_text = self.prev_statement.text if self.prev_statement else None
        self.prev_statement = new_statement
        return new_statement
