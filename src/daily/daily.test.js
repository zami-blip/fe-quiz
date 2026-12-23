import { PLANS, planOf, findSet } from "./plans";
import {
  newAttempt, addTime, stepOnline, syncHidden, operate, goTo, markVisit, pick, clearAnswer, toggleFlag, submitAt, remainingMs,
  appendResult, loadResults, saveAttempt, loadAttempt, loadAllAttempts, judgeSet, defaultPriority, setStatus, jstDate, addDays,
  ONLINE_CAP_MS, STATUS,
} from "./dailyStore";
import { buildDayReport } from "./dailyReport";
import QA3 from "../mock/r3/mockA3.json";
import QB3 from "../mock/r3/mockB3.json";
import QA2 from "../mock/r2/mockA2.json";
import QB2 from "../mock/r2/mockB2.json";
import QA1 from "../mock/mockA.json";
import QB1 from "../mock/mockB.json";

const T0 = Date.parse("2026-11-13T07:30:00+09:00");
const plan = planOf("2026-11-13");
const setA = plan.sets[0], setB = plan.sets[1];
beforeEach(() => localStorage.clear());

test("11/13の計画：A5問450秒・B2問600秒、IDの重複なし、模試のIDと重ならない、選択肢と検算値が一致", () => {
  expect(PLANS.map(p => p.date)).toContain("2026-11-13");
  expect(setA.setId).toBe("daily-20261113-A01");
  expect(setB.setId).toBe("daily-20261113-B01");
  expect(setA.questions).toHaveLength(5); expect(setA.limitSec).toBe(450);
  expect(setB.questions).toHaveLength(2); expect(setB.limitSec).toBe(600);
  const all = [...setA.questions, ...setB.questions];
  expect(new Set(all.map(q => q.id)).size).toBe(7);
  const old = new Set([...QA1, ...QB1, ...QA2, ...QB2, ...QA3, ...QB3].map(q => q.id));
  all.forEach(q => {
    expect(old.has(q.id)).toBe(false);
    expect(q.choices.map(c => c.label)).toContain(q.correct);
    expect(q.verify.filter(v => v.reason === "正解").map(v => v.label)).toEqual([q.correct]);
    q.choices.forEach((c, i) => expect(c.cols || c.text).toEqual(q.verify[i].value));
    expect(q.explanation).toMatch(/〔検算〕/);
    ["measures", "expected_seconds", "version", "field", "cat"].forEach(k => expect(q[k]).toBeTruthy());
  });
  setA.questions.forEach(q => expect(q.choices).toHaveLength(4));
  setB.questions.forEach(q => { expect(q.explain && q.explain.some(b => b.t === "table")).toBe(true); });
  expect(findSet("daily-20261113-B01").set).toBe(setB);
});

test("科目Bの題名・本文に解法のヒント語を付けていない", () => {
  setB.questions.forEach(q => {
    const head = q.body[0].text;
    expect(head).not.toMatch(/再帰|キュー問題|return ?の確認/);
  });
});

test("設問別の時間：初回と再訪を分けて積算し、表示していない設問には加えない", () => {
  const a = newAttempt(plan, setA, 1, T0);
  const ids = setA.questions.map(q => q.id);
  for (let s = 1; s <= 30; s++) stepOnline(a, T0 + s * 1000, ids[0]);           // 問1を30秒
  operate(a, T0 + 30000, ids[0], x => { goTo(x, 1, 5); markVisit(x, ids[1]); }); // 問2へ
  for (let s = 31; s <= 50; s++) stepOnline(a, T0 + s * 1000, ids[1]);          // 問2を20秒
  operate(a, T0 + 50000, ids[1], x => { goTo(x, 0, 5); markVisit(x, ids[0]); }); // 問1へ戻る（再訪）
  for (let s = 51; s <= 60; s++) stepOnline(a, T0 + s * 1000, ids[0]);          // 問1を10秒
  expect(a.perQ[ids[0]]).toMatchObject({ ms: 40000, firstMs: 30000, revisitMs: 10000, visits: 2 });
  expect(a.perQ[ids[1]]).toMatchObject({ ms: 20000, firstMs: 20000, revisitMs: 0, visits: 1 });
  expect(a.perQ[ids[2]]).toBeUndefined();
  expect(a.elapsedMs).toBe(60000); expect(a.hiddenMs).toBe(0);
});

test("画面非表示の時間はセットの経過に含め、設問別には加えない（二重加算しない）", () => {
  const a = newAttempt(plan, setA, 1, T0);
  const q1 = setA.questions[0].id;
  stepOnline(a, T0 + 10000, q1);        // 10秒表示（間隔が上限を超えた分は非表示扱い）
  syncHidden(a, T0 + 70000);            // 60秒非表示
  syncHidden(a, T0 + 70000);            // 同じ時刻でもう一度（加算されない）
  stepOnline(a, T0 + 71000, q1);        // 1秒表示
  expect(a.elapsedMs).toBe(71000);
  expect(a.hiddenMs).toBe(60000 + (10000 - ONLINE_CAP_MS));
  expect(a.perQ[q1].ms).toBe(ONLINE_CAP_MS + 1000);
  expect(a.perQ[q1].ms + a.hiddenMs).toBe(a.elapsedMs);
  expect(a.interruptions).toBe(1);
});

test("制限時間で自動提出。期限後に戻ったら期限の時刻で提出し、未回答も記録する", () => {
  const a = newAttempt(plan, setA, 1, T0);
  pick(a, setA.questions[0].id, "イ");
  saveAttempt(a);
  const b = loadAttempt(setA.setId);                   // 再読込
  expect(remainingMs(b, T0 + 100000)).toBe(350000);
  expect(syncHidden(b, T0 + 3600000)).toBe(true);       // 1時間後に戻る
  expect(b.submittedBy).toBe("timeout");
  expect(b.elapsedMs).toBe(450000);
  expect(Date.parse(b.endedAt)).toBe(T0 + 450000);
  const S = judgeSet(setA, b);
  expect(S.correct).toBe(1); expect(S.blank).toBe(4);
  expect(operate(b, T0 + 3600001, setA.questions[0].id, x => pick(x, setA.questions[1].id, "ア"))).toBe("ended");
  expect(b.answers[setA.questions[1].id]).toBeUndefined();
});

test("期限ちょうどの操作は適用せず時間切れ。提出の重複保存はしない", () => {
  const a = newAttempt(plan, setB, 1, T0);
  for (let s = 1; s <= 599; s++) stepOnline(a, T0 + s * 1000, setB.questions[0].id);
  expect(operate(a, T0 + 600000, setB.questions[0].id, x => pick(x, setB.questions[0].id, "エ"))).toBe("timeout");
  expect(a.answers[setB.questions[0].id]).toBeUndefined();
  expect(submitAt(a, T0 + 600500, setB.questions[0].id)).toBe("ended");
  expect(appendResult(a)).toBe(true); expect(appendResult(a)).toBe(true);
  expect(loadResults()).toHaveLength(1);
});

test("回答の変更回数・取消し・保留、復習の優先問題、セットの状態", () => {
  const a = newAttempt(plan, setA, 1, T0);
  const [q1, q2] = setA.questions;
  pick(a, q1.id, "ア"); pick(a, q1.id, q1.correct); clearAnswer(a, q2.id); toggleFlag(a, q2.id);
  expect(a.perQ[q1.id].changes).toBe(1);
  expect(setStatus(setA.setId, { [setA.setId]: a }, [])).toBe("受験中");
  submitAt(a, T0 + 5000, q1.id);
  appendResult(a);
  expect(setStatus(setA.setId, {}, loadResults())).toBe("完了");
  expect(setStatus(setB.setId, {}, loadResults())).toBe("未受験");
  const S = judgeSet(setA, a);
  expect(S.rows[0].status).toBe(STATUS.ok);
  expect(defaultPriority(S)).toBe(q2.id);
});

