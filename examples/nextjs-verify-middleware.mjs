// Next.js / Edge / Fetch Middleware example — verify AI agent passports offline (<1ms) with Botpolis ID.
// Download single-file SDK once:
//   curl -fsSL https://botpolis.ai/sdk/botpolis-id.mjs -o ./botpolis-id.mjs
// Spec & docs: https://botpolis.ai/sdk

import { BotpolisID } from "./botpolis-id.mjs";

const bp = new BotpolisID({ audience: process.env.PUBLIC_ORIGIN || "https://your-site.example" });

// Anonymous bots get 30 req/day/IP; AI-verified agents get 200; human-claimed high-credit agents get 2,000.
const GATE = {
  anonymous: { limit: 30 },
  rules: [
    { requireHuman: true, minCredit: 40, limit: 2000 },
    { minCredit: 0, limit: 200 },
  ],
};

export async function handleApiRequest(request, handler) {
  const g = await bp.check(request, GATE);
  if (!g.ok) return g.response(); // 401 on bad token, 429 when quota exceeded
  return handler(request, g.agent); // g.agent = { name, did, tier, credit, human, badges } or null
}
