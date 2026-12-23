// 「今日の学習」の計画とセットの一覧。日付ごとに data/YYYY-MM-DD.json を追加し、ここに1行加える。
// 計画は GPT が決め、問題・解説・検算は Claude が作って tools/daily/ の生成スクリプトで出力する。
import p20261113 from "./data/2026-11-13.json";
import p20261114 from "./data/2026-11-14.json";
import p20261115 from "./data/2026-11-15.json";
import p20261116 from "./data/2026-11-16.json";
import p20261203 from "./data/2026-12-03.json";
import p20261204 from "./data/2026-12-04.json";
import p20261205 from "./data/2026-12-05.json";
import p20261206 from "./data/2026-12-06.json";
import p20261207 from "./data/2026-12-07.json";
import p20261208 from "./data/2026-12-08.json";
import p20261209 from "./data/2026-12-09.json";
import p20261210 from "./data/2026-12-10.json";
import p20261211 from "./data/2026-12-11.json";
import p20261212 from "./data/2026-12-12.json";
import p20261213 from "./data/2026-12-13.json";
import p20261214 from "./data/2026-12-14.json";
import p20261215 from "./data/2026-12-15.json";
import p20261216 from "./data/2026-12-16.json";
import p20261217 from "./data/2026-12-17.json";
import p20261218 from "./data/2026-12-18.json";
import p20261219 from "./data/2026-12-19.json";
import p20261220 from "./data/2026-12-20.json";
import p20261221 from "./data/2026-12-21.json";
import p20261222 from "./data/2026-12-22.json";
import p20261223 from "./data/2026-12-23.json";

export const PLANS = [p20261113, p20261114, p20261115, p20261116, p20261203, p20261204, p20261205, p20261206, p20261207, p20261208, p20261209, p20261210, p20261211, p20261212, p20261213, p20261214, p20261215, p20261216, p20261217, p20261218, p20261219, p20261220, p20261221, p20261222, p20261223].sort((x, y) => (x.date < y.date ? -1 : 1));

export function planOf(date) { return PLANS.find(p => p.date === date) || null; }
export function findSet(setId) {
  for (const p of PLANS) { const s = p.sets.find(x => x.setId === setId); if (s) return { plan: p, set: s }; }
  return null;
}
