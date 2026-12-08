# -*- coding: utf-8 -*-
"""2026-12-10 の「今日の学習」セット（科目A 2問・科目B 2問）を生成し、検算する。

依頼：project-management mailbox/FE/GPT_to_Claude/20261209_001_daily_20261210_authoring.md（v1.0）
基点：fe-quiz main 2a21bf945da6dc6a9cf142c565cca7e03ffcd335
方針：12/9 の結果を受けて難度を一段戻し、原因を切り分ける。

  A1 CPI の乗除を意味から選ぶ短い立式（数値小さめ）   D1210A01（類題：D1209A01）
  A2 CPI の数値計算とミリ秒換算（A1 と別の数値・題材） D1210A02（類題：D1209A01）
  B1 二分探索：提示した途中状態から終了まで（約2回）  D1210B01（類題：D1209B01）
  B2 配列更新と前回更新値の参照（2回目の直後）       D1210B02（類題：D1209B02）

検算は build_20261209.py と同じ方法（段階計算・誤答の再現・手で追った状態との照合）。
実行: python3 -I tools/daily/build_20261210.py （リポジトリのルートで）
"""
import os, sys, json
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_20261114 as lib  # noqa: E402
from build_20261114 import P, CODE, TABLE, check_question  # noqa: E402
from build_20261203 import place, finish, lab  # noqa: E402
from build_20261206 import sim_b2 as lower_bound_trace, B2_CODE as LB_CODE  # noqa: E402
from build_20261209 import from_state, ms, braces  # noqa: E402

ROOT = lib.ROOT
OUT_DIR = lib.OUT_DIR
log = lib.log
DATE = "2026-12-10"
B_ADVICE = "1問に5分かけても答えが決まらないときは、その時点で選べる答えを仮に選ぶか保留して、次の問題へ進む。最後に、未回答の問題を残さない。"


def common(qid, subject, field, cat, topic, skill, measures, sec, review_of):
    return {
        "id": qid, "version": 1, "subject": subject, "field": field, "cat": cat, "topic": topic,
        "skill": skill, "measures": measures, "difficulty": "標準", "expected_seconds": sec,
        "kind": "similar" if review_of else "new", "review_of": review_of, "related_to": None,
        "source_style": f"IPA本番形式準拠・オリジナル（{DATE} 新作）",
    }


# ------------------------------------------------------------------ A1 CPI の乗除を意味から選ぶ短い立式
def q_a1():
    n, cpi, rate = 6000, 4, 8000   # 命令、クロック／命令、クロック／秒
    exprs = [
        ("6,000 × 4 ÷ 8,000", Fraction(n * cpi, rate), "正解"),
        ("6,000 ÷ 4 ÷ 8,000", Fraction(n, cpi * rate), "CPI で割った（1命令に4クロックかかるのに、命令数を4で割った）"),
        ("8,000 ÷ (6,000 × 4)", Fraction(rate, n * cpi), "1秒当たりのクロック数を総クロック数で割った（割る向きが逆）"),
        ("6,000 ÷ 8,000", Fraction(n, rate), "CPI を使わず、命令数をそのままクロック数とした"),
    ]
    clocks = n * cpi
    t = Fraction(clocks, rate)
    log("A01: 総クロック数", clocks, "クロック／実行時間", t, "秒／各式の値", [str(v) for _, v, _ in exprs])
    assert t == exprs[0][1] == 3
    assert len({v for _, v, _ in exprs}) == 4
    items = place([(e[0], e[2]) for e in exprs], 2)
    q = common("D1210A01", "A", "テクノロジ", "コンピュータ構成（CPU の性能）", "小さな数値の命令数・CPI・1秒当たりのクロック数から、実行時間（秒）を求める式を、CPI の意味から選ぶ",
               "立式", "CPI の乗除：1命令に CPI クロックかかる → 命令数 × CPI ＝ 総クロック数（原因の切分け用。数値を小さくした）", 60, "D1209A01")
    q["body"] = [
        P("ある小型の制御装置の CPU は、1秒当たり8,000クロックで動作する。この CPU で、6,000個の命令からなる処理を実行する。この処理の平均 CPI は4（1命令の実行に平均4クロックかかる）である。"),
        P("この処理の実行時間（秒）を求める式として、適切なものはどれか。"),
    ]
    finish(q, items, lambda v: {"text": v})
    b, c, d = lab(q, "CPI で割った"), lab(q, "1秒当たりの"), lab(q, "CPI を使わず")
    q["explanation"] = (
        "CPI＝4は「1命令に4クロックかかる」という意味。命令が6,000個なら、かかるクロックは 6,000 × 4（命令 × クロック／命令＝クロック）。"
        "1秒に8,000クロック進むので、実行時間＝6,000 × 4 ÷ 8,000（クロック ÷ クロック／秒＝秒）。"
        f"{b}は4で割っていて、1命令に4クロックかかるのに総クロック数が命令数より少なくなってしまう。"
        f"{c}は割る向きが逆で、単位が「1／秒」になる。{d}は CPI を使っておらず、1命令が1クロックで終わるとしている。"
        "〔検算〕命令数×CPI で総クロック数を求めてから1秒当たりのクロック数で割った値と、正答の式の値が一致することを確認。4つの式の値は互いに異なる。"
    )
    q["explain"] = [TABLE(["段階", "式", "単位"], [
        ["総クロック数", "6,000 × 4", "クロック（命令 × クロック／命令）"],
        ["実行時間", "6,000 × 4 ÷ 8,000", "秒（クロック ÷ クロック／秒）"]], "CPI の意味から式を組み立てる")]
    return q


