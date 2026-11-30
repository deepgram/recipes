# Intent-Based Agent Routing

Automatically route callers to the right specialist agent based on what they say — no phone menu or button presses required. The voice agent acts as a switchboard operator that listens to the caller's natural speech, classifies their intent using function calling, and dynamically switches its persona to match the appropriate department.

## How it works

1. The agent starts as a **switchboard operator** with a greeting prompt and a `route_to_agent` function definition
2. The caller describes their need in natural language (e.g., "I need to check on my order")
3. The LLM classifies the intent and calls `route_to_agent` with the matching department
4. The handler calls `send_update_prompt()` to swap the agent's system prompt to the specialist persona
5. The agent seamlessly continues the conversation as the specialist — no reconnection needed

## Key parameters

| Parameter | Value | Purpose |
|---|---|---|
| `functions` | `[ROUTE_FN]` | Defines the `route_to_agent` tool for the LLM to call |
| `send_update_prompt()` | `AgentV1UpdatePrompt(prompt=...)` | Switches agent persona mid-session |
| `send_function_call_response()` | `AgentV1SendFunctionCallResponse(...)` | Returns routing result so the LLM can confirm |

## Specialist agents

| Department | Persona |
|---|---|
| `orders` | Order-status specialist — tracking, modification, cancellation |
| `support` | Technical support engineer — step-by-step troubleshooting |
| `billing` | Billing specialist — invoices, payments, account charges |

## Prerequisites

- A [Deepgram API key](https://console.deepgram.com/) with voice agent permissions
- Python 3.10+
- An OpenAI API key set as `OPENAI_API_KEY` (used by the think stage)

```bash
export DEEPGRAM_API_KEY="your-deepgram-key"
export OPENAI_API_KEY="your-openai-key"
pip install deepgram-sdk==v7.19.0
```

## Run

```bash
python example.py
```

## Example output

```
Connection opened
Switchboard ready — listening for caller intent
Event: SettingsApplied
Event: ConversationText
Routing to: support
Event: ConversationText
Agent audio: 4096 bytes
Agent audio: 4096 bytes
```

When the caller says "my laptop won't connect to WiFi", the agent detects a `support` intent, switches to the technical support persona, and immediately begins troubleshooting — all within the same WebSocket session.
