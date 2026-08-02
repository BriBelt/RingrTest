import os
from actions.Action import Action
from agents.BaseAgent import BaseAgent

ASSISTANCE_BASE_URL = os.getenv("ASSISTANCE_BASE_URL", "https://api.ringr.assistance/v1")
ASSISTANCE_ENDPOINT = f"{ASSISTANCE_BASE_URL}/request"

class AssistanceAgent(BaseAgent):
    """
    Agent responsible for handling assistance-related conversations.
    """

    def _decide_action(self, parsed_data: dict) -> Action | None:
        request = parsed_data.get("request")

        normalized_request = self._normalize_request(request)
        if normalized_request is None:
            return None

        return Action(
            endpoint=ASSISTANCE_ENDPOINT,
            payload={"request": normalized_request},
        )

    @staticmethod
    def _normalize_request(value) -> str | None:
        """
        Normalizes the request to a non-empty string.
        Returns the normalized request string or None if the input is invalid.
        """
        if not isinstance(value, str) or not value.strip():
            return None
        return value.strip()
    