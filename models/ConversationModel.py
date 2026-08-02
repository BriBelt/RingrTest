"""
Protocol for the conversation model, which is responsible for managing the conversation state and generating responses.

Using typing.Protocol instead of ABC because the instructions specify that ConversationModel is a generic object,
no need for subclasses to implement any specific methods, just to follow the protocol.
Protocols are way more flexible than ABCs, as they allow for structural subtyping (duck typing) instead of nominal subtyping.
"""

from typing import Protocol

class ConversationModel(Protocol):
    def answer_user(self) -> str:
        """
        Generates a response to the user's input based on the current conversation state.
        """
        ...

class MockConversationModel:
    """
    Mock implementation of the ConversationModel. Does not implement Protocol but follows the same interface.
    It is configured with a list of responses to return in order, simulating a conversation.
    If the list of responses is exhausted, it will return the last response for any subsequent calls
    """

    def __init__(self, response_sequence: list[str] | None = None) -> None:
        self._responses = list(response_sequence) if response_sequence else [""]
        self._index = 0

    def answer_user(self) -> str:
        response = self._responses[min(self._index, len(self._responses) - 1)]
        self._index += 1

        return response