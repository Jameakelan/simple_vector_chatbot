from typing import Callable, Any, List, Optional

from ..tool import ResponseStatement, ResponseTool, Tool, UnknownTool


class Classifier:

    def __init__(self, tools: Optional[List[Tool]] = None, **kwargs) -> None:
        self.tools = tools or []
        self.default_response = kwargs.get('default_response', None)
        self.response_tool = kwargs.get('response_tool', ResponseTool())
        self.unknown_tool = kwargs.get('unknown_tool', UnknownTool(
            default_response=self.default_response or "Unknown Response"))

    def classify(self, text: str) -> ResponseStatement:
        # Default implementation returns unknown response
        return self.unknown_tool(text)


class IntentClassifier(Classifier):
    def __init__(self, tools: Optional[List[Tool]] = None, **kwargs):
        """
        Initialize the IntentClassifier object.

        Parameters
        ----------
        tools : Optional[List[Tool]], optional
            List of tools to be used for classification. The default is None.
        **kwargs
            Additional keyword arguments to be passed to the parent class.

        """
        super().__init__(tools, **kwargs)

    def classify(self, text: str) -> ResponseStatement:
        """
        Classify the given text.

        Parameters
        ----------
        text : str
            The text to be classified.

        Returns
        -------
        Tool
            The tool that matches the given text.

        Notes
        -----
        This method iterates over the given tools and checks if the given text is a match.
        If a match is found, it returns the matched tool. Otherwise, it returns the response tool or the unknown tool, depending on the confidence of the response tool.
        """
        for tool in self.tools:
            _classify = (
                text in tool.description) if tool.classify is None else tool.classify(text)
            if _classify >= tool.selected_threshold:
                return tool(text)

        if self.response_tool.classify(text) >= self.response_tool.selected_threshold:
            return self.response_tool(text)

        return self.unknown_tool(text)
