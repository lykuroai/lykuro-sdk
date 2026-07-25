# 公式 openai SDK を base_url 差し替えで使う例(推奨・最小変更)
#   pip install openai
#   LYKURO_API_KEY=lk_... python main.py
import os

from openai import OpenAI

client = OpenAI(
    api_key=os.environ["LYKURO_API_KEY"],
    base_url="https://api.lykuro.ai/deepseek/v1",  # ← ここを差し替えるだけ
)

res = client.chat.completions.create(
    model="deepseek-v4-flash",
    messages=[{"role": "user", "content": "こんにちは!自己紹介して。"}],
)
print(res.choices[0].message.content)

# ストリーミング
stream = client.chat.completions.create(
    model="deepseek-v4-flash",
    messages=[{"role": "user", "content": "俳句を一句どうぞ"}],
    stream=True,
)
for chunk in stream:
    print(chunk.choices[0].delta.content or "", end="", flush=True)
print()
