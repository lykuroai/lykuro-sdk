// Lykuro 公式 SDK(@lykuro/sdk)を使う例 — プロバイダ切替が1引数で済む
//   npm i @lykuro/sdk
//   LYKURO_API_KEY=lk_... node index.mjs
import Lykuro from "@lykuro/sdk";

const client = new Lykuro(); // LYKURO_API_KEY 環境変数を使用

// OpenAI 互換(プロバイダは provider 引数で切替)
const res = await client.chat.completions.create({
  provider: "alibaba",
  model: "qwen3.6-plus",
  messages: [{ role: "user", content: "こんにちは!" }],
});
console.log(res.choices[0].message.content);

// ストリーミング
const stream = await client.chat.completions.create({
  provider: "deepseek",
  model: "deepseek-v4-flash",
  messages: [{ role: "user", content: "俳句を一句どうぞ" }],
  stream: true,
});
for await (const chunk of stream) {
  process.stdout.write(chunk.choices?.[0]?.delta?.content ?? "");
}
console.log();

// Anthropic 互換
const msg = await client.messages.create({
  provider: "anthropic",
  model: "claude-haiku-4-5",
  max_tokens: 512,
  messages: [{ role: "user", content: "1行で自己紹介して" }],
});
console.log(msg.content[0].text);

// モデル一覧(認証不要の公開エンドポイント)
const models = await client.models.list();
console.log(`models: ${models.data.length}`);