# ------------------------------------------------------------------ A2 CPI の数値計算とミリ秒換算
def q_a2():
    n, cpi, hz = 5 * 10 ** 7, Fraction(2), Fraction(25, 10) * 10 ** 9
    clocks = n * cpi
    sec = clocks / hz
    t_ms = sec * 1000
    log("A02: 総クロック数", clocks, "／秒", sec, "／ミリ秒", t_ms)
    assert t_ms == 40
    vals = [
        (t_ms, "正解"),
        (n / cpi / hz * 1000, "CPI で割った（掛けるべきところ）"),
        (sec, "秒で求めた値をそのままミリ秒とした（1,000倍していない）"),
        (n / hz * 1000, "CPI を使わず、命令数をそのままクロック数とした"),
    ]
    log("A02: 選択肢の値（ミリ秒）", [str(v) for v, _ in vals])
    assert len({v for v, _ in vals}) == 4
    items = place([(ms(v), why) for v, why in vals], 1)
    q = common("D1210A02", "A", "テクノロジ", "コンピュータ構成（CPU の性能）", "データ集計プログラムの命令数・平均 CPI・クロック周波数から、実行時間をミリ秒で求める",
               "計算", "CPU 性能の数値計算：命令数 → 総クロック数 → 秒 → ミリ秒（A1 と別の数値・題材）", 80, "D1209A01")
    q["body"] = [
        P("あるデータ集計プログラムを実行すると、5×10⁷ 個の命令が実行される。この CPU の平均 CPI は2で、クロック周波数は2.5GHzである。"),
        P("このプログラムの実行時間は何ミリ秒か。ここで、1GHz＝10⁹Hz（1秒当たり 10⁹ 回のクロック）、1秒＝1,000ミリ秒とし、命令の実行以外にかかる時間は考えないものとする。"),
    ]
    finish(q, items, lambda v: {"text": v})
    b, c, d = lab(q, "CPI で割った"), lab(q, "秒で求めた"), lab(q, "CPI を使わず")
    q["explanation"] = (
        "命令数 → 総クロック数 → 秒 → ミリ秒 の順に、単位を付けて求める。"
        "総クロック数＝5×10⁷（命令）× 2（クロック／命令）＝1×10⁸ クロック。"
        "2.5GHz は1秒当たり 2.5×10⁹ クロックなので、実行時間＝1×10⁸ ÷ (2.5×10⁹)＝0.04秒。"
        "0.04 × 1,000＝40ミリ秒。"
        f"{b}は CPI で割っている。{c}は0.04秒の数値をそのままミリ秒としていて、1,000倍していない。{d}は CPI を使っていない。"
        "〔検算〕分数（Fraction）で段階ごとに計算し、40ミリ秒を確認。誤答の3つは、CPI で割る・ミリ秒に直さない・CPI を使わない、の各計算を再現した値と一致することを確認。"
    )
    q["explain"] = [TABLE(["段階", "式", "値と単位"], [
        ["総クロック数", "5×10⁷ × 2", "1×10⁸ クロック"],
        ["実行時間（秒）", "1×10⁸ ÷ (2.5×10⁹)", "0.04 秒"],
        ["実行時間（ミリ秒）", "0.04 × 1,000", "40 ミリ秒"]], "命令数 → 総クロック数 → 秒 → ミリ秒")]
    return q


