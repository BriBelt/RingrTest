import os
from datetime import datetime
from actions.Action import Action
from agents.BaseAgent import BaseAgent

DEBT_COMMITMENT_BASE_URL = os.getenv("DEBT_COMMITMENT_BASE_URL", "https://api.ringr.debt/v1")

DEBT_COMMITMENT_ENDPOINT = f"{DEBT_COMMITMENT_BASE_URL}/commitment"

DATE_FORMAT = "%Y-%m-%d"

class DebtAgent(BaseAgent):
    """"
    Agent responsible for handling debt-related conversations.
    It uses the ParserModel to extract structured data from the conversation and decides whether to send a commitment action.
    """

    def _decide_action(self, parsed_data: dict) -> Action | None:
        """
        Validates and normalizes 'parsed_data' for debt-related actions.
        Returns an Action to be executed or None if conditions are not met.
        """
        commitment_date = parsed_data.get("commitment_date")
        committed_amount = parsed_data.get("committed_amount")

        if commitment_date is None or committed_amount is None:
            return None

        normalized_date = self._normalize_date(commitment_date)
        normalized_amount = self._normalize_amount(committed_amount)

        if normalized_date is None or normalized_amount is None:
            return None

        return Action(
            endpoint=DEBT_COMMITMENT_ENDPOINT,
            payload={
                "commitment_date": normalized_date,
                "committed_amount": normalized_amount,
            },
        )

    @staticmethod
    def _normalize_date(value) -> str | None:
        """
        Normalizes the date string to the required format (YYYY-MM-DD).
        Returns the normalized date string or None if the input is invalid.
        """
        if not isinstance(value, str):
            return None
        try:
            parsed = datetime.strptime(value, DATE_FORMAT)
        except ValueError:
            return None
        return parsed.strftime(DATE_FORMAT)

    @staticmethod
    def _normalize_amount(value) -> float | None:
        """
        Normalizes the amount to a positive float.
        Returns the normalized amount or None if the input is invalid.
        """
        if isinstance(value, bool):
            return None
        if not isinstance(value, (int, float)):
            return None
        if value <= 0:
            return None
        return float(value)