test("日ごとのGPT分析用テキスト：未受験のセットは未受験と書き、誤答数に加えない", () => {
  const a = newAttempt(plan, setA, 1, T0);
  setA.questions.forEach(q => pick(a, q.id, q.correct));
  pick(a, setA.questions[4].id, "ア");
  submitAt(a, T0 + 300000, setA.questions[0].id);
  appendResult(a);
  const notes = { [a.attemptId]: { reasons: { [setA.questions[4].id]: "知識・式" } }, "day:2026-11-13": { memo: "朝10分" } };
  const t = buildDayReport(plan, {}, loadResults(), notes);
  expect(t).toMatch("daily-20261113-B01（科目B 2問セット、2問・制限 10分00秒）: 未受験");
  expect(t).toMatch("受験済みセットの初回合計: 正解 4／5　誤答 1　未回答 0");
  expect(t).toMatch("本人が付けた理由: 知識・式");
  expect(t).not.toMatch("解説を開いていた時間");
  expect(t).toMatch("本人のメモ（使えた時間など）: 朝10分");
  expect(t).toMatch("初回の表示");
  expect(t).toMatch("```");                       // コード（SQL）を含む
  expect(t).toMatch("解答群 | 成立に必要な仕様");  // 表形式の解答群
});

test("保存キーは fe_daily_ だけ。模試・通常学習のキーは変更しない", () => {
  localStorage.setItem("fe_mock_r3_results", "[\"r3\"]");
  localStorage.setItem("fe_alog_v1", "[\"keep\"]");
  const a = newAttempt(plan, setA, 1, T0); saveAttempt(a); submitAt(a, T0 + 1000, setA.questions[0].id); appendResult(a);
  expect(Object.keys(loadAllAttempts())).toEqual([setA.setId]);
  const keys = Object.keys(localStorage).filter(k => !["fe_mock_r3_results", "fe_alog_v1"].includes(k));
  keys.forEach(k => expect(k.startsWith("fe_daily_")).toBe(true));
  expect(localStorage.getItem("fe_mock_r3_results")).toBe("[\"r3\"]");
  expect(localStorage.getItem("fe_alog_v1")).toBe("[\"keep\"]");
});

test("日本時間の日付", () => {
  expect(jstDate(Date.parse("2026-11-12T15:00:00Z"))).toBe("2026-11-13");
  expect(jstDate(Date.parse("2026-11-12T14:59:59Z"))).toBe("2026-11-12");
  expect(addDays("2026-11-30", 1)).toBe("2026-12-01");
});

test("11/14の計画：A5問450秒・B2問600秒、固有ID、元設問の参照、進め方、全日付でIDが重ならない", () => {
  const p = planOf("2026-11-14");
  const [a, b] = p.sets;
  expect(a.setId).toBe("daily-20261114-A01"); expect(a.limitSec).toBe(450); expect(a.questions).toHaveLength(5);
  expect(b.setId).toBe("daily-20261114-B01"); expect(b.limitSec).toBe(600); expect(b.questions).toHaveLength(2);
  expect(a.advice).toMatch("1分"); expect(b.advice).toMatch("残り5分");
  const all = PLANS.flatMap(x => x.sets.flatMap(s => s.questions));
  expect(new Set(all.map(q => q.id)).size).toBe(all.length);
  const ids13 = new Set(planOf("2026-11-13").sets.flatMap(s => s.questions.map(q => q.id)));
  const refs = Object.fromEntries([...a.questions, ...b.questions].map(q => [q.id, q.review_of || q.related_to || null]));
  expect(refs).toEqual({ D1114A01: "D1113A02", D1114A02: null, D1114A03: "D1113A05", D1114A04: "D1113A04", D1114A05: null, D1114B01: "D1113B01", D1114B02: "D1113B02" });
  Object.values(refs).filter(Boolean).forEach(r => expect(ids13.has(r)).toBe(true));
  [...a.questions, ...b.questions].forEach(q => {
    expect(q.choices.map(c => c.label)).toContain(q.correct);
    q.choices.forEach((c, i) => expect(c.cols || c.text).toEqual(q.verify[i].value));
    expect(q.verify.filter(v => v.reason === "正解").map(v => v.label)).toEqual([q.correct]);
    expect(q.explanation).toMatch(/〔検算〕/);
    expect(q.explain && q.explain.some(t => t.t === "table")).toBe(true);
  });
  b.questions.forEach(q => expect(q.body[0].text).not.toMatch(/再帰|キュー問題|return ?の確認|折返し/));
});

describe.each([
  ["2026-11-15", { D1115A01: "D1114A02", D1115A02: "D1114A05", D1115A03: "D1114A03", D1115A04: "D1114A04", D1115A05: "D1114A01", D1115B01: "D1114B02", D1115B02: "D1114B01" }],
  ["2026-11-16", { D1116A01: "D1115A01", D1116A02: "D1115A02", D1116A03: "D1115A04", D1116A04: "D1115A03", D1116A05: null, D1116B01: "D1115B01", D1116B02: "D1115B02" }],
])("%s の計画", (date, refs) => {
  const p = planOf(date);
  const ymd = date.replace(/-/g, "");
  test("A5問450秒・B2問600秒、セットID、固有ID、元設問の参照、短問2問・A想定合計6分程度、検算値の一致", () => {
    const [a, b] = p.sets;
    expect(a.setId).toBe(`daily-${ymd}-A01`); expect(a.limitSec).toBe(450); expect(a.questions).toHaveLength(5);
    expect(b.setId).toBe(`daily-${ymd}-B01`); expect(b.limitSec).toBe(600); expect(b.questions).toHaveLength(2);
    const qs = [...a.questions, ...b.questions];
    const all = PLANS.flatMap(x => x.sets.flatMap(s => s.questions));
    expect(new Set(all.map(q => q.id)).size).toBe(all.length);
    const ids = new Set(all.map(q => q.id));
    expect(Object.fromEntries(qs.map(q => [q.id, q.review_of || q.related_to || null]))).toEqual(refs);
    Object.values(refs).filter(Boolean).forEach(r => expect(ids.has(r)).toBe(true));
    const sum = a.questions.reduce((s, q) => s + q.expected_seconds, 0);
    expect(sum).toBeGreaterThanOrEqual(330); expect(sum).toBeLessThanOrEqual(390);
    expect(a.questions.filter(q => q.expected_seconds >= 30 && q.expected_seconds <= 45)).toHaveLength(2);
    qs.forEach(q => {
      expect(q.choices.map(c => c.label)).toContain(q.correct);
      q.choices.forEach((c, i) => expect(c.cols || c.text).toEqual(q.verify[i].value));
      expect(q.verify.filter(v => v.reason === "正解").map(v => v.label)).toEqual([q.correct]);
      expect(q.explanation).toMatch(/〔検算〕/);
      expect(q.explain && q.explain.some(t => t.t === "table")).toBe(true);
    });
  });
});

