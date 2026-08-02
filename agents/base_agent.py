"""
BaseAgent: Main class that orchestrates the workflow and life cycle of a turn in a conversation.

Using ABC (no Protocol) because BaseAgent has a shared behavior (handle_turn).
Implements once the whole workflow for a conversation turn. Agents fill the specified method
for their custom use (_decide_action).
"""

from abc import ABC, abstractmethod

from actions.action import Action
from models.conversation_model import ConversationModel
from models.parser_model import ParserModel

class BaseAgent(ABC):
    """
    Class for all conversational agents

    Agents should only implement '_decide_action':
    After receiving the parsed data from each turn, it validates/normalizes
    and returns the corresponding Action to execute or None if the 
    conditions are not met.

    """ 
    def __init__(
        self, conversation_model: ConversationModel, parser_model: ParserModel, integration_client,
    ) -> None:
        self._conversation_model = conversation_model
        self._parser_model = parser_model
        self._integration_client = integration_client

        self._sent_action_keys: set[tuple] = set()

    def handle_turn(self) -> str:
        """
        Main function in charge of the complete workflow:
            1. Obtains user's response.
            2. Parses information obtained in conversation.
            3. Decides (validates and normalizes) if an actions has to be taken.
            4. Executes action, avoids duplicates.
        """

        response = self._conversation_model.answer_user()
        parsed_data = self._parser_model.parse_data()
        action = self._decide_action(parsed_data)

        if action is not None:
            self._execute_action(action)
        return response

    @abstractmethod
    def _decide_action(self, parsed_data: dict) -> Action | None:
        """
        Validates and normalizes 'parsed_data' depending on the rules of
        the corresponding agent, it should return the Action to be executed
        or None if the conditions are not met.
        """

        raise NotImplementedError

    def _execute_action(self, action: Action) -> None:
        """
        Executes the received action, avoids resending an already sent
        action in the same conversation (same endpoint + payload).
        """

        key = action.dedup_key()
        
        if key in self._sent_action_keys:
            return

        self._integration_client.send(action)
        self._sent_action_keys.add(key)