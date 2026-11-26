# FastAPI application entry point.
from fastapi import FastAPI, HTTPException

from .gemini_service import (
    GeminiInvalidResponseError,
    GeminiUnavailableError,
    classify_message,
)
from .schemas import ClassificationRequest, ClassificationResponse

app = FastAPI(
    title="Classificador de Mensagens",
    description="Classifica mensagens de clientes com Gemini.",
    version="1.0.0",
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/classify", response_model=ClassificationResponse)
def classify(request: ClassificationRequest) -> ClassificationResponse:
    try:
        return classify_message(request.message)
    except GeminiUnavailableError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except GeminiInvalidResponseError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc