"""
Represents an action to be executed by the agent.
Does not contain any logic, only the endpoint and payload to be sent to the integration client.
Purposelly dumb, as it does not know nothing regarding HTTP, authentication, or Bearer tokens.
"""

from dataclasses import dataclass, field

@dataclass(frozen=True)
class Action:
    """
    Represents an action to be executed by the agent.
    It contains the endpoint and payload to be sent to the integration client.
    """

    endpoint: str
    # Purposelly using field(default_factory=dict) to avoid mutable default argument issues.
    payload: dict = field(default_factory=dict)

    def dedup_key(self) -> tuple:
        """
        Returns a unique key for this action based on its endpoint and payload.
        This is used to avoid sending duplicate actions in the same conversation.
        """
        # Convert the payload dictionary to a sorted tuple of items to ensure consistent ordering for deduplication.
        return (self.endpoint, tuple(sorted(self.payload.items())))