# ------------------------------------------------------------------ B1 二分探索：途中から終了まで（約2回）
B1_DATA = [3, 6, 6, 9, 12, 15, 18, 21]
B1_X = 15
B1_START = (6, 9)
HAND_B1 = [  # 回, 比較前 left, right, mid, a[mid], a[mid] < x, 比較後 left, right
    (1, 1, 9, 5, 12, True, 6, 9),
    (2, 6, 9, 7, 18, False, 6, 7),
    (3, 6, 7, 6, 15, False, 6, 6),
]


def q_b1():
    tr, ans = lower_bound_trace(B1_DATA, B1_X)
    log("B01: 追跡（呼出しから）", tr, "／戻り値", ans)
    assert tr == HAND_B1, "手で追った状態とシミュレーションが一致しない"
    assert ans == next(i for i, v in enumerate(B1_DATA, 1) if v >= B1_X) == 6
    k0 = [t for t in tr if (t[6], t[7]) == B1_START]
    assert len(k0) == 1, "提示する途中の状態を実際に通らない"
    ok = from_state(B1_DATA, B1_X, *B1_START)
    assert ok == (len(tr) - k0[0][0], ans) == (2, 6)
    le = from_state(B1_DATA, B1_X, *B1_START, mode="le")
    minus = from_state(B1_DATA, B1_X, *B1_START, mode="minus")
    count_all = (len(tr), ans)
    log("B01: (6, 9) から終了まで (回数, 戻り値)", ok, "／等しいときも left を進めた", le, "／right ← mid − 1", minus, "／呼出しからの回数を数えた", count_all)
    assert len({ok, le, minus, count_all}) == 4
    items = place([
        (ok, "正解"),
        (le, "a[mid] が x と等しいときも left ← mid ＋ 1 とした（x と等しい要素を飛び越した）"),
        (minus, "right ← mid − 1 とし、x 以上である a[mid] の位置を返り値の候補から外した"),
        (count_all, "提示した状態からでなく、呼出しからの繰返しの回数を数えた"),
    ], 3)
    q = common("D1210B01", "B", "アルゴリズムとプログラミング", "探索（二分探索）", "指定値以上の最初の位置を探す二分探索を、提示した途中の状態から終了まで進め、繰返しの回数と戻り値を求める",
               "追跡", "二分探索：提示した途中の状態を起点とする回数と戻り値（約2回）、終了条件 left ＝ right", 180, "D1209B01")
    q["body"] = [
        P("関数 lowerBound は、昇順に整列された整数型の配列 a から、値が x 以上である最初の要素の要素番号を返す。そのような要素がないときは、a の要素数 ＋ 1 を返す。ここで、配列の要素番号は1から始まる。"),
        P("まだ比較の対象となる要素番号の範囲は、left 以上 right 未満である。関数が最終的に返す位置は、left 以上 right 以下にある。÷ は整数の除算で、商の小数点以下を切り捨てる。while 文は、left ＜ right が成り立たなくなったときに終了する。"),
        P(f"a が {braces(B1_DATA)}、x が {B1_X} のときに lowerBound(a, x) を呼び出したところ、ある回の繰返しを終えた時点で left ＝ {B1_START[0]}、right ＝ {B1_START[1]} だった。この状態から関数が終了するまでに行われる while 文の繰返しの回数と、関数の戻り値の組合せとして、正しいものはどれか。"),
        P("〔プログラム〕"),
        CODE(LB_CODE),
    ]
    q["choice_header"] = ["繰返しの回数", "戻り値"]
    finish(q, items, lambda v: {"cols": [f"{v[0]}回", str(v[1])]})
    q["explanation"] = (
        "提示された状態から、1回ごとに比較前の left・right → mid → a[mid] → 比較 → 比較後の left・right を書き、left ＜ right が成り立たなくなったら終了する。回数は、提示された状態の後から数える。"
        "1回目：left ＝ 6、right ＝ 9。mid ＝ 7、a[7] ＝ 18。18 ＜ 15 は成り立たないので right ← 7。"
        "2回目：left ＝ 6、right ＝ 7。mid ＝ 6、a[6] ＝ 15。15 ＜ 15 は成り立たないので right ← 6。a[6] は x と等しく、返り値の候補として right に残る。"
        "left ＝ right ＝ 6 となり終了する。繰返しは2回、戻り値は6。"
        "〔検算〕疑似言語を Python で再現して呼出しからの各回を記録し、手で追った状態と一致することを確認。提示した left ＝ 6、right ＝ 9 が実際に通る状態であること、戻り値が「x 以上の最初の位置」と一致することを確認。誤答は、等しいときも left を進めた場合・right ← mid − 1 とした場合・呼出しから数えた場合を、それぞれ再現した計算から求めた。"
    )
    rows = []
    for t in tr[k0[0][0]:]:
        n_, a0, b0, m_, v_, lt_, a1, b1 = t
        rows.append([str(n_ - k0[0][0]), f"{a0}, {b0}", str(m_), str(v_), f"{v_} ＜ {B1_X} が成り立つ" if lt_ else f"{v_} ＜ {B1_X} が成り立たない",
                     f"left ← {m_} ＋ 1" if lt_ else f"right ← {m_}", f"{a1}, {b1}"])
    rows.append(["—", f"{tr[-1][6]}, {tr[-1][7]}", "—", "—", "left ＜ right が成り立たない", "終了", f"戻り値 {ans}"])
    q["explain"] = [TABLE(["提示した状態からの回", "比較前の left, right", "mid", "a[mid]", "比較の結果", "更新", "比較後の left, right"], rows,
                          "追跡表（left, right は、まだ比較の対象となる範囲 left 以上 right 未満を表す。返り値の候補は left 以上 right 以下）")]
    return q


