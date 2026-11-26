# Plano de Construção — Classificador de Mensagens com Gemini, FastAPI e n8n

## 1. Definir o escopo

Crie uma solução em que o usuário envie uma mensagem de cliente e receba:

- Categoria:
  - `duvida`
  - `reclamacao`
  - `solicitacao`
  - `outro`
- Nível de urgência:
  - `baixa`
  - `media`
  - `alta`
- Resumo curto da mensagem
- Setor sugerido:
  - Atendimento
  - Suporte Técnico
  - Financeiro
  - Comercial
  - Outro
- Confiança da classificação entre `0` e `1`

Exemplo de resposta:

```json
{
  "categoria": "reclamacao",
  "urgencia": "alta",
  "setor": "Suporte Técnico",
  "resumo": "Cliente relata falha recorrente no acesso à conta.",
  "confianca": 0.96
}
```

## 2. Organizar o repositório

Estrutura sugerida:

```text
classificador-mensagens/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── schemas.py
│   ├── gemini_service.py
│   └── prompt.py
├── tests/
│   └── test_api.py
├── docs/
│   └── images/
├── n8n/
│   └── fluxo-classificacao.json
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## 3. Configurar o ambiente Python

Crie o ambiente virtual:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Adicione no `requirements.txt`:

```text
fastapi
uvicorn[standard]
pydantic
google-genai
python-dotenv
httpx
pytest
```

Instale:

```powershell
pip install -r requirements.txt
```

No `.env.example`, inclua:

```env
GEMINI_API_KEY=sua-chave-aqui
GEMINI_MODEL=gemini-2.5-flash
API_HOST=0.0.0.0
API_PORT=8000
```

Não coloque o valor da chave no repositório.

## 4. Criar os modelos de entrada e saída

Crie modelos Pydantic para validar os dados.

Entrada:

```json
{
  "message": "Não consigo acessar minha conta desde ontem.",
  "customer_id": "CLI-123"
}
```

Saída:

```json
{
  "categoria": "reclamacao",
  "urgencia": "alta",
  "setor": "Suporte Técnico",
  "resumo": "Cliente informa que está sem acesso à conta.",
  "confianca": 0.95
}
```

Permita apenas os valores definidos na API. Isso evita mensagens imprevisíveis retornadas pelo modelo.

## 5. Construir o prompt estruturado

Armazene o prompt em `app/prompt.py`. Ele deve:

- Receber apenas a mensagem do cliente.
- Informar as categorias permitidas.
- Informar os setores disponíveis.
- Solicitar urgência e resumo.
- Exigir resposta exclusivamente em JSON válido.
- Proibir texto explicativo fora do objeto JSON.
- Definir como trabalhar com mensagens ambíguas.

Modelo:

```text
Você é um classificador de mensagens de atendimento.

Classifique a mensagem usando somente estes valores:
- categoria: duvida, reclamacao, solicitacao, outro
- urgencia: baixa, media, alta
- setor: Atendimento, Suporte Técnico, Financeiro, Comercial, Outro

Analise o significado da mensagem e não palavras isoladas.
Quando houver dúvida, use "outro".
Retorne somente um objeto JSON com esta estrutura:

{
  "categoria": "string",
  "urgencia": "string",
  "setor": "string",
  "resumo": "string",
  "confianca": 0.0
}

Mensagem:
{message}
```

Mantenha exemplos de classificação no prompt ou em um arquivo separado para melhorar o resultado.

## 6. Integrar o Gemini ao backend

No `gemini_service.py`:

1. Leia a chave e o nome do modelo das variáveis de ambiente.
2. Inicialize o cliente Gemini.
3. Envie o prompt criado pela aplicação.
4. Solicite resposta JSON.
5. Verifique se o JSON é válido.
6. Valide os dados usando Pydantic.
7. Retorne um código de erro apropriado caso o modelo falhe.

Faça a integração com o SDK oficial do Gemini, por exemplo:

```python
from google import genai
```

Configuração recomendada:

- Modelo rápido e econômico para demonstração.
- Temperatura baixa, como `0.1`.
- Tamanho máximo de resposta limitado.
- Timeout na chamada HTTP.
- Validação da resposta antes de enviar ao n8n.

## 7. Criar os endpoints da API

### Health check

```http
GET /health
```

Resposta:

```json
{
  "status": "ok"
}
```

### Classificar mensagem

```http
POST /classify
Content-Type: application/json
```

Entrada:

```json
{
  "message": "Meu pedido ainda não chegou e já passou do prazo.",
  "customer_id": "CLI-123"
}
```

Saída:

```json
{
  "categoria": "reclamacao",
  "urgencia": "alta",
  "setor": "Comercial",
  "resumo": "Cliente reclama sobre atraso no pedido.",
  "confianca": 0.97
}
```

Usos recomendados:

- `200`: classificação concluída.
- `422`: dados inválidos na entrada.
- `500`: falha interna ou integração indisponível.
- `502`: resposta inválida do Gemini.

Inicie a API:

```powershell
uvicorn app.main:app --reload
```

Acesse a documentação em:

```text
http://localhost:8000/docs
```

## 8. Testar a API antes do n8n

Crie pelo menos quatro testes:

- Classificação de dúvida.
- Classificação de reclamação.
- Classificação de solicitação.
- Entrada vazia ou inválida.

Para não depender da internet em todos os testes, substitua o serviço Gemini por uma implementação simulada.

Execute:

```powershell
pytest
```

Exemplos para validar manualmente:

```powershell
curl -X POST "http://localhost:8000/classify" `
  -H "Content-Type: application/json" `
  -d '{\"message\":\"Gostaria de saber quais são os planos disponíveis\"}'
