# Classificador de Mensagens

API que recebe mensagens de clientes, usa o Gemini para classificá-las e prepara o resultado para encaminhamento no n8n.

## Problema

Mensagens chegam sem triagem uniforme e podem ser classificadas manualmente em setores diferentes.

## Solução

O fluxo `cliente -> FastAPI -> Gemini -> n8n` valida a entrada, gera categoria, urgência, setor, resumo e confiança e encaminha o resultado por categoria.

## Tecnologias

- Python 3.12
- FastAPI
- Pydantic
- Google Gemini SDK
- n8n
- Docker e Docker Compose
- pytest

## Categorias e setores

- Categorias: `duvida`, `reclamacao`, `solicitacao`, `outro`
- Urgência: `baixa`, `media`, `alta`
- Setores: `Atendimento`, `Suporte Técnico`, `Financeiro`, `Comercial`, `Outro`

## Estrutura

```text
app/
  main.py
  schemas.py
  gemini_service.py
  prompt.py
tests/test_api.py
n8n/fluxo-classificacao.json
docs/images/
```

## Configuração

Copie o exemplo e configure a chave localmente:

```env
GEMINI_API_KEY=sua-chave-aqui
GEMINI_MODEL=gemini-2.5-flash

```

Nunca confirme `.env` ou uma chave real no repositório.

## Executar sem Docker

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Documentação interativa:

```text
http://localhost:8000/docs
```

## Executar com Docker

```powershell
docker compose up --build
```

- API: `http://localhost:8000`
- n8n: `http://localhost:5678`

No n8n, use `http://api:8000/classify` como URL HTTP. Fora do Docker, use `http://host.docker.internal:8000/classify`.

## Endpoints

### Health check

```http
GET /health
```

### Classificar

```http
POST /classify
Content-Type: application/json
```

```json
{
  "message": "Meu pedido ainda não chegou e já passou do prazo.",
  "customer_id": "CLI-123"
}
```

Resposta:

```json
{
  "categoria": "reclamacao",
  "urgencia": "alta",
  "setor": "Comercial",
  "resumo": "Cliente reclama sobre atraso no pedido.",
  "confianca": 0.97
}
```

## Testes

```powershell
pytest
```

Os testes substituem o Gemini por respostas simuladas e cobrem dúvida, reclamação, solicitação, entrada vazia e health check.

## Fluxo n8n

Importe `n8n/fluxo-classificacao.json` no n8n. O fluxo contém:

1. Webhook `POST /classificar-mensagem`
2. Padronização dos campos
3. HTTP Request para a API FastAPI
4. Switch por categoria
5. Encaminhamento interno por categoria
6. Resposta ao webhook

Entrada esperada:

```json
{
  "message": "Minha fatura veio com um valor incorreto.",
  "customer_id": "CLI-123"
}
```

Resposta esperada:

```json
{
  "status": "processado",
  "dados": {
    "categoria": "reclamacao",
    "urgencia": "media",
    "setor": "Financeiro",
    "resumo": "Cliente informa divergência no valor da fatura.",
    "confianca": 0.96
  }
}
```

## Evidências

Os prints do fluxo podem ser colocados em `docs/images/` e referenciados aqui após a execução no n8n:

- ![Fluxo completo](docs/images/01-fluxo-completo.png)
- ![Webhook configurado](docs/images/02-webhook-configurado.png)
- ![HTTP Request](docs/images/03-http-request.png)
- ![Resposta da API](docs/images/04-resposta-api.png)
- ![Switch de categorias](docs/images/05-switch-categorias.png)
- ![Execução concluída com sucesso](docs/images/06-execucao-sucesso.png)

## Limitações

- Depende de chave válida do Gemini.
- Depende da disponibilidade do Gemini
- A qualidade da classificação depende do conteúdo da mensagem.
- Mensagens ambíguas podem receber `outro`.
- Os destinos do workflow demonstrativo são registros internos, não integrações externas reais.

## Melhorias futuras

- Persistir histórico em banco de dados.
- Enviar encaminhamentos para Telegram, Discord ou Google Sheets.
- Implementar autenticação no webhook.
- Adicionar filas e retentativas para indisponibilidade temporária.
