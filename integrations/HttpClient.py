"""
Simulation of an HTTP client for integration testing.
Deliberately dumb, as it does not actually know the rules, duplicates nor
which Agent is using it. Only knows how to create the request and store it in a list for later inspection.
"""

import os

from actions.Action import Action

DEFAULT_BEARER_TOKEN = "ringr_test_token_9f3a2c1d"

class IntegrationClient:
    def __init__(self, bearer_token: str = DEFAULT_BEARER_TOKEN) -> None:
        self._bearer_token = bearer_token or os.environ.get("BEARER_TOKEN", DEFAULT_BEARER_TOKEN)

        self.sent_requests: list[dict] = []

    def send(self, action: Action) -> dict:
        """
        Creates the HTTP request for action and "sends it".
        Headers: 
            - Authorization: Bearer <token> + action.payload
        """ 
        
        request = {
            "method": "POST",
            "url": action.endpoint,
            "headers": self._build_headers(action),
            "body": action.payload,
        }

        self.sent_requests.append(request)

        return {"status_code": 200, "body": {"ok": True}}

    def _build_headers(self, action: Action) -> dict:
        headers = {
            "Authorization": f"Bearer {self._bearer_token}",
            "Content-Type": "application/json",
        }
        
        # Extra headers: Parsed json data, with same name and serialized.
        for key, value in action.payload.items():
            headers[key] = str(value)

        return headers