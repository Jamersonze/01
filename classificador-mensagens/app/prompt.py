CLASSIFICATION_PROMPT = """Voce e um classificador de mensagens de atendimento.

Classifique a mensagem usando somente estes valores:
- categoria: duvida, reclamacao, solicitacao, outro
- urgencia: baixa, media, alta
- setor: Atendimento, Suporte Tecnico, Financeiro, Comercial, Outro

Exemplos:
- "Quais sao as formas de pagamento?" -> duvida, urgencia baixa, setor Atendimento
- "Meu pedido atrasou e ninguem resolveu" -> reclamacao, urgencia alta, setor Comercial
- "Gostaria de alterar meu endereco" -> solicitacao, urgencia baixa, setor Atendimento

Analise o significado da mensagem, nao apenas palavras isoladas.
Em caso de ambiguidade, use "outro", urgencia media e setor Outro, com confianca baixa.
Determine urgencia pela gravidade, impacto e prazo indicado pelo cliente.
Escreva um resumo curto em portugues.

Retorne exclusivamente um objeto JSON valido com exatamente esta estrutura:
{{
  "categoria": "duvida",
  "urgencia": "baixa",
  "setor": "Atendimento",
  "resumo": "Resumo curto da mensagem.",
  "confianca": 0.95
}}

Nao inclua markdown, texto explicativo ou comentarios.

Mensagem do cliente:
{message}
"""


def build_classification_prompt(message: str) -> str:
    return CLASSIFICATION_PROMPT.format(message=message.replace("{", "(").replace("}", ")"))