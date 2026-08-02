import pytest

from agents.AssistanceAgent import AssistanceAgent
from integrations.HttpClient import IntegrationClient
from models.ConversationModel import MockConversationModel
from models.ParserModel import MockParserModel

def make_agent(parsed_data_sequence: list[dict]) -> tuple[AssistanceAgent, IntegrationClient]:
    conversation_model = MockConversationModel()
    parser_model = MockParserModel(parsed_data_sequence)
    integration_client = IntegrationClient()
    agent = AssistanceAgent(conversation_model, parser_model, integration_client)
    return agent, integration_client

class TestTriggerConditions:
    @pytest.mark.parametrize(
        "request_value, should_trigger",
        [
            (None, False),
            ("", False),
            ("   ", False),
            ("Necesito asistencia con mi factura.", True)
        ],
        ids=[
            "sin_solicitud",
            "string_vacio",
            "string_espacios",
            "solicitud_valida",
        ],
    )

    def test_valor_de_solicitud(self, request_value, should_trigger):
        agent, integration_client = make_agent([{"request": request_value}])
        agent.handle_turn()

        assert len(integration_client.sent_requests) == (1 if should_trigger else 0)

    def test_corta_espacios(self):
        agent, integration_client = make_agent([{"request": "   Necesito asistencia con mi factura.   "}])
        agent.handle_turn()

        assert integration_client.sent_requests[0]["body"]["request"] == ("Necesito asistencia con mi factura.")

class TestRequestContent:
    def test_correct_request(self):
        agent, integration_client = make_agent([{"request": "Necesito asistencia con mi factura."}])
        agent.handle_turn()

        assert len(integration_client.sent_requests) == 1
        request = integration_client.sent_requests[0]
        assert request["method"] == "POST"
        assert request["url"] == "https://api.ringr.assistance/v1/requests"
        assert request["headers"]["Authorization"] == "Bearer ringr_test_token_9f3a2c1d"
        assert request["body"]["request"] == "Necesito asistencia con mi factura."

class TestNoDuplicates:
    def test_no_change_no_send(self):
        agent, integration_client = make_agent(
        [
            {"request": None},
            {"request": "Necesito asistencia con mi factura."},
            {"request": "Necesito asistencia con mi factura."}
        ]
    )

        for _ in range(3):
           agent.handle_turn()

        assert len(integration_client.sent_requests) == 1

    def test_change_triggers_send(self):
        agent, integration_client = make_agent(
            [
                {"request": "Necesito asistencia con mi factura."},
                {"request": "Necesito asistencia con mi factura y un reembolso."}
            ]
        )

        for _ in range(2):
            agent.handle_turn()

        assert len(integration_client.sent_requests) == 2