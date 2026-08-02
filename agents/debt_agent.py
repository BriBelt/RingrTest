import os
from datetime import datetime
from actions.action import Action
from agents.base_agent import BaseAgent

DEBT_COMMITMENT_BASE_URL = os.getenv(
    "DEBT_COMMITMENT_BASE_URL", "https://api.ringr.debt/v1"
)
DEBT_COMMITMENT_ENDPOINT = f"{DEBT_COMMITMENT_BASE_URL}/commitment"

DATE_FORMAT = "%Y-%m-%d"

class DebtAgent(BaseAgent):
    """"
    Agent responsible for handling debt-related conversations.
    It uses the ParserModel to extract structured data from the conversation and decides whether to send a commitment action.
    """

    def _decide_action(self, parsed_data: dict) -> Action | None:
        commitment_date = self._normalize_commitment_date(
            parsed_data.get("commitment_date")
        )
        committed_amount = self._normalize_committed_amount(
            parsed_data.get("committed_amount")
        )

        if commitment_date is None or committed_amount is None:
            return None

        extra_headers = {
            key: str(value)
            for key, value in parsed_data.items()
            if value is not None
        }

        return Action(
            endpoint=DEBT_COMMITMENT_ENDPOINT,
            payload={
                "commitment_date": commitment_date,
                "committed_amount": committed_amount,
            },
            headers=extra_headers,
        )

    @staticmethod
    def _normalize_commitment_date(value: object) -> str | None:
        if value is None or isinstance(value, bool):
            return None

        if not isinstance(value, str):
            return None

        candidate = value.strip()
        if not candidate:
            return None

        try:
            parsed = datetime.strptime(candidate, DATE_FORMAT)
        except ValueError:
            return None

        return parsed.strftime(DATE_FORMAT)

    @staticmethod
    def _normalize_committed_amount(value: object) -> float | None:
        if value is None or isinstance(value, bool):
            return None

        if isinstance(value, (int, float)):
            amount = float(value)
        elif isinstance(value, str):
            candidate = value.strip()
            if not candidate:
                return None
            try:
                amount = float(candidate)
            except ValueError:
                return None
        else:
            return None

        if amount <= 0:
            return None

        return amount