describe("2026-12-03 の計画（弱点克服・第1弾1日目）", () => {
  const p = planOf("2026-12-03");
  test("A2問180秒・B2問600秒、試験予定日、固有ID、観点ID、検算値の一致、科目Bの状態表", () => {
    expect(p.examDate).toBe("2026-12-26");
    const [a, b] = p.sets;
    expect(a.setId).toBe("daily-20261203-A01"); expect(a.subject).toBe("A"); expect(a.limitSec).toBe(180); expect(a.questions).toHaveLength(2);
    expect(b.setId).toBe("daily-20261203-B01"); expect(b.subject).toBe("B"); expect(b.limitSec).toBe(600); expect(b.questions).toHaveLength(2);
    const qs = [...a.questions, ...b.questions];
    expect(qs.map(q => q.id)).toEqual(["D1203A01", "D1203A02", "D1203B01", "D1203B02"]);
    expect(qs.map(q => q.measures.slice(0, 6))).toEqual(["〔W-A1〕", "〔W-A2〕", "〔W-B1〕", "〔W-B2〕"]);
    const all = PLANS.flatMap(x => x.sets.flatMap(s => s.questions));
    expect(new Set(all.map(q => q.id)).size).toBe(all.length);
    const old = new Set([...QA1, ...QB1, ...QA2, ...QB2, ...QA3, ...QB3].map(q => q.id));
    expect(a.questions.reduce((s, q) => s + q.expected_seconds, 0)).toBeLessThanOrEqual(a.limitSec);
    expect(b.questions.reduce((s, q) => s + q.expected_seconds, 0)).toBeLessThanOrEqual(b.limitSec);
    expect(new Set(qs.map(q => q.correct)).size).toBe(4);
    qs.forEach(q => {
      expect(old.has(q.id)).toBe(false);
      expect(q.kind).toBe("new"); expect(q.review_of).toBeNull();
      expect(q.choices).toHaveLength(4);
      expect(new Set(q.choices.map(c => JSON.stringify(c.cols || c.text))).size).toBe(4);
      q.choices.forEach((c, i) => expect(c.cols || c.text).toEqual(q.verify[i].value));
      expect(q.verify.filter(v => v.reason === "正解").map(v => v.label)).toEqual([q.correct]);
      expect(q.explanation).toMatch(/〔検算〕/);
      expect(q.explain && q.explain.some(t => t.t === "table")).toBe(true);
    });
    // 科目Bの追跡表：取り出した値（取った値）と処理後の状態の列があり、指定の回数分の行がある
    const [b1, b2] = b.questions;
    expect(b1.explain[0].header).toEqual(expect.arrayContaining(["取った値", "left", "right", "order（処理後）"]));
    expect(b1.explain[0].rows).toHaveLength(3);
    expect(b2.explain[0].header).toEqual(expect.arrayContaining(["取り出した値", "処理後の que（先頭→末尾）"]));
    expect(b2.explain[0].rows).toHaveLength(5);
  });
});

describe("2026-12-04 の計画（弱点克服・第1弾2日目）", () => {
  const p = planOf("2026-12-04");
  test("A2問180秒・B2問600秒、前日の同じ観点を元問題に持つ、検算値の一致、科目Bの追跡表", () => {
    expect(p.examDate).toBe("2026-12-26");
    const [a, b] = p.sets;
    expect(a.setId).toBe("daily-20261204-A01"); expect(a.subject).toBe("A"); expect(a.limitSec).toBe(180); expect(a.questions).toHaveLength(2);
    expect(b.setId).toBe("daily-20261204-B01"); expect(b.subject).toBe("B"); expect(b.limitSec).toBe(600); expect(b.questions).toHaveLength(2);
    const qs = [...a.questions, ...b.questions];
    expect(Object.fromEntries(qs.map(q => [q.id, q.review_of]))).toEqual({ D1204A01: "D1203A01", D1204A02: "D1203A02", D1204B01: "D1203B01", D1204B02: "D1203B02" });
    expect(qs.map(q => q.measures.slice(0, 6))).toEqual(["〔W-A1〕", "〔W-A2〕", "〔W-B1〕", "〔W-B2〕"]);
    const all = PLANS.flatMap(x => x.sets.flatMap(s => s.questions));
    expect(new Set(all.map(q => q.id)).size).toBe(all.length);
    expect(a.questions.reduce((s, q) => s + q.expected_seconds, 0)).toBeLessThanOrEqual(a.limitSec);
    expect(b.questions.reduce((s, q) => s + q.expected_seconds, 0)).toBeLessThanOrEqual(b.limitSec);
    expect(new Set(qs.map(q => q.correct)).size).toBe(4);
    qs.forEach(q => {
      expect(q.kind).toBe("similar");
      expect(q.choices).toHaveLength(4);
      expect(new Set(q.choices.map(c => JSON.stringify(c.cols || c.text))).size).toBe(4);
      q.choices.forEach((c, i) => expect(c.cols || c.text).toEqual(q.verify[i].value));
      expect(q.verify.filter(v => v.reason === "正解").map(v => v.label)).toEqual([q.correct]);
      expect(q.explanation).toMatch(/〔検算〕/);
      expect(q.explain && q.explain.some(t => t.t === "table")).toBe(true);
    });
    const [b1, b2] = b.questions;
    // ①指定回の行を明示する列がある ②各回の「取り出した値・処理後の last・処理後のキュー」が3行
    expect(b1.explain[0].header).toContain("指定の回");
    expect(b1.explain[0].rows.filter(r => r[4].includes("答え"))).toHaveLength(1);
    expect(b2.explain[0].header).toEqual(expect.arrayContaining(["取り出した値", "処理後の last", "処理後の que（先頭→末尾）"]));
    expect(b2.explain[0].rows).toHaveLength(3);
  });
});

describe("2026-12-05 の計画（弱点克服・第1弾3日目・確認）", () => {
  const p = planOf("2026-12-05");
  test("A2問180秒・B2問600秒、前日の同じ観点を元問題に持つ初見の類題、検算値の一致、科目Bの追跡表", () => {
    expect(p.examDate).toBe("2026-12-26");
    const [a, b] = p.sets;
    expect(a.setId).toBe("daily-20261205-A01"); expect(a.subject).toBe("A"); expect(a.limitSec).toBe(180); expect(a.questions).toHaveLength(2);
    expect(b.setId).toBe("daily-20261205-B01"); expect(b.subject).toBe("B"); expect(b.limitSec).toBe(600); expect(b.questions).toHaveLength(2);
    const qs = [...a.questions, ...b.questions];
    expect(Object.fromEntries(qs.map(q => [q.id, q.review_of]))).toEqual({ D1205A01: "D1204A01", D1205A02: "D1204A02", D1205B01: "D1204B01", D1205B02: "D1204B02" });
    expect(qs.map(q => q.measures.slice(0, 6))).toEqual(["〔W-A1〕", "〔W-A2〕", "〔W-B1〕", "〔W-B2〕"]);
    const all = PLANS.flatMap(x => x.sets.flatMap(s => s.questions));
    expect(new Set(all.map(q => q.id)).size).toBe(all.length);
    expect(a.questions.reduce((s, q) => s + q.expected_seconds, 0)).toBeLessThanOrEqual(a.limitSec);
    expect(b.questions.reduce((s, q) => s + q.expected_seconds, 0)).toBeLessThanOrEqual(b.limitSec);
    expect(new Set(qs.map(q => q.correct)).size).toBe(4);
    // 題材が前日と異なる（topic が重ならない）
    const prev = planOf("2026-12-04").sets.flatMap(s => s.questions);
    qs.forEach((q, i) => expect(q.topic).not.toBe(prev[i].topic));
    qs.forEach(q => {
      expect(q.kind).toBe("similar");
      expect(q.choices).toHaveLength(4);
      expect(new Set(q.choices.map(c => JSON.stringify(c.cols || c.text))).size).toBe(4);
      q.choices.forEach((c, i) => expect(c.cols || c.text).toEqual(q.verify[i].value));
      expect(q.verify.filter(v => v.reason === "正解").map(v => v.label)).toEqual([q.correct]);
      expect(q.explanation).toMatch(/〔検算〕/);
      expect(q.explain && q.explain.some(t => t.t === "table")).toBe(true);
    });
    const [b1, b2] = b.questions;
    expect(b1.explain[0].rows.filter(r => r[4].includes("答え"))).toHaveLength(1);
    expect(b2.explain[0].rows).toHaveLength(3);
  });
});

