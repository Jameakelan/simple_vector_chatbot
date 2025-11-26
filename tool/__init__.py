from dataclasses import dataclass
from typing import Any, Optional

from ..adapter.chroma import ChromaAdapter
from ..dataclass import Statement


@dataclass
class ResponseStatement(Statement):
    text: Optional[str] = None
    prev_text: Optional[str] = None
    prev_response: Optional[str] = None
    confidence: float = 0.0
    extra_data: Any = None
    is_html: bool = False
    requires_doctor: bool = False
    alert_level: str = "normal"  # "normal", "warning", "critical", "emergency"


class Tool:
    def __init__(self, description: str = "", selected_threshold=0.8) -> None:
        self.description = description
        self.text = None
        self.selected_threshold = selected_threshold
        self.register_tools = []
        self.criteria_rule = {}
        self.selected_tool = None

    def __call__(self, *args, **kwargs) -> ResponseStatement:
        return self.action(*args, **kwargs)

    def action(self, *args, **kwargs) -> ResponseStatement:
        raise NotImplementedError("Subclasses must implement action()")

    def classify(self, text: str) -> float:
        self.text = text
        raise NotImplementedError("Subclasses must implement classify()")


class ResponseTool(Tool):
    def __init__(self, corpus_path: str = "app/data/corpus") -> None:
        import os
        # Use absolute path to ensure it works in Docker
        if not os.path.isabs(corpus_path):
            corpus_path = os.path.join(os.getcwd(), corpus_path)
        
        self.adapter = ChromaAdapter(corpus_path=corpus_path).load()
        self.selected_response = None
        self.selected_response_score = -1
        super().__init__(description="This tool for medical responses", selected_threshold=0.2)

    def action(self, *args, **kwargs) -> ResponseStatement:
        if self.selected_response and hasattr(self.selected_response, 'metadata'):
            answer = self.selected_response.metadata.get('answer', 'No answer available')
        else:
            answer = 'No response found'
            
        return ResponseStatement(
            text=answer,
            prev_text=self.text,
            confidence=self.selected_response_score
        )

    def classify(self, text: str) -> float:
        responses = self.adapter.similarity_search_with_score(text)
        if len(responses) > 0:
            self.selected_response = responses[0][0]
            distance = responses[0][1]
            self.selected_response_score = 1 if distance <= 8 else 0
            return self.selected_response_score
        return 0


class UnknownTool(Tool):
    def __init__(self, default_response="Unknown Response") -> None:
        self.default_response = default_response
        super().__init__(description="This tool for medai")

    def action(self, *args, **kwargs) -> ResponseStatement:
        return ResponseStatement(
            text=self.default_response
        )

    def classify(self, text: str) -> float:
        return 1.0
