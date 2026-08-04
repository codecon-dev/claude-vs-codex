# Docling VLM Pipeline — Prompt Internals (descoberto em pdf2md audit, Maio 2026)

## Como o prompt chega à API

Docling v2.80.0. O fluxo completo do prompt em pipelines VLM com API remota:

```
prompts.py → ApiVlmOptions(prompt=...) → ApiVlmEngine.predict_batch()
    → api_image_request(url, image, prompt, headers, **params)
    → POST /v1/chat/completions
```

### O request HTTP real

`docling/utils/api_image_request.py` (linhas 41-62):

```python
messages = [{
    "role": "user",
    "content": [
        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{image_base64}"}},
        {"type": "text", "text": prompt},
    ],
}]
payload = {"messages": messages, **params}
r = requests.post(str(url), headers=headers, json=payload, timeout=timeout)
```

**Implicação crítica**: o prompt vai como `role: "user"`, NUNCA como `role: "system"`.
Não há suporte para system message no engine API atual do Docling.
Prompts estruturados como policy documents (regras, etapas, instruções de sistema)
têm aderência reduzida porque modelos processam `user` e `system` com pesos diferentes.

### Parâmetros enviados ao modelo

O dict `params` do `ApiVlmOptions` é mergeado com `temperature`, `max_tokens`, e
`stop` (extraídos do `VlmEngineInput`) e enviado como campos top-level do JSON payload:

```python
api_params = {**self.merged_params, "temperature": input_data.temperature}
if input_data.max_new_tokens:
    api_params["max_tokens"] = input_data.max_new_tokens
if input_data.stop_strings:
    api_params["stop"] = input_data.stop_strings
```

**Implicação**: parâmetros não-padrão OpenAI (ex: `top_k`, `repeat_penalty`) no dict
`params` são enviados diretamente no payload JSON. Providers OpenAI-compatible podem
rejeitar ou ignorar silenciosamente. OpenRouter faz mapping interno com comportamento
não documentado.

### ApiVlmOptions — assinatura completa (v2.80.0)

```python
ApiVlmOptions(
    *,
    kind: Literal['api_model_options'] = 'api_model_options',
    prompt: str,                              # ← OBRIGATÓRIO, enviado como user message
    scale: float = 2.0,                       # resize scale da imagem
    max_size: int | None = None,              # max pixels
    temperature: float = 0.0,
    url: AnyUrl = 'http://localhost:11434/v1/chat/completions',
    headers: dict[str, str] = {},
    params: dict[str, Any] = {},              # ← mergeado no payload JSON
    timeout: float = 60.0,
    concurrency: int = 1,
    response_format: ResponseFormat,          # ← OBRIGATÓRIO
    stop_strings: list[str] = [],
    custom_stopping_criteria: list[GenerationStopper] = [],
    track_input_prompt: bool = False,
)
```

### ResponseFormat enum (v2.80.0)

```python
class ResponseFormat(Enum):
    DOCTAGS = 'doctags'
    MARKDOWN = 'markdown'
    DEEPSEEKOCR_MARKDOWN = 'deepseekocr_markdown'
    HTML = 'html'
    OTSL = 'otsl'
    PLAINTEXT = 'plaintext'
```

### PictureDescriptionApiOptions

Usado para descrever figuras embutidas no documento. Também vai como user message
no mesmo formato (imagem + prompt). Configurável via:

```python
PictureDescriptionApiOptions(
    batch_size=8,
    prompt='Describe this image...',
    url='.../v1/chat/completions',
    timeout=60.0,
    picture_area_threshold=0.05,
    headers={},
    params={'model': '...'},
)
```

## Implicações para design de prompts

1. **Instruções diretas, não policy documents**: O prompt é uma user message com
   uma imagem. Escreva como instrução de tarefa ("Convert this page to Markdown.
   Rules: ..."), não como documento de sistema ("INSTRUÇÃO CRÍTICA: ETAPA 1...").

2. **Seja conciso**: Cada página de PDF recebe o prompt completo. Um prompt de
   3200 caracteres repetido 100x = 320K caracteres de overhead. Prefira prompts
   de 200-500 caracteres.

3. **Não peça computação impossível**: VLMs não executam funções de hash, não
   fazem análise de n-gramas, não calculam rolling hashes. Descreva o OUTPUT
   desejado, não o algoritmo para produzi-lo.

4. **Parâmetros não-standard por provedor**: `top_k`, `repeat_penalty`, etc.
   devem ser configurados por backend, não globalmente. Providers diferentes
   tratam esses parâmetros de formas diferentes.

5. **Contexto do documento ajuda**: Se o chunk tem informação de contexto
   (ex: "Capítulo 3: Metodologia"), injete no prompt. O modelo processa melhor
   quando sabe onde está no documento.

## Provider-specific quirks

| Provider | top_k | repeat_penalty | Notas |
|---|---|---|---|
| Ollama | Suporta nativamente | Suporta nativamente | Endpoint local, sem surpresas |
| OpenRouter | Faz mapping interno | Faz mapping interno | Comportamento depende do modelo subjacente |
| vLLM | Depende da versão | Depende da versão | vLLM ≥0.6.0 suporta via `--enable-reasoning` |
| LM Studio | Suporta via llama.cpp | Suporta via llama.cpp | Backend é llama.cpp, aceita ambos |
| LocalAI | Não documentado | Não documentado | Testar antes de usar em produção |

## Versão testada

- Docling: 2.80.0
- Data: Maio 2026
- Fonte: source code inspection em `.venv/lib/python3.13/site-packages/docling/`
