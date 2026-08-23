import os
from actions.action import Action
from agents.base_agent import BaseAgent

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

        extra_headers = {
            key: str(value)
            for key, value in parsed_data.items()
            if value is not None
            #if key != "request" and value is not None
        }

        return Action(
            endpoint=ASSISTANCE_ENDPOINT,
            payload={"request": normalized_request},
            headers=extra_headers,
        )

    @staticmethod
    def _normalize_request(value: object) -> str | None:
        if value is None:
            return None

        normalized = str(value).strip()
        return normalized or None
