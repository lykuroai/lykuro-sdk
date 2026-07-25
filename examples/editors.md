# エディタ・エージェントからの利用

## Cursor

Settings → Models → OpenAI API Key に Lykuro キーを設定し、
「Override OpenAI Base URL」に以下を指定します。

```
https://api.lykuro.ai/alibaba/compatible-mode/v1
```

モデル名にはそのプロバイダのモデル(例: `qwen3.6-plus`)を追加してください。

## Claude Code

```bash
export ANTHROPIC_BASE_URL=https://api.lykuro.ai/anthropic
export ANTHROPIC_API_KEY=lk_...
```

DeepSeek / Kimi の Anthropic 互換エンドポイントも同様に使えます
(`https://api.lykuro.ai/deepseek/anthropic` など)。

## Codex CLI

`~/.codex/config.toml`:

```toml
[model_providers.lykuro]
name = "Lykuro"
base_url = "https://api.lykuro.ai/alibaba/compatible-mode/v1"
env_key = "LYKURO_API_KEY"
```