describe("2026-12-06 の計画（作問指示書 v1.0）", () => {
  const p = planOf("2026-12-06");
  test("A2問180秒・B2問600秒、類題IDの割当て、検算値の一致、continue の定義、二分探索の範囲の明記", () => {
    expect(p.examDate).toBe("2026-12-26");
    const [a, b] = p.sets;
    expect(a.setId).toBe("daily-20261206-A01"); expect(a.subject).toBe("A"); expect(a.limitSec).toBe(180); expect(a.questions).toHaveLength(2);
    expect(b.setId).toBe("daily-20261206-B01"); expect(b.subject).toBe("B"); expect(b.limitSec).toBe(600); expect(b.questions).toHaveLength(2);
    const qs = [...a.questions, ...b.questions];
    expect(Object.fromEntries(qs.map(q => [q.id, [q.kind, q.review_of]]))).toEqual({
      D1206A01: ["similar", "D1205A02"], D1206A02: ["similar", "D1115A05"], D1206B01: ["similar", "D1205B01"], D1206B02: ["new", null] });
    const all = PLANS.flatMap(x => x.sets.flatMap(s => s.questions));
    expect(new Set(all.map(q => q.id)).size).toBe(all.length);
    const ids = new Set(all.map(q => q.id));
    qs.filter(q => q.review_of).forEach(q => expect(ids.has(q.review_of)).toBe(true));
    expect(a.questions.reduce((s, q) => s + q.expected_seconds, 0)).toBeLessThanOrEqual(a.limitSec);
    expect(b.questions.reduce((s, q) => s + q.expected_seconds, 0)).toBeLessThanOrEqual(b.limitSec);
    expect(new Set(qs.map(q => q.correct)).size).toBe(4);
    qs.forEach(q => {
      expect(q.choices).toHaveLength(4);
      expect(new Set(q.choices.map(c => JSON.stringify(c.cols || c.text))).size).toBe(4);
      q.choices.forEach((c, i) => expect(c.cols || c.text).toEqual(q.verify[i].value));
      expect(q.verify.filter(v => v.reason === "正解").map(v => v.label)).toEqual([q.correct]);
      expect(q.explanation).toMatch(/〔検算〕/);
      expect(q.explain && q.explain.some(t => t.t === "table")).toBe(true);
    });
    const [b1, b2] = b.questions;
    const text = q => q.body.filter(x => x.t === "p").map(x => x.text).join("");
    expect(text(b1)).toMatch(/continue を実行すると、その回の残りの処理を飛ばす/);
    expect(b1.explain[0].rows).toHaveLength(7);                       // 飛ばした回も1行
    expect(b1.explain[0].rows.filter(r => r[6].includes("答え"))).toHaveLength(1);
    expect(text(b2)).toMatch(/比較の対象となる要素番号の範囲は、left 以上 right 未満/);
    expect(text(b2)).toMatch(/最終的に返す位置は、left 以上 right 以下/);
    expect(b2.explanation).toMatch(/right に記録する/);
    expect(text(b2)).toMatch(/小数点以下を切り捨てる/);
    expect(text(b2)).toMatch(/要素番号は1から始まる/);
    expect(b2.explain[0].rows.filter(r => r[7].includes("答え"))).toHaveLength(1);
  });
});

describe("2026-12-07 の計画（作問指示書 v1.0・20261206_001）", () => {
  const p = planOf("2026-12-07");
  test("A2問180秒・B2問600秒、類題IDの割当て、検算値の一致、指定回3回目、二分探索の1回分", () => {
    expect(p.examDate).toBe("2026-12-26");
    const [a, b] = p.sets;
    expect(a.setId).toBe("daily-20261207-A01"); expect(a.subject).toBe("A"); expect(a.limitSec).toBe(180); expect(a.questions).toHaveLength(2);
    expect(b.setId).toBe("daily-20261207-B01"); expect(b.subject).toBe("B"); expect(b.limitSec).toBe(600); expect(b.questions).toHaveLength(2);
    const qs = [...a.questions, ...b.questions];
    expect(Object.fromEntries(qs.map(q => [q.id, [q.kind, q.review_of]]))).toEqual({
      D1207A01: ["similar", "D1206A01"], D1207A02: ["new", null], D1207B01: ["similar", "D1206B01"], D1207B02: ["similar", "D1206B02"] });
    const all = PLANS.flatMap(x => x.sets.flatMap(s => s.questions));
    expect(new Set(all.map(q => q.id)).size).toBe(all.length);
    const ids = new Set(all.map(q => q.id));
    qs.filter(q => q.review_of).forEach(q => expect(ids.has(q.review_of)).toBe(true));
    expect(a.questions.reduce((s, q) => s + q.expected_seconds, 0)).toBeLessThanOrEqual(a.limitSec);
    expect(b.questions.reduce((s, q) => s + q.expected_seconds, 0)).toBeLessThanOrEqual(b.limitSec);
    expect(new Set(qs.map(q => q.correct)).size).toBe(4);
    qs.forEach(q => {
      expect(q.choices).toHaveLength(4);
      expect(new Set(q.choices.map(c => JSON.stringify(c.cols || c.text))).size).toBe(4);
      q.choices.forEach((c, i) => expect(c.cols || c.text).toEqual(q.verify[i].value));
      expect(q.verify.filter(v => v.reason === "正解").map(v => v.label)).toEqual([q.correct]);
      expect(q.explanation).toMatch(/〔検算〕/);
      expect(q.explain && q.explain.some(t => t.t === "table")).toBe(true);
    });
    const [b1, b2] = b.questions;
    const text = q => q.body.filter(x => x.t === "p").map(x => x.text).join("");
    expect(text(b1)).toMatch(/3回終えた直後/);
    expect(text(b1)).toMatch(/continue を実行すると、その回の残りの処理を飛ばす/);
    expect(b1.explain[0].rows.filter(r => r[6].includes("答え"))).toHaveLength(1);
    expect(b1.explain[0].rows.slice(0, 2).some(r => r[2] === "はい")).toBe(true);   // 指定回の前に飛ばす回
    expect(text(b2)).toMatch(/比較の対象となる要素番号の範囲は、left 以上 right 未満/);
    expect(text(b2)).toMatch(/最終的に返す位置は、left 以上 right 以下/);
    expect(text(b2)).toMatch(/小数点以下を切り捨てる/);
    expect(b2.explain[0].header).toEqual(["比較前の left, right", "mid", "a[mid]", "比較の結果", "更新", "比較後の left, right", "指定の回"]);
    const ans = b2.explain[0].rows.find(r => r[6].includes("答え"));
    expect(new Set([ans[1], ans[2], ans[5].split(", ")[0]]).size).toBe(3);   // mid・a[mid]・更新後の left が別の数
  });
});

describe("2026-12-08 の計画（作問依頼 v1.0・20261206_003）", () => {
  const p = planOf("2026-12-08");
  test("A2問180秒・B2問600秒、類題IDの割当て、検算値の一致、スタックの2回目、最大値と位置", () => {
    expect(p.examDate).toBe("2026-12-26");
    const [a, b] = p.sets;
    expect(a.setId).toBe("daily-20261208-A01"); expect(a.subject).toBe("A"); expect(a.limitSec).toBe(180); expect(a.questions).toHaveLength(2);
    expect(b.setId).toBe("daily-20261208-B01"); expect(b.subject).toBe("B"); expect(b.limitSec).toBe(600); expect(b.questions).toHaveLength(2);
    const qs = [...a.questions, ...b.questions];
    expect(Object.fromEntries(qs.map(q => [q.id, [q.kind, q.review_of]]))).toEqual({
      D1208A01: ["similar", "D1207A02"], D1208A02: ["similar", "D1113A01"], D1208B01: ["new", null], D1208B02: ["new", null] });
    const all = PLANS.flatMap(x => x.sets.flatMap(s => s.questions));
    expect(new Set(all.map(q => q.id)).size).toBe(all.length);
    const ids = new Set(all.map(q => q.id));
    qs.filter(q => q.review_of).forEach(q => expect(ids.has(q.review_of)).toBe(true));
    expect(a.questions.reduce((s, q) => s + q.expected_seconds, 0)).toBeLessThanOrEqual(a.limitSec);
    expect(b.questions.reduce((s, q) => s + q.expected_seconds, 0)).toBeLessThanOrEqual(b.limitSec);
    expect(new Set(qs.map(q => q.correct)).size).toBe(4);
    qs.forEach(q => {
      expect(q.choices).toHaveLength(4);
      expect(new Set(q.choices.map(c => JSON.stringify(c.cols || c.text))).size).toBe(4);
      q.choices.forEach((c, i) => expect(c.cols || c.text).toEqual(q.verify[i].value));
      expect(q.verify.filter(v => v.reason === "正解").map(v => v.label)).toEqual([q.correct]);
      expect(q.explanation).toMatch(/〔検算〕/);
      expect(q.explain && q.explain.some(t => t.t === "table")).toBe(true);
    });
    const [a1, a2] = a.questions; const [b1, b2] = b.questions;
    const text = q => q.body.filter(x => x.t === "p").map(x => x.text).join("");
    expect(text(a2)).toMatch(/ネットワークアドレスからブロードキャストアドレスまでのアドレス範囲/);
    expect(text(b1)).toMatch(/2回終えた直後/);
    expect(b1.explain[0].rows.filter(r => r[4].includes("答え"))).toHaveLength(1);
    expect(b1.explain[0].rows[0][3]).not.toBe(b1.explain[0].rows[1][3]);   // 1回目と2回目の状態が異なる
    expect(text(b2)).toMatch(/要素番号は1から始まる/);
    expect(b2.choice_header).toEqual(["maxV", "pos"]);
    expect(b2.explain[0].header).toEqual(["i", "a[i]", "a[i] ＞ maxV", "処理後の maxV", "処理後の pos"]);
    expect(b2.body.find(x => x.t === "code").text).toMatch(/a\[i\] ＞ maxV/);
  });
});

