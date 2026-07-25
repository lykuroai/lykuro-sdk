// 公式 openai SDK を base_url 差し替えで使う例(推奨・最小変更)
//   npm i openai
//   LYKURO_API_KEY=lk_... node index.mjs
import OpenAI from "openai";

const client = new OpenAI({
  apiKey: process.env.LYKURO_API_KEY,
  baseURL: "https://api.lykuro.ai/deepseek/v1", // ← ここを差し替えるだけ
});

const res = await client.chat.completions.create({
  model: "deepseek-v4-flash",
  messages: [{ role: "user", content: "こんにちは!自己紹介して。" }],
});
console.log(res.choices[0].message.content);

// ストリーミング
const stream = await client.chat.completions.create({
  model: "deepseek-v4-flash",
  messages: [{ role: "user", content: "俳句を一句どうぞ" }],
  stream: true,
});
for await (const chunk of stream) {
  process.stdout.write(chunk.choices[0]?.delta?.content ?? "");
}
