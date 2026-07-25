# 公式 anthropic SDK を base_url 差し替えで使う例
#   pip install anthropic
#   LYKURO_API_KEY=lk_... python main.py
import os

from anthropic import Anthropic

client = Anthropic(
    api_key=os.environ["LYKURO_API_KEY"],
    base_url="https://api.lykuro.ai/anthropic",  # Claude を使う場合
    # DeepSeek の Anthropic 互換: "https://api.lykuro.ai/deepseek/anthropic"
    # Kimi の Anthropic 互換:     "https://api.lykuro.ai/kimi/anthropic"
)

msg = client.messages.create(
    model="claude-sonnet-5",
    max_tokens=1024,
    messages=[{"role": "user", "content": "こんにちは!"}],
)
print(msg.content[0].text)