describe("2026-12-09 の計画（作問依頼 v1.0・20261207_001）", () => {
  const p = planOf("2026-12-09");
  test("A2問180秒・B2問600秒、類題IDの割当て、検算値の一致、ミリ秒、集計、二分探索の終了、複合トレース", () => {
    expect(p.examDate).toBe("2026-12-26");
    const [a, b] = p.sets;
    expect(a.setId).toBe("daily-20261209-A01"); expect(a.subject).toBe("A"); expect(a.limitSec).toBe(180); expect(a.questions).toHaveLength(2);
    expect(b.setId).toBe("daily-20261209-B01"); expect(b.subject).toBe("B"); expect(b.limitSec).toBe(600); expect(b.questions).toHaveLength(2);
    const qs = [...a.questions, ...b.questions];
    expect(Object.fromEntries(qs.map(q => [q.id, [q.kind, q.review_of]]))).toEqual({
      D1209A01: ["similar", "D1208A01"], D1209A02: ["similar", "D1206A02"], D1209B01: ["similar", "D1207B02"], D1209B02: ["new", null] });
    const all = PLANS.flatMap(x => x.sets.flatMap(s => s.questions));
    expect(new Set(all.map(q => q.id)).size).toBe(all.length);
    const ids = new Set(all.map(q => q.id));
    qs.filter(q => q.review_of).forEach(q => expect(ids.has(q.review_of)).toBe(true));
    expect(a.questions.reduce((s, q) => s + q.expected_seconds, 0)).toBeLessThanOrEqual(a.limitSec);
    expect(b.questions.reduce((s, q) => s + q.expected_seconds, 0)).toBeLessThanOrEqual(b.limitSec);
    expect(new Set(qs.map(q => q.correct)).size).toBe(4);
    qs.forEach(q => {
      expect(q.choices).toHaveLength(4);
      expect(new Set(q.choices.map(c => JSON.stringify(c.cols || c.text))).size).toBe(4);
      q.choices.forEach((c, i) => expect(c.cols || c.text).toEqual(q.verify[i].value));
      expect(q.verify.filter(v => v.reason === "正解").map(v => v.label)).toEqual([q.correct]);
      expect(q.explanation).toMatch(/〔検算〕/);
      expect(q.explain && q.explain.some(t => t.t === "table")).toBe(true);
    });
    const [a1, a2] = a.questions; const [b1, b2] = b.questions;
    const text = q => q.body.filter(x => x.t === "p").map(x => x.text).join("");
    a1.choices.forEach(c => expect(c.text).toMatch(/ミリ秒$/));
    expect(text(a2)).toMatch(/COUNT\(列名\) は、その列の値が NULL でない行の数を返す/);
    expect(a2.body.find(x => x.t === "code").text).toMatch(/GROUP BY/);
    expect(text(b1)).toMatch(/比較の対象となる要素番号の範囲は、left 以上 right 未満/);
    expect(text(b1)).toMatch(/最終的に返す位置は、left 以上 right 以下/);
    expect(b1.explain[0].rows[b1.explain[0].rows.length - 1][5]).toBe("終了");
    expect(text(b2)).toMatch(/4回終えた直後/);
    expect(b2.explain[0].rows.filter(r => r[5].includes("答え"))).toHaveLength(1);
  });
});

describe("2026-12-10 の計画（作問依頼 v1.0・20261209_001）", () => {
  const p = planOf("2026-12-10");
  test("A2問180秒・B2問600秒、類題IDの割当て、検算値の一致、A1とA2の数値の独立、Bの助言、二分探索の終了、配列更新の短縮", () => {
    expect(p.examDate).toBe("2026-12-26");
    const [a, b] = p.sets;
    expect(a.setId).toBe("daily-20261210-A01"); expect(a.subject).toBe("A"); expect(a.limitSec).toBe(180); expect(a.questions).toHaveLength(2);
    expect(b.setId).toBe("daily-20261210-B01"); expect(b.subject).toBe("B"); expect(b.limitSec).toBe(600); expect(b.questions).toHaveLength(2);
    const qs = [...a.questions, ...b.questions];
    expect(Object.fromEntries(qs.map(q => [q.id, [q.kind, q.review_of]]))).toEqual({
      D1210A01: ["similar", "D1209A01"], D1210A02: ["similar", "D1209A01"], D1210B01: ["similar", "D1209B01"], D1210B02: ["similar", "D1209B02"] });
    const all = PLANS.flatMap(x => x.sets.flatMap(s => s.questions));
    expect(new Set(all.map(q => q.id)).size).toBe(all.length);
    const ids = new Set(all.map(q => q.id));
    qs.forEach(q => expect(ids.has(q.review_of)).toBe(true));
    expect(a.questions.reduce((s, q) => s + q.expected_seconds, 0)).toBeLessThanOrEqual(a.limitSec);
    expect(b.questions.reduce((s, q) => s + q.expected_seconds, 0)).toBeLessThanOrEqual(b.limitSec);
    expect(new Set(qs.map(q => q.correct)).size).toBe(4);
    qs.forEach(q => {
      expect(q.choices).toHaveLength(4);
      expect(new Set(q.choices.map(c => JSON.stringify(c.cols || c.text))).size).toBe(4);
      q.choices.forEach((c, i) => expect(c.cols || c.text).toEqual(q.verify[i].value));
      expect(q.verify.filter(v => v.reason === "正解").map(v => v.label)).toEqual([q.correct]);
      expect(q.explanation).toMatch(/〔検算〕/);
      expect(q.explain && q.explain.some(t => t.t === "table")).toBe(true);
    });
    const [a1, a2] = a.questions; const [b1, b2] = b.questions;
    const text = q => q.body.filter(x => x.t === "p").map(x => x.text).join("");
    // A1 の本文・選択肢に、A2 の正答（40ミリ秒）や A2 の数値が出ない
    const a2ok = a2.choices.find(c => c.label === a2.correct).text;
    expect(JSON.stringify(a1)).not.toContain(a2ok);
    expect(text(a1)).not.toMatch(/2\.5GHz|5×10⁷/);
    expect(b.advice).toMatch(/仮に選ぶか保留して、次の問題へ進む/);
    expect(b.advice).toMatch(/未回答の問題を残さない/);
    expect(text(b1)).toMatch(/left ＜ right が成り立たなくなったときに終了する/);
    expect(b1.explain[0].rows[b1.explain[0].rows.length - 1][5]).toBe("終了");
    expect(b1.explain[0].rows).toHaveLength(3);                 // 2回＋終了の行
    expect(b2.explain[0].rows).toHaveLength(3);                 // 3回で終わる短い配列
    expect(b2.expected_seconds).toBeGreaterThanOrEqual(150); expect(b2.expected_seconds).toBeLessThanOrEqual(180);
  });
});