# ------------------------------------------------------------------ B2 配列更新と前回更新値の参照（短縮版）
B2_DATA = [7, 6, 9, 2]
B2_CAP = 5
B2_K = 2
B2_CODE = (
    "○carryOver(整数型の配列: work, 整数型: cap)\n"
    "  整数型: i\n"
    "  for (i を 2 から work の要素数 まで 1 ずつ増やす)\n"
    "    if (work[i − 1] ＞ cap)\n"
    "      work[i] ← work[i] ＋ (work[i − 1] − cap)\n"
    "      work[i − 1] ← cap\n"
    "    endif\n"
    "  endfor"
)
HAND_B2 = [  # 回, i, 比べた work[i−1], 繰り越した量, 処理後の work
    (1, 2, 7, 2, [5, 8, 9, 2]),
    (2, 3, 8, 3, [5, 5, 12, 2]),
    (3, 4, 12, 7, [5, 5, 5, 9]),
]


def sim_b2(data, cap, original=False, forget_cap=False):
    W = [None] + list(data)
    O = list(W)
    tr = []
    for n, i in enumerate(range(2, len(data) + 1), 1):
        prev = O[i - 1] if original else W[i - 1]
        moved = 0
        if prev > cap:
            moved = prev - cap
            W[i] = W[i] + moved
            if not forget_cap:
                W[i - 1] = cap
        tr.append((n, i, prev, moved, W[1:]))
    return tr


def q_b2():
    tr = sim_b2(B2_DATA, B2_CAP)
    log("B02: 追跡", tr)
    assert tr == HAND_B2, "手で追った状態とシミュレーションが一致しない"
    log("B02: 手で追った1〜3回目の状態とシミュレーションが一致")
    ok, more = tr[B2_K - 1][4], tr[B2_K][4]
    orig = sim_b2(B2_DATA, B2_CAP, original=True)[B2_K - 1][4]
    forget = sim_b2(B2_DATA, B2_CAP, forget_cap=True)[B2_K - 1][4]
    less = tr[B2_K - 2][4]
    log("B02: 2回目の直後", ok, "／3回目", more, "／呼出し時の値と比べた", orig, "／work[i − 1] ← cap をしなかった", forget, "／（参考）1回目", less)
    assert len({json.dumps(v) for v in [ok, more, orig, forget]}) == 4
    assert orig != less, "呼出し時の値を使う誤りが、早く止めた誤りと同じ値になる"
    items = place([
        (ok, "正解"),
        (orig, "前の回で書き換えた work[i − 1] ではなく、呼出し時の値（6）と比べて繰り越した"),
        (more, "3回目の繰返しを終えた直後の状態を答えた（1回先まで進めた）"),
        (forget, "繰り越した後の work[i − 1] ← cap を行わず、前の日の値を残した"),
    ], 0)
    q = common("D1210B02", "B", "アルゴリズムとプログラミング", "配列の更新・条件分岐", "1日の上限を超えた作業量を翌日に繰り越す処理の、2回目を終えた直後の配列を求める",
               "追跡", "配列更新と前回更新値の参照（短縮版）：2回目の直後、1回で2つの要素を書き換える、比較・分岐・指定回", 160, "D1209B02")
    q["body"] = [
        P("配列 work には、1日目から順に、各日に予定した作業量が入っている。1日にこなせる作業量の上限は cap である。手続 carryOver は、2日目から順に、前の日の作業量が cap を超えていれば、超えた分を当日に繰り越し、前の日の作業量を cap にする。ここで、配列の要素番号は1から始まる。"),
        P(f"work が {braces(B2_DATA)}、cap が {B2_CAP} のときに carryOver(work, cap) を呼び出した。for 文の繰返しの処理を{B2_K}回終えた直後の work の中身はどれか。"),
        P("〔プログラム〕"),
        CODE(B2_CODE),
    ]
    finish(q, items, lambda v: {"text": braces(v)})
    q["explanation"] = (
        "1回ごとに、i・比べる work[i − 1]・繰り越した量・処理後の work を1行ずつ書き、2回目の行で止める。i は2から始まるので、2回目は i ＝ 3。work[i − 1] は、前の回で書き換えた後の値を使う。"
        "1回目（i ＝ 2）：work[1] ＝ 7 ＞ 5 なので、7 − 5 ＝ 2 を work[2] に足して 8、work[1] を5にする。{5, 8, 9, 2}。"
        "2回目（i ＝ 3）：work[2] は1回目で8に書き換わっている。8 ＞ 5 なので、3 を work[3] に足して 12、work[2] を5にする。{5, 5, 12, 2}。ここが答え。"
        "3回目は指定より先の処理で、答えには使わない。"
        "〔検算〕疑似言語を Python で再現して各回の状態を記録し、手で追った1〜3回目の状態と一致することを確認。誤答は、呼出し時の値と比べた場合・work[i − 1] ← cap をしなかった場合の2回目の直後と、3回目の直後の状態を、それぞれ再現したコードから求めた。"
    )
    q["explain"] = [TABLE(["回", "i", "比べた work[i − 1]", "繰り越した量", "処理後の work", "指定の回"],
                          [[str(n), str(i), str(p), str(m) if m else "なし", braces(v), "◀ 2回目の直後（答え）" if n == B2_K else ("指定より先" if n > B2_K else "")]
                           for n, i, p, m, v in tr], "追跡表（各行はその回の繰返しを終えた直後の状態）")]
    return q


