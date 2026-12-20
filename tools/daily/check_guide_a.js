// 科目Aの開始前案内の確認（node tools/daily/check_guide_a.js YYYY-MM-DD ...）：開始前の画面に解法の手掛かりが出ないこと、提出後の解説で手順を確認できること
// GPT 査読 mailbox 20261220_002 の限定再査読用（12/21 分は作問指示 20261221_001 の「提出前のヒント非表示」の確認に使用）。iPad 縦（820×1180）で確認する。
const { chromium } = require("playwright");
const fs = require("fs");
const OUT = __dirname + "/shots"; fs.mkdirSync(OUT, { recursive: true });
// 修正前の案内に含まれていた解法の手掛かり（開始前に出てはいけない）と、提出後の解説で確認できるべき語句
const RULES = {
  "2026-12-18": { banned: ["反転", "＋1", "負号", "起きた場所"], after: ["反転", "負号", "トークン"] },
  "2026-12-19": { banned: ["分母", "番地 → 内容", "取り出す番地"], after: ["分母", "番地270の内容"] },
  "2026-12-20": { banned: ["32ずつ", "下位8ビット", "範囲の上下"], after: ["下位8ビット", "32 ずつ"] },
  "2026-12-21": { banned: ["0を補", "4桁", "16ずつ", "ブロードキャスト"], after: ["右へ4桁ずつ", "16 ずつ"] },
};
const log = []; const ok = (c, m) => { log.push((c ? "OK  " : "NG  ") + m); if (!c) process.exitCode = 1; };
(async () => {
  const browser = await chromium.launch();
  for (const DATE of process.argv.slice(2)) {
    const plan = JSON.parse(fs.readFileSync(`${__dirname}/../../src/daily/data/${DATE}.json`, "utf-8"));
    const set = plan.sets.find(s => s.subject === "A"); const rule = RULES[DATE];
    const ctx = await browser.newContext({ viewport: { width: 820, height: 1180 }, deviceScaleFactor: 2, hasTouch: true });
    const page = await ctx.newPage();
    await page.clock.install({ time: new Date(`${DATE}T16:00:00+09:00`) });
    await page.goto("http://localhost:5057/daily");
    await page.evaluate(() => localStorage.clear()); await page.reload();
    await page.clock.pauseAt(await page.evaluate(() => Date.now()) + 1000); await page.clock.runFor(1000);
    await page.getByText(/^今日は .*（日本時間）$/).waitFor();
    // 一覧画面（開始前）
    const list = await page.locator("body").innerText();
    for (const w of rule.banned) ok(!list.includes(w), `${DATE}: 一覧画面に「${w}」を表示しない`);
    await page.getByRole("button", { name: "このセットに取り組む" }).nth(0).click();
    await page.clock.runFor(10);
    const intro = await page.locator("body").innerText();
    ok(intro.includes(set.goal) && intro.includes(set.advice), `${DATE}: ${set.setId} 開始前に共通の目標・進め方を表示`);
    for (const w of rule.banned) ok(!intro.includes(w), `${DATE}: ${set.setId} 開始前の画面に「${w}」を表示しない`);
    await page.screenshot({ path: `${OUT}/${DATE}_ipad_intro_A_fixed.png`, fullPage: true });
    await page.getByRole("button", { name: "開始する", exact: true }).click();
    for (let i = 0; i < set.questions.length; i++) {
      const q = set.questions[i];
      await page.getByText(`問${i + 1}／${set.questions.length}`).first().waitFor();
      if (q.choice_header) await page.locator("tr[role=radio]").nth(q.choices.findIndex(c => c.label === q.correct)).click();
      else await page.getByRole("radio", { name: new RegExp("^" + q.correct) }).click();
      await page.clock.runFor(2000);
      if (i < set.questions.length - 1) await page.getByRole("button", { name: "次へ ▶" }).click();
    }
    await page.getByRole("button", { name: "提出", exact: true }).click();
    await page.getByRole("button", { name: "提出する" }).click();
    await page.getByText(`${set.title}の結果`).waitFor();
    ok(await page.getByText(`正解 ${set.questions.length}／${set.questions.length}`).first().isVisible(), `${DATE}: ${set.setId} 採点（正答キーは変更なし）`);
    // 結果画面の解説を開く（折りたたみがあれば開く）
    // 「解説を開く」を1つずつ押し、すべての設問の解説を開く（押すたびに数え直す）
    for (let k = 0; k < 10 && await page.getByRole("button", { name: "解説を開く" }).count(); k++) {
      await page.getByRole("button", { name: "解説を開く" }).first().click(); await page.clock.runFor(10);
    }
    for (const t of await page.getByText(/▼ 解説を開く/).all()) { try { await t.click(); await page.clock.runFor(10); } catch (e) {} }
    const res = await page.locator("body").innerText();
    for (const w of rule.after) ok(res.includes(w), `${DATE}: ${set.setId} 提出後の解説で「${w}」を確認できる`);
    await page.screenshot({ path: `${OUT}/${DATE}_ipad_result_A_fixed.png`, fullPage: true });
    await ctx.close();
  }
  await browser.close();
  fs.writeFileSync(__dirname + `/out/check_guide_a_${process.argv.slice(2).join("_")}.log`, log.join("\n") + "\n");
  console.log(log.join("\n"));
})();