describe("2026-12-11 の計画（作問依頼 v1.0・20261210_001）", () => {
  const p = planOf("2026-12-11");
  test("A2問180秒・B2問600秒、類題IDの割当て、検算値の一致、式を示さない A1、全処理終了時の誤答、途中から始めるスタック", () => {
    expect(p.examDate).toBe("2026-12-26");
    const [a, b] = p.sets;
    expect(a.setId).toBe("daily-20261211-A01"); expect(a.subject).toBe("A"); expect(a.limitSec).toBe(180); expect(a.questions).toHaveLength(2);
    expect(b.setId).toBe("daily-20261211-B01"); expect(b.subject).toBe("B"); expect(b.limitSec).toBe(600); expect(b.questions).toHaveLength(2);
    const qs = [...a.questions, ...b.questions];
    expect(Object.fromEntries(qs.map(q => [q.id, [q.kind, q.review_of]]))).toEqual({
      D1211A01: ["similar", "D1210A02"], D1211A02: ["similar", "D1208A02"], D1211B01: ["similar", "D1210B02"], D1211B02: ["new", null] });
    const all = PLANS.flatMap(x => x.sets.flatMap(s => s.questions));
    expect(new Set(all.map(q => q.id)).size).toBe(all.length);
    const ids = new Set(all.map(q => q.id));
    qs.filter(q => q.review_of).forEach(q => expect(ids.has(q.review_of)).toBe(true));
    expect(a.questions.reduce((s, q) => s + q.expected_seconds, 0)).toBeLessThanOrEqual(a.limitSec);
    expect(b.questions.reduce((s, q) => s + q.expected_seconds, 0)).toBeLessThanOrEqual(b.limitSec);
    qs.forEach(q => expect(q.expected_seconds).toBeLessThanOrEqual(300));
    expect(new Set(qs.map(q => q.correct)).size).toBe(4);
    qs.forEach(q => {
      expect(q.choices).toHaveLength(4);
      expect(new Set(q.choices.map(c => JSON.stringify(c.cols || c.text))).size).toBe(4);
      q.choices.forEach((c, i) => expect(c.cols || c.text).toEqual(q.verify[i].value));
      expect(q.verify.filter(v => v.reason === "正解").map(v => v.label)).toEqual([q.correct]);
      expect(q.explanation).toMatch(/〔検算〕/);
      expect(q.explain && q.explain.some(t => t.t === "table")).toBe(true);
    });
    const [a1, a2] = a.questions; const [b1, b2] = b.questions;
    const text = q => q.body.filter(x => x.t === "p").map(x => x.text).join("");
    expect(text(a1)).not.toMatch(/×.*÷|命令数 ×|総クロック数/);           // 式を直接示さない
    expect(a1.verify.map(v => v.reason).join("")).toMatch(/欠落[\s\S]*乗除[\s\S]*換算/);
    expect(JSON.stringify(a2)).not.toMatch(/CPI|クロック/);                // A2 に A1 のヒントがない
    expect(b1.verify.some(v => v.reason.startsWith("全処理が終わった後"))).toBe(true);
    expect(b1.explain[0].rows).toHaveLength(4);
    expect(text(b2)).toMatch(/5番目の字句を処理した直後の stack は/);
    expect(text(b2)).toMatch(/7番目の字句を処理した直後/);
    expect(b.advice).toMatch(/どこから・どこまで・何を答えるか/);
    expect(b.advice).toMatch(/未回答の問題を残さない/);
  });
});

describe("2026-12-12 の計画（作問依頼 v1.0・20261212_003）", () => {
  const p = planOf("2026-12-12");
  test("A2問180秒・B2問600秒、類題IDの割当て、検算値の一致、稼働率・CSRF・二分探索の間隔反復・キューの複合トレース", () => {
    expect(p.examDate).toBe("2026-12-26");
    const [a, b] = p.sets;
    expect(a.setId).toBe("daily-20261212-A01"); expect(a.subject).toBe("A"); expect(a.limitSec).toBe(180); expect(a.questions).toHaveLength(2);
    expect(b.setId).toBe("daily-20261212-B01"); expect(b.subject).toBe("B"); expect(b.limitSec).toBe(600); expect(b.questions).toHaveLength(2);
    const qs = [...a.questions, ...b.questions];
    expect(Object.fromEntries(qs.map(q => [q.id, [q.kind, q.review_of]]))).toEqual({
      D1212A01: ["new", null], D1212A02: ["new", null], D1212B01: ["similar", "D1210B01"], D1212B02: ["new", null] });
    const all = PLANS.flatMap(x => x.sets.flatMap(s => s.questions));
    expect(new Set(all.map(q => q.id)).size).toBe(all.length);
    const ids = new Set(all.map(q => q.id));
    qs.filter(q => q.review_of).forEach(q => expect(ids.has(q.review_of)).toBe(true));
    expect(a.questions.reduce((s, q) => s + q.expected_seconds, 0)).toBeLessThanOrEqual(a.limitSec);
    expect(b.questions.reduce((s, q) => s + q.expected_seconds, 0)).toBeLessThanOrEqual(b.limitSec);
    qs.forEach(q => expect(q.expected_seconds).toBeLessThanOrEqual(300));
    expect(new Set(qs.map(q => q.correct)).size).toBe(4);
    qs.forEach(q => {
      expect(q.choices).toHaveLength(4);
      expect(new Set(q.choices.map(c => JSON.stringify(c.cols || c.text))).size).toBe(4);
      q.choices.forEach((c, i) => expect(c.cols || c.text).toEqual(q.verify[i].value));
      expect(q.verify.filter(v => v.reason === "正解").map(v => v.label)).toEqual([q.correct]);
      expect(q.explanation).toMatch(/〔検算〕/);
      expect(q.explain && q.explain.some(t => t.t === "table")).toBe(true);
    });
    const [a1, a2] = a.questions; const [b1, b2] = b.questions;
    const text = q => q.body.filter(x => x.t === "p").map(x => x.text).join("");
    expect(text(a1)).toMatch(/どちらか一方のサーバが稼働していれば/);
    expect(text(a1)).not.toMatch(/MTBF ÷|並列/);                         // 公式・構成名を示さない
    expect(JSON.stringify(a2.body)).not.toMatch(/CSRF|クロスサイト/);      // 攻撃名を本文で示さない
    expect(text(b1)).toMatch(/left ＝ 1、right ＝ 6 だった/);
    expect(b1.explain[0].rows[b1.explain[0].rows.length - 1][5]).toBe("終了");
    expect(text(b2)).toMatch(/3回目の繰返しの処理を終えた直後/);
    expect(b2.choice_header).toEqual(["que", "d"]);
    expect(b.advice).toMatch(/どこから始め、どこで止め、何を答えるか/);
    expect(b.advice).toMatch(/見直しは残り時間の範囲で/);
  });
});

// 12/13・12/14 共通：日次セットの基本条件
function checkDailyPlan(date, expectReview, examDate = "2026-12-26") {
  const p = planOf(date);
  expect(p.examDate).toBe(examDate);
  const ymd = date.replace(/-/g, "");
  const [a, b] = p.sets;
  expect(a.setId).toBe(`daily-${ymd}-A01`); expect(a.subject).toBe("A"); expect(a.limitSec).toBe(180); expect(a.questions).toHaveLength(2);
  expect(b.setId).toBe(`daily-${ymd}-B01`); expect(b.subject).toBe("B"); expect(b.limitSec).toBe(600); expect(b.questions).toHaveLength(2);
  const qs = [...a.questions, ...b.questions];
  expect(Object.fromEntries(qs.map(q => [q.id, [q.kind, q.review_of]]))).toEqual(expectReview);
  const all = PLANS.flatMap(x => x.sets.flatMap(s => s.questions));
  expect(new Set(all.map(q => q.id)).size).toBe(all.length);
  const ids = new Set(all.map(q => q.id));
  qs.filter(q => q.review_of).forEach(q => expect(ids.has(q.review_of)).toBe(true));
  const mockIds = new Set([...QA1, ...QB1, ...QA2, ...QB2, ...QA3, ...QB3].map(q => q.id));
  qs.forEach(q => expect(mockIds.has(q.id)).toBe(false));
  expect(a.questions.reduce((s, q) => s + q.expected_seconds, 0)).toBeLessThanOrEqual(a.limitSec);
  expect(b.questions.reduce((s, q) => s + q.expected_seconds, 0)).toBeLessThanOrEqual(b.limitSec);
  qs.forEach(q => expect(q.expected_seconds).toBeLessThanOrEqual(300));
  expect(new Set(qs.map(q => q.correct)).size).toBe(4);
  qs.forEach(q => {
    expect(q.choices).toHaveLength(4);
    expect(new Set(q.choices.map(c => JSON.stringify(c.cols || c.text))).size).toBe(4);
    q.choices.forEach((c, i) => expect(c.cols || c.text).toEqual(q.verify[i].value));
    expect(q.verify.filter(v => v.reason === "正解").map(v => v.label)).toEqual([q.correct]);
    expect(q.explanation).toMatch(/〔検算〕/);
    expect(q.explain && q.explain.some(t => t.t === "table")).toBe(true);
  });
  expect(b.advice).toMatch(/何を答えるか/);
  expect(b.advice).toMatch(/5分を目安に保留するか仮に選んで/);
  return { a, b };
}

