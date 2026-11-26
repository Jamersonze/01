from fastapi.testclient import TestClient

from app.main import app
import app.main as main_module
from app.schemas import ClassificationResponse


client = TestClient(app)


def mock_result(category: str):
    return ClassificationResponse(
        categoria=category,
        urgencia="baixa",
        setor="Atendimento",
        resumo="Resumo de teste.",
        confianca=0.95,
    )


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_classify_duvida(monkeypatch):
    monkeypatch.setattr(main_module, "classify_message", lambda _: mock_result("duvida"))
    response = client.post("/classify", json={"message": "Quais sao os planos?"})
    assert response.status_code == 200
    assert response.json()["categoria"] == "duvida"


def test_classify_reclamacao(monkeypatch):
    monkeypatch.setattr(main_module, "classify_message", lambda _: mock_result("reclamacao"))
    response = client.post("/classify", json={"message": "Meu pedido atrasou"})
    assert response.status_code == 200
    assert response.json()["categoria"] == "reclamacao"


def test_classify_solicitacao(monkeypatch):
    monkeypatch.setattr(main_module, "classify_message", lambda _: mock_result("solicitacao"))
    response = client.post("/classify", json={"message": "Quero alterar meu endereco"})
    assert response.status_code == 200
    assert response.json()["categoria"] == "solicitacao"


def test_empty_message_is_invalid():
    response = client.post("/classify", json={"message": "   "})
    assert response.status_code == 422
