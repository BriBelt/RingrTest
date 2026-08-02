""" 
Tests for the DebtAgent class. 
"""
import pytest

from agents.DebtAgent import DebtAgent
from integrations.HttpClient import IntegrationClient
from models.ConversationModel import MockConversationModel
from models.ParserModel import MockParserModel

def make_agent(parsed_data_sequence: list[dict]) -> tuple[DebtAgent, IntegrationClient]:
    conversation_model = MockConversationModel()
    parser_model = MockParserModel(parsed_data_sequence)
    integration_client = IntegrationClient()
    agent = DebtAgent(conversation_model, parser_model, integration_client)
    return agent, integration_client

class TestTriggerConditions:
    @pytest.mark.parametrize(
        "commitment_date, committed_amount, should_trigger",
        [
            (None, None, False),
            ("", "", False),
            ("   ", "   ", False),
            (None, 150.75, True),
            ("2026-08-01", None, True),
            ("2026-08-01", 150.75, True)
        ],
        ids=[
            "ambos_nulos",
            "string_vacio",
            "string_espacios",
            "solo_importe_valido",
            "solo_fecha_valida",
            "compromiso_valido"
        ],
    )

    def test_combinacion_de_condiciones(self, commitment_date, committed_amount, should_trigger):
        agent, integration_client = make_agent([{"commitment_date": commitment_date, "committed_amount": committed_amount}])
        agent.handle_turn()

        assert len(integration_client.sent_requests) == (1 if should_trigger else 0)

    @pytest.mark.parametrize(
        "commitment_date, committed_amount",
          [
            ("15-08-2026", 500.0),   # formato de fecha incorrecto
            ("2026-02-30", 500.0),   # fecha inexistente
            ("2026-08-15", "quinientos"),  # importe no numérico
            ("2026-08-15", -500.0),  # importe negativo
            ("2026-08-15", True),    # bool no es un importe válido
        ],
        ids=[
            "fecha_formato_invalido",
            "fecha_inexistente",
            "importe_no_numerico",
            "importe_negativo",
            "importe_bool",
        ],
    )

    def test_condiciones_invalidas(self, commitment_date, committed_amount):
        agent, integration_client = make_agent([{"commitment_date": commitment_date, "committed_amount": committed_amount}])
        agent.handle_turn()

        assert len(integration_client.sent_requests) == []

class TestRequestContent:
    def test_request_correcta(self):
        agent, integration_client = make_agent([{"commitment_date": "2026-08-01", "committed_amount": 150.75}])
        agent.handle_turn()

        assert len(integration_client.sent_requests) == 1
        request = integration_client.sent_requests[0]

        assert request["method"] == "POST"
        assert request["url"] == "https://api.ringr.debt/v1/commitment"
        assert request["headers"]["Authorization"] == "Bearer ringr_test_token_9f3a2c1d"
        assert request["headers"]["commitment_date"] == "2026-08-01"
        assert request["headers"]["committed_amount"] == "150.75"
        assert request["body"]["commitment_date"] == "2026-08-01"
        assert request["body"]["committed_amount"] == 150.75

class TestNoDuplicates:
    def test_no_cambio_no_envio(self):
        agent, integration_client = make_agent(
            [
                {"commitment_date": None, "committed_amount": None},
                {"commitment_date": "2026-08-01", "committed_amount": 150.75},
                {"commitment_date": "2026-08-01", "committed_amount": 150.75}
            ]
        )

        for _ in range(3):
            agent.handle_turn()

        assert len(integration_client.sent_requests) == 1

    def test_cambio_dispara_envio(self):
        agent, integration_client = make_agent(
            [
                {"commitment_date": "2026-08-01", "committed_amount": 150.75},
                {"commitment_date": "2026-08-15", "committed_amount": 200.00}
            ]
        )

        for _ in range(2):
            agent.handle_turn()

        assert len(integration_client.sent_requests) == 2
