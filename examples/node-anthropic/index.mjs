// 公式 @anthropic-ai/sdk を base_url 差し替えで使う例
//   npm i @anthropic-ai/sdk
//   LYKURO_API_KEY=lk_... node index.mjs
import Anthropic from "@anthropic-ai/sdk";

const client = new Anthropic({
  apiKey: process.env.LYKURO_API_KEY,
  baseURL: "https://api.lykuro.ai/anthropic", // Claude を使う場合
  // DeepSeek の Anthropic 互換: "https://api.lykuro.ai/deepseek/anthropic"
  // Kimi の Anthropic 互換:     "https://api.lykuro.ai/kimi/anthropic"
});

const msg = await client.messages.create({
  model: "claude-sonnet-5",
  max_tokens: 1024,
  messages: [{ role: "user", content: "こんにちは!" }],
});
console.log(msg.content[0].text);
