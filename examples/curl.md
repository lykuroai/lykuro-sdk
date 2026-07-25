# cURL クイックスタート

Lykuro は透過プロキシです。URL の先頭 `/{provider}` でプロバイダを選び、残りは各社の公式 API と同じパス・ボディをそのまま使います。

## OpenAI 互換 Chat Completions

```bash
curl https://api.lykuro.ai/deepseek/v1/chat/completions \
  -H "Authorization: Bearer $LYKURO_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "deepseek-v4-flash",
    "messages": [{"role": "user", "content": "こんにちは!"}]
  }'
```

プロバイダ別の base URL:

| プロバイダ | OpenAI 互換 base URL |
|---|---|
| DeepSeek | `https://api.lykuro.ai/deepseek/v1` |
| Alibaba (Qwen) | `https://api.lykuro.ai/alibaba/compatible-mode/v1` |
| OpenAI (GPT) | `https://api.lykuro.ai/openai/v1` |
| Google (Gemini) | `https://api.lykuro.ai/google/v1beta/openai` |
| Kimi | `https://api.lykuro.ai/kimi/v1` |

## Anthropic 互換 Messages

```bash
curl https://api.lykuro.ai/anthropic/v1/messages \
  -H "x-api-key: $LYKURO_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "claude-sonnet-5",
    "max_tokens": 1024,
    "messages": [{"role": "user", "content": "こんにちは!"}]
  }'
```

| プロバイダ | Anthropic 互換 base URL |
|---|---|
| Anthropic (Claude) | `https://api.lykuro.ai/anthropic` |
| DeepSeek | `https://api.lykuro.ai/deepseek/anthropic` |
| Alibaba (Qwen) | `https://api.lykuro.ai/alibaba/apps/anthropic` |
| Kimi | `https://api.lykuro.ai/kimi/anthropic` |

認証は `Authorization: Bearer` と `x-api-key` のどちらでも受け付けます。

## ストリーミング

`"stream": true` を付けるだけです(SSE がそのまま流れます)。

## モデル一覧(認証不要)

```bash
curl https://api.lykuro.ai/v1/models
```