def build():
    lib.LOG.clear()
    qa, qb = [q_a1(), q_a2()], [q_b1(), q_b2()]
    for q in qa + qb:
        check_question(q)
    log("正解の位置:", " ".join(f"{q['id']}={q['correct']}" for q in qa + qb), "／A想定合計", sum(q["expected_seconds"] for q in qa), "秒・B想定合計", sum(q["expected_seconds"] for q in qb), "秒")
    ymd = DATE.replace("-", "")
    return {
        "format": "fe-daily-plan-v1", "date": DATE, "planId": f"plan-{ymd}-v1", "examDate": "2026-12-26",
        "author": "GPTの作問依頼 v1.0（20261209_001）に沿ってClaudeが作問・検算",
        "goal": "12/9 より難度を一段戻し、CPI の掛け算・割り算、二分探索の回数と終了、配列の書換えのどこで迷うかを切り分ける。",
        "note": "科目Aと科目Bは別々のセットなので、別々の空き時間に受験できます。解説・復習の時間は受験時間に含みません。",
        "sets": [
            {"setId": f"daily-{ymd}-A01", "subject": "A", "title": "科目A 2問",
             "goal": "CPI の意味（1命令に何クロックか）から、掛けるか割るかを決める。",
             "advice": "式の各部分に単位を書き添える。最後に、答える単位（秒・ミリ秒）を確かめる。",
             "detail": "CPI の立式1問、CPI を使った実行時間の計算1問。",
             "limitSec": 180, "limitNote": "科目A本番の平均 90分÷60問＝1問90秒 × 2問", "questions": qa},
            {"setId": f"daily-{ymd}-B01", "subject": "B", "title": "科目B 2問",
             "goal": "回ごとに1行書いて、指定の回・終了の行で止める。",
             "advice": B_ADVICE,
             "detail": "二分探索を途中から終了まで追う1問、配列の書換えを2回分追う1問。",
             "limitSec": 600, "limitNote": "科目B本番の平均 100分÷20問＝1問300秒 × 2問", "questions": qb},
        ],
    }


def main():
    plan = build()
    path = os.path.join(ROOT, "src", "daily", "data", DATE + ".json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            assert json.load(f).get("planId") == plan["planId"], f"{path} に別の計画が登録済み（上書きしない）"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=1)
        f.write("\n")
    lib.DATE = DATE
    lib.write_manuscript(plan)
    with open(os.path.join(OUT_DIR, DATE.replace("-", "") + "_check.log"), "w", encoding="utf-8") as f:
        f.write("\n".join(lib.LOG) + "\n")
    print("\n".join(lib.LOG))


if __name__ == "__main__":
    main()
