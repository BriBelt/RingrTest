from agents.assistance_agent import AssistanceAgent
from agents.debt_agent import DebtAgent
from integrations.http_client import IntegrationClient
from models.conversation_model import MockConversationModel
from models.parser_model import MockParserModel

def run_debt_agent() -> None:
    """
    Simulates a conversation with the DebtAgent, demonstrating its ability to parse structured data and decide on actions.
    """
    # Simulated conversation and parsed data for the DebtAgent
    print("-" * 40)
    print("Simulación de conversación con DebtAgent en 3 turnos")
    print("-" * 40)

    conversation_model = MockConversationModel(
        response_sequence=[
            "¿Cuál sería la fecha en que te comprometes a pagar la deuda?",
            "Perfecto, ¿qué importe puedes comprometerte a pagar?",
            "Gracias, queda registrado tu compromiso de pago."
        ]
    )

    parser_model = MockParserModel(
        parsed_data_sequence=[
            {"commitment_date": None, "committed_amount": None},
            {"commitment_date": "2026-08-01", "committed_amount": 150.75},
            {"commitment_date": "2026-08-01", "committed_amount": 150.75}
        ]
    )

    integration_client = IntegrationClient()
    agent = DebtAgent(conversation_model, parser_model, integration_client)

    for turn in range(1, 4):
        print(f"\nTurno {turn}:")
        response = agent.handle_turn()
        print(f"Respuesta del agente: {response}")

    print(f"\nAcciones enviadas al cliente de integración: {len(integration_client.sent_requests)}")
    for request in integration_client.sent_requests:
        print(request)

def run_assistance_agent() -> None:
    print("\n" + "-" * 40)
    print("Simulación de conversación con AssistanceAgent en 2 turnos")
    print("-" * 40)

    conversation_model = MockConversationModel(
        response_sequence=[
            "¿En qué puedo ayudarte hoy?",
            "Gracias por tu solicitud, la estamos procesando."
        ]
    )

    parser_model = MockParserModel(
        parsed_data_sequence=[
            {"request": None},
            {"request": "Necesito asistencia con mi factura."}
        ]
   )

    integration_client = IntegrationClient()
    agent = AssistanceAgent(conversation_model, parser_model, integration_client)
    for turn in range(1, 3):
        print(f"\nTurno {turn}:")
        response = agent.handle_turn()
        print(f"Respuesta del agente: {response}")

    print(f"\nAcciones enviadas al cliente de integración: {len(integration_client.sent_requests)}")
    for request in integration_client.sent_requests:
        print(request)

if __name__ == "__main__":
    run_debt_agent()
    run_assistance_agent()