```

## 9. Montar o fluxo no n8n

A estrutura mínima do fluxo deve conter:

1. **Webhook**
2. **Edit Fields**
3. **HTTP Request**
4. **Switch ou IF**
5. **Set Nodes por categoria**
6. **Respond to Webhook**

### 9.1. Webhook

Configure:

- Método: `POST`
- Caminho: `classificar-mensagem`
- Tipo de resposta: `Using Respond to Webhook Node`

Entrada esperada:

```json
{
  "message": "Minha fatura veio com um valor incorreto.",
  "customer_id": "CLI-123"
}
```

### 9.2. Edit Fields

Padronize:

```text
message
customer_id
received_at
```

Use um identificador único para o atendimento, como:

```text
ATD-{{ $now.format('yyyyMMddHHmmss') }}-{{ $randomString(6) }}
```

### 9.3. HTTP Request

Configure:

- Método: `POST`
- URL:
  - Desenvolvimento: `http://host.docker.internal:8000/classify`
  - Docker: `http://api:8000/classify`
- Header: `Content-Type: application/json`
- Body: JSON
- Timeout: aproximadamente `30` segundos
- Habilite o tratamento de erro para a resposta da API

Corpo:

```json
{
  "message": "{{ $json.message }}",
  "customer_id": "{{ $json.customer_id }}"
}
```

### 9.4. Dividir o resultado por categoria

Use um node `Switch` com as condições:

- `duvida`
- `reclamacao`
- `solicitacao`
- `outro`

Para demonstrar o encaminhamento, use o próprio n8n para:

- Alterar uma planilha.
- Enviar uma mensagem ao Discord ou Telegram.
- Criar uma tarefa.
- Registrar o resultado em Google Sheets.
- Retornar os dados ao remetente.

Não use serviços externos caso não seja necessário, mas mantenha pelo menos um encaminhamento real no fluxo.

### 9.5. Responder ao webhook

Retorne a saída da API e adicione:

```json
{
  "status": "processado",
  "dados": "{{$json}}"
}
```

## 10. Criar uma demonstração completa

Use pelo menos três mensagens:

- Uma dúvida:
  - “Quais são as formas de pagamento disponíveis?”
- Uma reclamação:
  - “Meu pedido atrasou e ninguém resolveu o problema.”
- Uma solicitação:
  - “Gostaria de solicitar a alteração do meu endereço.”

Testes adicionais:

- Mensagem vazia.
- Mensagem ambígua.
- Texto em outra categoria.
- Falha temporária da API.
- Resposta inválida do modelo.

## 11. Configurar o Docker, como diferencial

Dockerfile:

```dockerfile
FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Compose mínimo:

```yaml
services:
  api:
    build: .
    env_file:
      - .env
    ports:
      - "8000:8000"

  n8n:
    image: n8nio/n8n
    ports:
      - "5678:5678"
    volumes:
      - n8n_data:/data
    environment:
      - N8N_SECURE_COOKIE=false

volumes:
  n8n_data:
```

No Windows, ajuste o volume caso haja problemas de acesso.

## 12. Documentar o fluxo do n8n

Capture as evidências solicitadas no desafio:

- Fluxo completo com todos os nodes conectados.
- Uma execução concluída.
- Configuração do Webhook.
- Configuração do HTTP Request.
- Configuração do Edit Fields.
- Configuração do Switch.
- Configuração dos destinos por categoria.
- Configuração do Respond to Webhook.
- Dados recebidos e processados em uma execução real.

Organize em:

```text
docs/images/
├── 01-fluxo-completo.png
├── 02-webhook-configurado.png
├── 03-http-request.png
├── 04-resposta-api.png
├── 05-switch-categorias.png
└── 06-execucao-sucesso.png
```

Adicione uma pequena explicação abaixo de cada print no README.

Também exporte o workflow:

```text
n8n/fluxo-classificacao.json
```

## 13. Escrever o README

O README deve conter:

- Apresentação da ideia.
- Problema escolhido.
- Solução proposta.
- Tecnologias utilizadas.
- Arquitetura.
- Funcionamento da API.
- Funcionamento do fluxo no n8n.
- Variáveis de ambiente.
- Como executar sem Docker.
- Como executar com Docker.
- Como testar.
- Exemplos de requisição.
- Imagens do fluxo.
- Limitações.
- Possíveis melhorias.
- Link do repositório.

## 14. Preparar o repositório no GitHub

Antes do envio:

- Remova arquivos temporários.
- Verifique se `.env` está no `.gitignore`.
- Confirme que o modelo pode ser executado a partir do README.
- Inclua `.env.example`.
- Não publique a chave da API.
- Não publique credenciais do n8n.
- Teste o projeto em uma máquina limpa ou com ambiente novo.
- Exporte o fluxo do n8n sem dados privados.
- Verifique se os prints são legíveis.
- Confirme que os endpoints funcionam.

## 15. Ordem recomendada de execução

1. Criar a API.
2. Definir e testar o schema de resposta.
3. Integrar o Gemini.
4. Testar o backend diretamente.
5. Criar o Webhook no n8n.
6. Conectar o n8n à API.
7. Implementar o encaminhamento por categoria.
8. Registrar resultados.
9. Testar sucesso e falha.
10. Exportar o fluxo.
11. Capturar os prints.
12. Escrever o README.
13. Publicar no GitHub.
14. Revisar o repositório como se fosse um avaliador externo.

A entrega principal demonstra não apenas a resposta da IA, mas principalmente a integração entre **gemini → FastAPI → n8n → encaminhamento da mensagem**.