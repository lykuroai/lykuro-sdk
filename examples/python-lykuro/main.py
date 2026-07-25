# Lykuro 公式 SDK(lykuro)を使う例 — プロバイダ切替が1引数で済む
#   pip install lykuro
#   LYKURO_API_KEY=lk_... python main.py
from lykuro import Lykuro

client = Lykuro()  # LYKURO_API_KEY 環境変数を使用

# OpenAI 互換(プロバイダは provider 引数で切替)
res = client.chat(
    provider="alibaba",
    model="qwen3.6-plus",
    messages=[{"role": "user", "content": "こんにちは!"}],
)
print(res["choices"][0]["message"]["content"])

# ストリーミング
for chunk in client.chat_stream(
    provider="deepseek",
    model="deepseek-v4-flash",
    messages=[{"role": "user", "content": "俳句を一句どうぞ"}],
):
    delta = chunk["choices"][0]["delta"].get("content", "")
    print(delta, end="", flush=True)
print()

# Anthropic 互換
msg = client.message(
    provider="anthropic",
    model="claude-haiku-4-5",
    max_tokens=512,
    messages=[{"role": "user", "content": "1行で自己紹介して"}],
)
print(msg["content"][0]["text"])

# モデル一覧(認証不要の公開エンドポイント)
models = client.models()
print(f"models: {len(models['data'])}")