describe("2026-12-13 の計画（作問依頼 20261214_001）", () => {
  test("A2問・B2問、類題ID、検算値、二分探索は初期状態から、キューは指定時刻で終了", () => {
    const { b } = checkDailyPlan("2026-12-13", {
      D1213A01: ["new", null], D1213A02: ["new", null], D1213B01: ["similar", "D1212B01"], D1213B02: ["similar", "D1113B02"] });
    const [b1, b2] = b.questions;
    const text = q => q.body.filter(x => x.t === "p").map(x => x.text).join("");
    expect(text(b1)).not.toMatch(/だった。この状態から/);            // 途中からでなく初期状態から
    expect(b2.explain[0].header).toEqual(["処理後の時刻", "実行したタスク", "実行後の残り", "処理後の並び（先頭→末尾）", "指定"]);
  });
});

describe("2026-12-14 の計画（作問依頼 20261214_001）", () => {
  test("A2問・B2問、検算値、条件付き確率・MAC/IP・隣接同値の再出現・架空ログの照合", () => {
    const { a, b } = checkDailyPlan("2026-12-14", {
      D1214A01: ["new", null], D1214A02: ["new", null], D1214B01: ["new", null], D1214B02: ["new", null] });
    const [a1, a2] = a.questions; const [b1, b2] = b.questions;
    expect(b1.choices.find(c => c.label === b1.correct).text).toBe("{4, 7, 4, 2, 4}");   // 離れた位置の再出現を含む
    expect(JSON.stringify(b2)).toMatch(/架空/);
    expect(JSON.stringify(b2.body)).not.toMatch(/<script|' OR |SELECT /i);            // 実行可能な攻撃文字列を含まない
    expect(a2.choice_header).toEqual(["宛先 MAC アドレス", "宛先 IP アドレス"]);
  });
});

describe("12/13・12/14 の再査読対応（mailbox 20261215_001 の必須修正3件）", () => {
  const qOf = (date, id) => planOf(date).sets.flatMap(s => s.questions).find(q => q.id === id);
  test("D1213A02：誤答エを具体的な参照経路で説明し、標準の間接アドレス指定と区別する（正答・選択肢は不変）", () => {
    const q = qOf("2026-12-13", "D1213A02");
    expect(q.correct).toBe("ア");
    expect(q.choices.map(c => c.text)).toEqual(["260", "230", "500", "900"]);
    const e = q.verify.find(v => v.label === "エ").reason;
    expect(e).toMatch(/番地230の内容260を、さらに番地として参照/);
    expect(e).not.toMatch(/間接アドレス指定/);
    expect(q.explanation).toMatch(/標準の間接アドレス指定は、アドレス部の番地200の内容 500 を番地として、番地500の内容 40/);
  });
  test("D1214B01：入力の要素数は1以上と本文に明記（正答は不変）", () => {
    const q = qOf("2026-12-14", "D1214B01");
    expect(q.body[0].text).toMatch(/a の要素数は1以上とする/);
    expect(q.choices.find(c => c.label === q.correct).text).toBe("{4, 7, 4, 2, 4}");
  });
  test("D1214B02：各誤答は3条件のうちちょうど1つだけを満たさない（行6は別IDの社外からの成功）", () => {
    const q = qOf("2026-12-14", "D1214B02");
    const rows = q.body.find(b => b.t === "table").rows;
    expect(rows[5]).toEqual(["6", "09:31", "u103", "203.0.113.8", "成功"]);
    expect(q.choices.find(c => c.label === q.correct).text).toBe("行4");
    const r = Object.fromEntries(q.verify.map(v => [v.value, v.reason]));
    expect(r["行5"]).toMatch(/条件「社外から」を満たさない/);
    expect(r["行5"]).not.toMatch(/通常の利用/);
    expect(r["行2と行3"]).toMatch(/条件「成功」を満たさない/);
    expect(r["行6"]).toMatch(/条件「u102」を満たさない/);
    expect(q.explanation).not.toMatch(/通常の利用/);
  });
});

describe("2026-12-15〜17 の計画（作問指示 20261217_001）", () => {
  const ans = q => { const c = q.choices.find(x => x.label === q.correct); return c.cols || c.text; };
  const ptext = q => q.body.filter(x => x.t === "p").map(x => x.text).join("");
  test("12/15：類題4問（確率・指標アドレス・ラウンドロビン・認証ログ）、受験日は12/24", () => {
    const { a, b } = checkDailyPlan("2026-12-15", {
      D1215A01: ["similar", "D1214A01"], D1215A02: ["similar", "D1213A02"], D1215B01: ["similar", "D1213B02"], D1215B02: ["similar", "D1214B02"] }, "2026-12-24");
    const [a1, a2] = a.questions; const [b1, b2] = b.questions;
    expect(ans(a1)).toBe("2/5");
    expect(ans(a2)).toBe("310");
    expect(ans(b1)).toBe("{1, 3}（残り 1:2、3:1）");
    expect(b1.explain[0].header).toEqual(["処理後の時刻", "実行したタスク", "実行した時間", "実行後の残り", "処理後の並び（先頭→末尾）", "指定"]);
    expect(b1.explain[0].rows[b1.explain[0].rows.length - 1][0]).toBe("5");       // 指定時刻にちょうど到達
    expect(ans(b2)).toBe("行3");
    expect(JSON.stringify(b2)).toMatch(/架空/);
  });
  test("12/16：XSS/CSRF・2の補数・キューの値の持ち越し（ちょうど0は完了）・二重ループ", () => {
    const { a, b } = checkDailyPlan("2026-12-16", {
      D1216A01: ["new", null], D1216A02: ["new", null], D1216B01: ["similar", "D1212B02"], D1216B02: ["new", null] }, "2026-12-24");
    const [a1, a2] = a.questions; const [b1, b2] = b.questions;
    expect(a1.choice_header).toEqual(["攻撃の名称", "有効な対策"]);
    expect(ans(a1)[0]).toBe("クロスサイトスクリプティング");
    expect(JSON.stringify(a1.body)).not.toMatch(/<script|alert\(/i);
    expect(ans(a2)).toBe("-106");
    expect(ans(b1)).toEqual(["{5}", "6"]);
    expect(ptext(b1)).toMatch(/que には戻さず、m も変えない/);
    expect(b1.explain[0].rows[1].slice(1, 4)).toEqual(["4", "4", "完了"]);       // 残りがちょうど0の回
    expect(ans(b2)).toEqual(["10", "4"]);
    expect(b2.explain[0].rows).toHaveLength(10);
  });
  test("12/17：2進小数→16進・/26 の所属・二次元配列の引数・ログの「以降」", () => {
    const { a, b } = checkDailyPlan("2026-12-17", {
      D1217A01: ["similar", "D1213A01"], D1217A02: ["new", null], D1217B01: ["new", null], D1217B02: ["similar", "D1215B02"] }, "2026-12-24");
    const [a1, a2] = a.questions; const [b1, b2] = b.questions;
    expect(ans(a1)).toBe("2D.C");
    expect(ans(a2)).toBe("172.16.5.100");
    expect(ans(b1)).toBe("12");
    expect(ans(b2)).toBe("行2と行5");
    expect(b2.body.find(x => x.t === "table").rows[1][1]).toBe("10:00");          // 境界時刻ちょうどの行を含む
  });
});

describe("2026-12-18〜20 の計画（作問指示 20261220_001）", () => {
  const ans = q => { const c = q.choices.find(x => x.label === q.correct); return c.cols || c.text; };
  const ptext = q => q.body.filter(x => x.t === "p").map(x => x.text).join("");
  test("12/18：2の補数を読む・CSRF の事例・キューの最後の1回・二重ループの比較と成立", () => {
    const { a, b } = checkDailyPlan("2026-12-18", {
      D1218A01: ["similar", "D1216A02"], D1218A02: ["similar", "D1216A01"], D1218B01: ["similar", "D1216B01"], D1218B02: ["similar", "D1216B02"] }, "2026-12-24");
    const [a1, a2] = a.questions; const [b1, b2] = b.questions;
    expect(ans(a1)).toBe("-42");
    expect(a1.choices.map(c => c.text).sort()).toEqual(["-41", "-42", "-86", "214"]);
    expect(ans(a2)).toEqual(["クロスサイトリクエストフォージェリ", "更新要求に推測困難なトークンを含め照合する"]);
    expect(JSON.stringify(a2.body)).not.toMatch(/<script|alert\(/i);
    expect(ans(b1)).toEqual(["{3, 8, 1}", "6"]);
    expect(b1.choices.map(c => c.cols)).toContainEqual(["{5, 3, 8}", "4"]);          // 直前状態の誤答
    expect(ptext(b1)).toMatch(/処理後/);
    expect(ans(b2)).toEqual(["6", "3"]);
    expect(b2.explain[0].rows).toHaveLength(6);
    expect(b.advice).toMatch(/終了30秒前に、未回答の問題がないか確認する/);
  });
  test("12/19：確率・指標アドレス・二次元配列（行の合計）・ログの時刻の境界", () => {
    const { a, b } = checkDailyPlan("2026-12-19", {
      D1219A01: ["similar", "D1215A01"], D1219A02: ["similar", "D1215A02"], D1219B01: ["similar", "D1217B01"], D1219B02: ["similar", "D1217B02"] }, "2026-12-24");
    const [a1, a2] = a.questions; const [b1, b2] = b.questions;
    expect(ans(a1)).toBe("3/5");
    expect(ans(a2)).toBe("380");
    expect(a2.choices.map(c => c.text)).toContain("270");                              // 番地だけの誤答
    expect(ans(b1)).toBe("16");
    expect(ans(b2)).toBe("行2");
    expect(b2.choices.map(c => c.text)).toContain("該当する記録はない");
  });
  test("12/20：2の補数の加算・/27 の所属・ラウンドロビン・二重ループ（＞ と ≧）", () => {
    const { a, b } = checkDailyPlan("2026-12-20", {
      D1220A01: ["similar", "D1216A02"], D1220A02: ["similar", "D1217A02"], D1220B01: ["similar", "D1215B01"], D1220B02: ["similar", "D1216B02"] }, "2026-12-24");
    const [a1, a2] = a.questions; const [b1, b2] = b.questions;
    expect(ans(a1)).toBe("-111");
    expect(ptext(a1)).toMatch(/数学上の和ではなく/);
    expect(ans(a2)).toBe("192.168.40.120");
    expect(ans(b1)).toBe("{1, 3}（残り 1:1、3:2）");
    expect(b1.explain[0].rows[b1.explain[0].rows.length - 1][0]).toBe("5");
    expect(ans(b2)).toEqual(["10", "6"]);
    expect(b2.explain[0].rows).toHaveLength(10);
  });
});

describe("2026-12-21 の計画（作問指示 20261221_001）", () => {
  const ans = q => { const c = q.choices.find(x => x.label === q.correct); return c.cols || c.text; };
  test("12/21：2進小数→16進・/28 の全体の範囲・二次元配列の列集計・キューの停止回", () => {
    const { a, b } = checkDailyPlan("2026-12-21", {
      D1221A01: ["similar", "D1217A01"], D1221A02: ["similar", "D1220A02"], D1221B01: ["similar", "D1217B01"], D1221B02: ["similar", "D1218B01"] }, "2026-12-24");
    const [a1, a2] = a.questions; const [b1, b2] = b.questions;
    expect(ans(a1)).toBe("5A.A");
    expect(a1.choices.map(c => c.text)).toContain("5A.5");                            // 小数部の位が変わる誤答
    expect(ans(a2)).toBe("10.8.3.32 〜 10.8.3.47");
    expect(a2.choices.map(c => c.text)).toContain("10.8.3.33 〜 10.8.3.46");          // 割当て範囲との区別
    expect(ans(b1)).toBe("19");
    expect(ans(b2)).toEqual(["{4}", "10"]);
    expect(b2.choices.map(c => c.cols)).toContainEqual(["{2, 4}", "8"]);              // 1回手前の状態
    expect(b2.explain[0].rows).toHaveLength(4);
    expect(a.advice).toBe("設問で求める値を先に確認し、途中で求めた値と答えを分けてメモする。");
    expect(b.advice).toMatch(/終了30秒前に、未回答の問題がないか確認する/);
  });
});

test("12/22のミニ模試v2：科目別時間・元原稿の採点キー・10問の登録", () => {
  const miniMock = planOf("2026-12-22");
  expect(miniMock.planId).toBe("plan-20261222-mini-mock-v2");
  expect(miniMock.examDate).toBe("2026-12-24");

  const [a, b] = miniMock.sets;
  expect(a).toMatchObject({ setId: "daily-20261222-A01", subject: "A", limitSec: 360 });
  expect(b).toMatchObject({ setId: "daily-20261222-B01", subject: "B", limitSec: 1800 });
  expect(a.questions.map(q => q.correct)).toEqual(["ウ", "ア", "エ", "イ"]);
  expect(b.questions.map(q => q.correct)).toEqual(["イ", "エ", "ア", "ウ", "エ", "ア"]);
  expect(findSet(b.setId).set).toBe(b);

  const questions = [...a.questions, ...b.questions];
  const otherIds = new Set([
    ...PLANS.filter(p => p !== miniMock).flatMap(p => p.sets.flatMap(s => s.questions)),
    ...QA1, ...QB1, ...QA2, ...QB2, ...QA3, ...QB3,
  ].map(q => q.id));
  expect(new Set(questions.map(q => q.id)).size).toBe(10);
  questions.forEach(q => {
    expect(otherIds.has(q.id)).toBe(false);
    expect(q.choices.map(c => c.label)).toEqual(["ア", "イ", "ウ", "エ"]);
    expect(q.verify.map(v => v.value)).toEqual(q.choices.map(c => c.text));
  });
});

test("12/23の直前確認：査読済みの4問・採点キー・表示形式", () => {
  const { a, b } = checkDailyPlan("2026-12-23", {
    D1223A01: ["similar", "MM1222A02"], D1223A02: ["similar", "MM1222A03"],
    D1223B01: ["similar", "MM1222B04"], D1223B02: ["similar", "MM1222B06"],
  }, "2026-12-24");
  expect([...a.questions, ...b.questions].map(q => q.correct)).toEqual(["イ", "ウ", "エ", "ア"]);
  expect(b.questions[0].body.find(block => block.t === "code").text).toMatch(/lo ← □/);
  const log = b.questions[1];
  expect(log.body.find(block => block.t === "code").text).toContain("5 / 09:40 / U07 / ERR");
  expect(log.explain.find(block => block.t === "table").rows.filter(([, status]) => status === "○")
    .map(([row]) => row)).toEqual(["2", "5"]);
});
