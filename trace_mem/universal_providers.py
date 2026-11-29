"""Transport-independent extraction contract and offline request builders.

Remote builders return JSON only. The practice application has no cloud transport.
"""
from typing import Callable, Protocol


class ExtractionProvider(Protocol):
    def generate(self, task: str, system: str, payload: str,
                 validate: Callable[[str], object]) -> str: ...


def structured_request(family, model, system, text, schema, output_limit=256):
    if not model or not isinstance(schema, dict) or not 1 <= output_limit <= 4096:
        raise ValueError("Expected a model, schema and bounded output capacity")
    dialogue = [{"role": "system", "content": system}, {"role": "user", "content": text}]
    if family == "ollama":
        return {"model": model, "messages": dialogue, "format": schema, "stream": False,
                "options": {"temperature": 0, "num_predict": output_limit}}
    if family == "openai-compatible":
        return {"model": model, "messages": dialogue, "max_completion_tokens": output_limit,
                "response_format": {"type": "json_schema", "json_schema": {
                    "name": "memory_selection", "schema": schema, "strict": True}}}
    if family == "anthropic":
        return {"model": model, "system": system, "messages": dialogue[1:], "max_tokens": output_limit,
                "output_config": {"format": {"type": "json_schema", "schema": schema}}}
    if family == "gemini":
        return {"systemInstruction": {"parts": [{"text": system}]},
                "contents": [{"role": "user", "parts": [{"text": text}]}],
                "generationConfig": {"responseMimeType": "application/json",
                                     "responseJsonSchema": schema, "maxOutputTokens": output_limit}}
    raise ValueError("Unknown provider family")


def ollama_capabilities(show):
    """Read only advertised metadata. Missing capabilities stay unknown."""
    advertised = show.get("capabilities")
    info = show.get("model_info", {})
    architecture = info.get("general.architecture")
    return {"context_limit": info.get(f"{architecture}.context_length"),
            "tools": "tools" in advertised if isinstance(advertised, list) else None,
            "structured_outputs": None, "streaming": None}
