# Ringr Agents — Prueba técnica Delivery Engineer

Implementación orientada a objetos en Python de dos agentes conversacionales:

- `DebtAgent`
- `AssistanceAgent`

Cada agente procesa un turno de conversación, extrae información estructurada y,
si se cumplen las condiciones de negocio, ejecuta una acción mediante una
integración HTTP simulada.

## Estructura

```text
Ringr/
├── agents/
│   ├── base_agent.py
│   ├── debt_agent.py
│   └── assistance_agent.py
├── actions/
│   └── action.py
├── integrations/
│   └── http_client.py
├── models/
│   ├── conversation_model.py
│   └── parser_model.py
├── tests/
│   ├── test_debt_agent.py
│   └── test_assistance_agent.py
└── MODELS.md
```

## Arquitectura

### `BaseAgent`
`BaseAgent.handle_turn()` orquesta el flujo de cada turno:

1. obtiene la respuesta con `ConversationModel.answer_user()`
2. obtiene datos estructurados con `ParserModel.parse_data()`
3. valida y normaliza la información
4. decide si debe ejecutar una acción
5. ejecuta la acción mediante la integración HTTP simulada

### Agentes concretos
- `DebtAgent` registra compromisos de pago.
- `AssistanceAgent` registra solicitudes de asistencia.

Ambos heredan de `BaseAgent` y definen su propia lógica de decisión.

### `Action`
`Action` representa la acción a ejecutar e incluye:

- `endpoint`
- `payload`
- `headers` adicionales del parser

No conoce detalles de HTTP, autenticación ni deduplicación.

### `IntegrationClient`
Simula el envío HTTP. Construye la request con:

- `POST`
- URL del endpoint
- `Authorization: Bearer ringr_test_token_9f3a2c1d`
- headers adicionales devueltos por el parser
- body con el payload de la acción

## Modelos

`ConversationModel` y `ParserModel` se modelan como `Protocol`, porque son
contratos estructurales y no requieren herencia obligatoria.

En los tests se usan mocks:

- `MockConversationModel`
- `MockParserModel`

## Flujo de `handle_turn`

Cada turno sigue este orden:

1. el agente obtiene una respuesta del modelo conversacional
2. el parser devuelve los datos estructurados del turno
3. el agente valida y normaliza esos datos
4. el agente decide si debe crear una acción
5. si corresponde, la acción se envía mediante la integración simulada

## Reglas de negocio

### `DebtAgent`
Se ejecuta solo cuando existen ambos campos:

- `commitment_date`
- `committed_amount`

Endpoint:
`https://api.ringr.debt/v1/commitment`

### `AssistanceAgent`
Se ejecuta cuando existe una solicitud válida en `request`.

Endpoint:
`https://api.ringr.assistance/v1/request`

## No duplicados

El proyecto evita reenviar la misma acción durante una conversación.

La deduplicación se basa en la combinación de:

- endpoint
- payload efectivo

## Simulación de integraciones

Las integraciones son simuladas.  
No se realizan llamadas reales a servicios externos.

El cliente HTTP solo construye y almacena las requests para permitir su
inspección en tests.

## Tests

Los tests cubren:

- condiciones de disparo
- construcción correcta de la request
- headers de autenticación
- headers adicionales
- prevención de duplicados

## Ejecución

```bash
python3 -m pytest -v
```

## Decisiones técnicas

- uso de OOP para permitir extensibilidad
- separación entre lógica de agente, modelo e integración
- simulación de integraciones para evitar llamadas reales
- mocks para facilitar testabilidad
- `Protocol` para definir contratos flexibles
- propagación de headers adicionales del parser en la request