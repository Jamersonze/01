import json
import logging
import os
import re

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import ValidationError

from .prompt import build_classification_prompt
from .schemas import ClassificationResponse

logger = logging.getLogger(__name__)

load_dotenv()


class GeminiUnavailableError(RuntimeError):
    pass


class GeminiInvalidResponseError(RuntimeError):
    pass


def _extract_json(text: str) -> dict:
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.I)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        value = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise GeminiInvalidResponseError("O Gemini retornou JSON invalido") from exc
    if not isinstance(value, dict):
        raise GeminiInvalidResponseError("O Gemini retornou um formato invalido")
    return value


def classify_message(message: str) -> ClassificationResponse:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise GeminiUnavailableError("GEMINI_API_KEY nao configurada")

    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model,
            contents=build_classification_prompt(message),
            config=types.GenerateContentConfig(
                temperature=0.1,
                max_output_tokens=300,
                response_mime_type="application/json",
            ),
        )
    except Exception as exc:
        logger.exception("Gemini request failed (model=%s)", model)
        raise GeminiUnavailableError("Falha ao chamar o Gemini") from exc

    text = getattr(response, "text", None)
    if not text:
        raise GeminiInvalidResponseError("O Gemini retornou uma resposta vazia")

    payload = _extract_json(text)
    try:
        return ClassificationResponse.model_validate(payload)
    except ValidationError as exc:
        raise GeminiInvalidResponseError("A resposta do Gemini falhou na validacao") from exc