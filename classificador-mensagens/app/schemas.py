from typing import Literal

from pydantic import BaseModel, Field, field_validator


Categoria = Literal["duvida", "reclamacao", "solicitacao", "outro"]
Urgencia = Literal["baixa", "media", "alta"]
Setor = Literal["Atendimento", "Suporte Técnico", "Financeiro", "Comercial", "Outro"]


class ClassificationRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    customer_id: str | None = Field(default=None, max_length=100)

    @field_validator("message")
    @classmethod
    def message_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("message nao pode estar vazio")
        return value.strip()


class ClassificationResponse(BaseModel):
    categoria: Categoria
    urgencia: Urgencia
    setor: Setor
    resumo: str = Field(..., min_length=1, max_length=500)
    confianca: float = Field(..., ge=0, le=1)
