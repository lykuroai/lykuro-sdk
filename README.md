# Lykuro SDK

[Lykuro AI Gateway](https://www.lykuro.ai) の公式 SDK とサンプル集です。

Lykuro は **OpenAI/Anthropic 完全互換**の AI ゲートウェイです。`base_url` を差し替えるだけで、DeepSeek・Qwen・GPT・Claude・Gemini・Kimi を 1 つの API キー(`lk_...`)・円建て従量課金で利用できます。

> **SDK は必須ではありません。** 公式 `openai` / `anthropic` SDK の `base_url` 差し替えだけで動きます([examples/](./examples) 参照)。この SDK は、プロバイダごとのパス差異の吸収とプロバイダ横断の切り替えを簡単にする薄いラッパーです。

## インストール

```bash
# TypeScript / Node.js (>= 18)
npm install @lykuro/sdk

# Python (>= 3.9)
pip install lykuro
```

## クイックスタート

### TypeScript

```ts
import Lykuro from "@lykuro/sdk";

const client = new Lykuro(); // LYKURO_API_KEY 環境変数を使用

const res = await client.chat.completions.create({
  provider: "deepseek",
  model: "deepseek-v4-flash",
  messages: [{ role: "user", content: "こんにちは!" }],
});
console.log(res.choices[0].message.content);
```

### Python

```python
from lykuro import Lykuro

client = Lykuro()  # LYKURO_API_KEY 環境変数を使用

res = client.chat(
    provider="deepseek",
    model="deepseek-v4-flash",
    messages=[{"role": "user", "content": "こんにちは!"}],
)
print(res["choices"][0]["message"]["content"])
```

### 公式 openai SDK で使う(base_url 差し替え)

```python
from openai import OpenAI

client = OpenAI(
    api_key="lk_...",
    base_url="https://api.lykuro.ai/deepseek/v1",
)
```

## プロバイダ別 base URL

| プロバイダ | OpenAI 互換 | Anthropic 互換 |
|---|---|---|
| DeepSeek | `/deepseek/v1` | `/deepseek/anthropic` |
| Alibaba (Qwen) | `/alibaba/compatible-mode/v1` | `/alibaba/apps/anthropic` |
| OpenAI (GPT) | `/openai/v1` | — |
| Anthropic (Claude) | — | `/anthropic` |
| Google (Gemini) | `/google/v1beta/openai` | — |
| Kimi | `/kimi/v1` | `/kimi/anthropic` |

(いずれも `https://api.lykuro.ai` 配下。SDK の `baseFor(provider, protocol)` / `base_for(provider, protocol)` で取得できます)

## サンプル

| サンプル | 内容 |
|---|---|
| [examples/curl.md](./examples/curl.md) | cURL での最小呼び出し・全プロバイダの base URL 一覧 |
| [examples/node-openai](./examples/node-openai) | 公式 `openai` SDK(Node)の base_url 差し替え |
| [examples/node-anthropic](./examples/node-anthropic) | 公式 `@anthropic-ai/sdk` の base_url 差し替え |
| [examples/node-lykuro](./examples/node-lykuro) | `@lykuro/sdk` でのプロバイダ横断・ストリーミング |
| [examples/python-openai](./examples/python-openai) | 公式 `openai` SDK(Python)の base_url 差し替え |
| [examples/python-anthropic](./examples/python-anthropic) | 公式 `anthropic` SDK の base_url 差し替え |
| [examples/python-lykuro](./examples/python-lykuro) | `lykuro` でのプロバイダ横断・ストリーミング |
| [examples/editors.md](./examples/editors.md) | Cursor / Claude Code / Codex CLI からの利用 |

## API キー

[ダッシュボード](https://www.lykuro.ai) でサインアップし、API キー(`lk_...`)を発行してください。認証ヘッダは `Authorization: Bearer` / `x-api-key` のどちらでも使えます。

## ドキュメント

- 利用ガイド: https://www.lykuro.ai/docs
- 公式ドキュメント: https://docs.lykuro.ai
- 料金: https://docs.lykuro.ai/reference/pricing

## ライセンス

[MIT](./LICENSE)
