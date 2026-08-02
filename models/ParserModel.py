"""
Contract for extracting structured data from a conversation. The ParserModel is responsible for taking a conversation and returning structured data that can be used by the Agent to make decisions and take actions.
Using typing.Protocol instead of ABC because the instructions specify that ParserModel is a generic object,
"""

from typing import Protocol

class ParserModel(Protocol):
    def parse_data(self) -> dict:
        """
        Parses the conversation and returns structured data.
        The structured data is a dictionary that can be used by the Agent to make decisions and take actions.
        """
        ...

class MockParserModel:
    """"
    Mock implementation of ParserModel. Does not implement Protocol but follows the same interface.
    It is configured with a dictionary of structured data to return, simulating the output of a real parser.
    
    Same logic as MockConversationModel, if the dictionary is empty, it will return an empty dictionary for any subsequent calls.
    """

    def __init__(self, parsed_data_sequence: list[dict] | None = None) -> None:
        self._sequence = list(parsed_data_sequence) if parsed_data_sequence else [{}]
        self._index = 0

    def parse_data(self) -> dict:
        data = self._sequence[min(self._index, len(self._sequence) - 1)]
        self._index += 1
        return data
