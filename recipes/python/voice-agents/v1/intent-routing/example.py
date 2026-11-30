"""Intent-based voice agent routing — classifies caller intent via function calling
and switches agent persona with send_update_prompt. No IVR menu needed."""
import json
from deepgram import DeepgramClient
from deepgram.agent.v1.types import (
    AgentV1FunctionCallRequest, AgentV1SendFunctionCallResponse, AgentV1Settings,
    AgentV1SettingsAgent, AgentV1SettingsAgentListen,
    AgentV1SettingsAgentListenProvider_V1, AgentV1SettingsAudio,
    AgentV1SettingsAudioInput, AgentV1UpdatePrompt)
from deepgram.core.events import EventType
from deepgram.types.speak_settings_v1 import SpeakSettingsV1
from deepgram.types.speak_settings_v1provider import SpeakSettingsV1Provider_Deepgram
from deepgram.types.think_settings_v1 import ThinkSettingsV1
from deepgram.types.think_settings_v1provider import ThinkSettingsV1Provider_OpenAi

PROMPTS = {"orders": "You are an order-status specialist. Help track or cancel orders.",
    "support": "You are a technical support engineer. Troubleshoot issues step by step.",
    "billing": "You are a billing specialist. Help with invoices and payments."}
ROUTE_FN = {"name": "route_to_agent", "description": "Route caller to specialist",
    "parameters": {"type": "object", "required": ["department"],
        "properties": {"department": {"type": "string", "enum": list(PROMPTS)}}}}

client = DeepgramClient()
with client.agent.v1.connect() as agent:
    agent.send_settings(AgentV1Settings(
        audio=AgentV1SettingsAudio(input=AgentV1SettingsAudioInput(encoding="linear16", sample_rate=24000)),
        agent=AgentV1SettingsAgent(
            listen=AgentV1SettingsAgentListen(provider=AgentV1SettingsAgentListenProvider_V1(type="deepgram", model="nova-3")),
            think=ThinkSettingsV1(provider=ThinkSettingsV1Provider_OpenAi(type="open_ai", model="gpt-4o-mini"),
                prompt="You are a switchboard. Greet the caller, ask how to help, then call route_to_agent. Departments: orders, support, billing.",
                functions=[ROUTE_FN]),
            speak=SpeakSettingsV1(provider=SpeakSettingsV1Provider_Deepgram(type="deepgram", model="aura-2-thalia-en")))))
    print("Switchboard ready — listening for caller intent")

    def on_message(msg) -> None:
        if isinstance(msg, AgentV1FunctionCallRequest) and msg.name == "route_to_agent":
            dept = json.loads(getattr(msg, "input", "{}")).get("department", "support")
            print(f"Routing to: {dept}")
            agent.send_update_prompt(AgentV1UpdatePrompt(prompt=PROMPTS[dept]))
            agent.send_function_call_response(AgentV1SendFunctionCallResponse(
                type="FunctionCallResponse", id=msg.id, name=msg.name, content=f'{{"routed_to":"{dept}"}}'))
        elif isinstance(msg, bytes):
            print(f"Agent audio: {len(msg)} bytes")
        else:
            print(f"Event: {getattr(msg, 'type', type(msg).__name__)}")

    agent.on(EventType.OPEN, lambda _: print("Connection opened"))
    agent.on(EventType.MESSAGE, on_message)
    agent.on(EventType.CLOSE, lambda _: print("Connection closed"))
    agent.start_listening()
