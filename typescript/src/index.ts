/**
 * Lykuro AI Gateway 公式 TypeScript SDK
 *
 * Lykuro は OpenAI/Anthropic 互換のゲートウェイです。公式 openai / anthropic
 * SDK の base_url 差し替えでもそのまま使えます。この SDK は
 *  - プロバイダ別 base URL の解決(プロバイダごとのパス差異を吸収)
 *  - 依存ゼロ(fetch)の Chat Completions / Messages 呼び出しと SSE ストリーミング
 *  - モデル一覧の取得
 * を提供する薄いラッパーです。
 */

export type Provider =
  | "deepseek"
  | "alibaba"
  | "openai"
  | "anthropic"
  | "google"
  | "kimi";

export type Protocol = "openai" | "anthropic";

/** プロバイダ別のパスプレフィックス(Lykuro の透過プロキシ仕様) */
const PROVIDER_PATHS: Record<Provider, Partial<Record<Protocol, string>>> = {
  deepseek: { openai: "/deepseek/v1", anthropic: "/deepseek/anthropic" },
  alibaba: {
    openai: "/alibaba/compatible-mode/v1",
    anthropic: "/alibaba/apps/anthropic",
  },
  openai: { openai: "/openai/v1" },
  anthropic: { anthropic: "/anthropic" },
  google: { openai: "/google/v1beta/openai" },
  kimi: { openai: "/kimi/v1", anthropic: "/kimi/anthropic" },
};

const DEFAULT_BASE_URL = "https://api.lykuro.ai";

export interface LykuroOptions {
  /** Lykuro API キー(lk_...)。省略時は環境変数 LYKURO_API_KEY */
  apiKey?: string;
  /** ゲートウェイの URL。省略時は https://api.lykuro.ai */
  baseURL?: string;
  /** fetch 実装の差し替え(テスト用) */
  fetch?: typeof fetch;
}

export interface ChatMessage {
  role: "system" | "user" | "assistant" | "tool";
  content: string | unknown[];
  [key: string]: unknown;
}

export interface ChatCompletionParams {
  /** 例: "deepseek" — URL の先頭プレフィックスに使うプロバイダ */
  provider: Provider;
  /** 上流にそのまま渡すモデル名(例: "deepseek-v4-flash") */
  model: string;
  messages: ChatMessage[];
  stream?: boolean;
  [key: string]: unknown;
}

export interface AnthropicMessageParams {
  provider?: Provider; // 省略時 "anthropic"
  model: string;
  max_tokens: number;
  messages: ChatMessage[];
  system?: string;
  stream?: boolean;
  [key: string]: unknown;
}

export class LykuroError extends Error {
  constructor(
    public status: number,
    public body: string,
  ) {
    super(`Lykuro API error ${status}: ${body.slice(0, 300)}`);
    this.name = "LykuroError";
  }
}

export class Lykuro {
  private apiKey: string;
  private baseURL: string;
  private fetchImpl: typeof fetch;

  constructor(opts: LykuroOptions = {}) {
    const env = (
      globalThis as { process?: { env?: Record<string, string | undefined> } }
    ).process?.env;
    const key = opts.apiKey ?? env?.LYKURO_API_KEY;
    if (!key) {
      throw new Error(
        "Lykuro API key is required (pass apiKey or set LYKURO_API_KEY)",
      );
    }
    this.apiKey = key;
    this.baseURL = (opts.baseURL ?? DEFAULT_BASE_URL).replace(/\/+$/, "");
    this.fetchImpl = opts.fetch ?? fetch;
  }

  /** プロバイダ別 base URL(公式 openai / anthropic SDK に渡す用途) */
  baseFor(provider: Provider, protocol: Protocol = "openai"): string {
    const path = PROVIDER_PATHS[provider]?.[protocol];
    if (!path) {
      throw new Error(
        `provider "${provider}" does not expose a ${protocol}-compatible endpoint`,
      );
    }
    return this.baseURL + path;
  }

  /** OpenAI 互換 Chat Completions(stream: true で AsyncIterable を返す) */
  readonly chat = {
    completions: {
      create: async (
        params: ChatCompletionParams,
      ): Promise<unknown | AsyncIterable<unknown>> => {
        const { provider, ...body } = params;
        const url = `${this.baseFor(provider, "openai")}/chat/completions`;
        const res = await this.request(url, body, {
          Authorization: `Bearer ${this.apiKey}`,
        });
        if (body.stream) return sseIterator(res);
        return res.json();
      },
    },
  };

  /** Anthropic 互換 Messages(stream: true で AsyncIterable を返す) */
  readonly messages = {
    create: async (
      params: AnthropicMessageParams,
    ): Promise<unknown | AsyncIterable<unknown>> => {
      const { provider = "anthropic", ...body } = params;
      const url = `${this.baseFor(provider, "anthropic")}/v1/messages`;
      const res = await this.request(url, body, {
        "x-api-key": this.apiKey,
        "anthropic-version": "2023-06-01",
      });
      if (body.stream) return sseIterator(res);
      return res.json();
    },
  };

  /** 公開モデル一覧(認証不要エンドポイントだがキー付きでも可) */
  readonly models = {
    list: async (): Promise<unknown> => {
      const res = await this.fetchImpl(`${this.baseURL}/v1/models`);
      if (!res.ok) throw new LykuroError(res.status, await res.text());
      return res.json();
    },
  };

  private async request(
    url: string,
    body: unknown,
    headers: Record<string, string>,
  ): Promise<Response> {
    const res = await this.fetchImpl(url, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...headers },
      body: JSON.stringify(body),
    });
    if (!res.ok) throw new LykuroError(res.status, await res.text());
    return res;
  }
}

/** SSE レスポンスを 1 イベント(JSON パース済み)ずつ返す */
async function* sseIterator(res: Response): AsyncIterable<unknown> {
  const reader = res.body!.getReader();
  const decoder = new TextDecoder();
  let buf = "";
  try {
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      buf += decoder.decode(value, { stream: true });
      let idx: number;
      while ((idx = buf.indexOf("\n")) >= 0) {
        const line = buf.slice(0, idx).replace(/\r$/, "");
        buf = buf.slice(idx + 1);
        if (!line.startsWith("data:")) continue;
        const data = line.slice(5).trim();
        if (data === "[DONE]") return;
        if (data) yield JSON.parse(data);
      }
    }
  } finally {
    reader.releaseLock();
  }
}

export default Lykuro;
