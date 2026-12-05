# -*- coding: utf-8 -*-
"""2026-12-07 の「今日の学習」セット（科目A 2問・科目B 2問）を生成し、検算する。

指示書：project-management mailbox/FE/GPT_to_Claude/20261206_001_daily_20261207_authoring.md（v1.0）
基点：fe-quiz main f8134ae239c9d6d41550f58b9c79a8af61a96c18

  A1 秒→分の換算（別題材）            D1207A01（類題：D1206A01）
  A2 CPI から実行時間を求める立式       D1207A02（新規）
  B1 指定回（3回目）の直後、continue あり D1207B01（類題：D1206B01）
  B2 二分探索で途中から1回分だけ更新     D1207B02（類題：D1206B02）

検算は build_20261206.py と同じ方法（独立の計算・誤答の再現・手で追った状態との照合）。
実行: python3 -I tools/daily/build_20261207.py （リポジトリのルートで）
"""
import os, sys, json, random
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_20261114 as lib  # noqa: E402
from build_20261114 import P, CODE, TABLE, check_question  # noqa: E402
from build_20261203 import place, finish, lab  # noqa: E402
from build_20261206 import sim_b2 as lower_bound_trace, B2_CODE as LB_CODE  # noqa: E402

ROOT = lib.ROOT
OUT_DIR = lib.OUT_DIR
log = lib.log
DATE = "2026-12-07"


def common(qid, subject, field, cat, topic, skill, measures, sec, review_of):
    return {
        "id": qid, "version": 1, "subject": subject, "field": field, "cat": cat, "topic": topic,
        "skill": skill, "measures": measures, "difficulty": "標準", "expected_seconds": sec,
        "kind": "similar" if review_of else "new", "review_of": review_of, "related_to": None,
        "source_style": f"IPA本番形式準拠・オリジナル（{DATE} 新作）",
    }


# ------------------------------------------------------------------ A1 秒→分
def q_a1():
    exprs = [
        ("45,000 ÷ 25 ÷ 60", Fraction(45000, 25) / 60, "正解"),
        ("45,000 ÷ 25 × 60", Fraction(45000, 25) * 60, "秒を分に直すときに、60で割らずに掛けた（換算の向きが逆）"),
        ("45,000 ÷ 25", Fraction(45000, 25), "秒のままで、分に直していない"),
        ("45,000 ÷ 25 ÷ 3,600", Fraction(45000, 25) / 3600, "分でなく時間に直した（3,600で割った）"),
    ]
    sec = Fraction(45000, 25)
    log("A01: 秒で求めた時間", sec, "秒 →", sec / 60, "分／各式の値", [str(v) for _, v, _ in exprs])
    assert sec / 60 == exprs[0][1] == 30
    assert len({v for _, v, _ in exprs}) == 4
    rnd = random.Random(1207)
    for _ in range(500):
        n, r = rnd.randint(1, 500) * 60, rnd.choice([5, 8, 10, 20, 25, 40, 50, 100])
        ok = Fraction(n, r) / 60
        vals = [Fraction(n, r) / 60, Fraction(n, r) * 60, Fraction(n, r), Fraction(n, r) / 3600]
        assert vals[0] == ok and all(v != ok for v in vals[1:])
    log("A01: 数値を変えた500通りで、正答の式が秒→分の計算と一致し、誤答の式は一致しないことを確認")
    items = place([(e[0], e[2]) for e in exprs], 1)
    q = common("D1207A01", "A", "テクノロジ", "システムの性能（処理時間）", "毎秒の変換枚数から、画像の一括変換にかかる時間（分）を求める式を選ぶ",
               "立式", "〔W-A2〕秒→分の換算（D1206A01 の類題・別題材）。計算はさせない", 70, "D1206A01")
    q["body"] = [
        P("ある画像変換サーバは、1秒当たり25枚の画像を変換できる。変換の速さは一定とする。"),
        P("45,000枚の画像を変換するのにかかる時間（分）を求める式として、適切なものはどれか。"),
    ]
    finish(q, items, lambda v: {"text": v})
    b, c, d = lab(q, "秒を分に"), lab(q, "秒のまま"), lab(q, "分でなく")
    q["explanation"] = (
        "使う式：時間＝枚数÷1秒当たりの枚数。"
        "得られる単位：45,000 ÷ 25 は「枚 ÷ 枚／秒」なので「秒」。"
        "指定の単位：分にするには、1分＝60秒なので60で割る。よって 45,000 ÷ 25 ÷ 60（分）。"
        "秒から分のように大きい単位へ直すと、数値は小さくなる。"
        f"{b}は60を掛けていて、分に直したのに数値が大きくなっている。{c}は秒のまま。{d}は3,600で割っていて、時間に直している。"
        "〔検算〕枚数÷枚数／秒で秒を求めて60で割った値と、正答の式の値が一致することを確認。数値を変えた500通りでも、誤答の3つの式は正答と同じ値にならないことを確認。"
    )
    q["explain"] = [TABLE(["段階", "式", "単位"], [
        ["使う式", "枚数 ÷ 1秒当たりの枚数", "—"],
        ["得られる単位", "45,000 ÷ 25", "秒"],
        ["指定の単位", "45,000 ÷ 25 ÷ 60（1分＝60秒）", "分"]], "使う式 → 得られる単位 → 指定の単位")]
    return q


# ------------------------------------------------------------------ A2 CPI から実行時間
def q_a2():
    n_inst, cpi, hz = 6 * 10 ** 8, Fraction(5, 2), 2 * 10 ** 9
    exprs = [
        ("6×10⁸ × 2.5 ÷ (2×10⁹)", Fraction(n_inst) * cpi / hz, "正解"),
        ("6×10⁸ ÷ 2.5 ÷ (2×10⁹)", Fraction(n_inst) / cpi / hz, "CPI（1命令当たりのクロック数）で割った"),
        ("6×10⁸ × 2.5 × (2×10⁹)", Fraction(n_inst) * cpi * hz, "総クロック数に、1秒当たりのクロック数を掛けた（割るべきところ）"),
        ("6×10⁸ ÷ (2×10⁹)", Fraction(n_inst) / hz, "CPI を使わず、命令数をそのままクロック数とした"),
    ]
    clocks = n_inst * cpi          # 命令 × クロック／命令 ＝ クロック
    t = clocks / hz               # クロック ÷ クロック／秒 ＝ 秒
    log("A02: 総クロック数", clocks, "／実行時間", t, "秒／各式の値", [str(v) for _, v, _ in exprs])
    assert t == exprs[0][1] == Fraction(3, 4)
    assert len({v for _, v, _ in exprs}) == 4
    rnd = random.Random(12072)
    for _ in range(500):
        n, c, h = rnd.randint(1, 90) * 10 ** 7, Fraction(rnd.randint(11, 60), 10), rnd.randint(1, 40) * 10 ** 8
        ok = Fraction(n) * c / h
        vals = [Fraction(n) * c / h, Fraction(n) / c / h, Fraction(n) * c * h, Fraction(n) / h]
        assert vals[0] == ok and all(v != ok for v in vals[1:])
    log("A02: CPI ≠ 1 の数値500通りで、正答の式が段階ごとの計算と一致し、誤答の式は一致しないことを確認")
    items = place([(e[0], e[2]) for e in exprs], 3)
    q = common("D1207A02", "A", "テクノロジ", "コンピュータ構成（CPU の性能）", "命令数・平均 CPI・1秒当たりのクロック数から、プログラムの実行時間（秒）を求める式を選ぶ",
               "立式", "CPU 性能の立式：命令数 → 総クロック数 → 秒（接頭語の換算なし）。計算はさせない", 80, None)
    q["body"] = [
        P("あるプログラムを実行すると、6×10⁸ 個の命令が実行される。この CPU の平均 CPI（1命令の実行に必要な平均クロック数）は2.5で、クロックは1秒当たり 2×10⁹ 回である。"),
        P("このプログラムの実行時間（秒）を求める式として、適切なものはどれか。ここで、命令の実行以外にかかる時間は考えないものとする。"),
    ]
    finish(q, items, lambda v: {"text": v})
    b, c, d = lab(q, "CPI（"), lab(q, "総クロック数に"), lab(q, "CPI を使わず")
    q["explanation"] = (
        "命令数 → 総クロック数 → 秒 の順に、単位を付けて求める。"
        "総クロック数＝命令数 × CPI＝6×10⁸（命令）× 2.5（クロック／命令）で、単位は「クロック」。"
        "実行時間＝総クロック数 ÷ 1秒当たりのクロック数＝6×10⁸ × 2.5 ÷ (2×10⁹)（クロック ÷ クロック／秒）で、単位は「秒」。"
        f"{b}は CPI で割っていて、1命令に必要なクロック数が増えるほど時間が短くなってしまう。"
        f"{c}は1秒当たりのクロック数を掛けていて、単位が秒にならない。{d}は CPI を使っておらず、1命令が1クロックで終わるとしている。"
        "〔検算〕命令数×CPI で総クロック数を求め、1秒当たりのクロック数で割った値と、正答の式の値が一致することを確認。CPI が1でない数値500通りでも、誤答の3つの式は正答と同じ値にならないことを確認。"
    )
    q["explain"] = [TABLE(["段階", "式", "単位"], [
        ["命令数", "6×10⁸", "命令"],
        ["総クロック数", "6×10⁸ × 2.5", "クロック（命令 × クロック／命令）"],
        ["実行時間", "6×10⁸ × 2.5 ÷ (2×10⁹)", "秒（クロック ÷ クロック／秒）"]], "命令数 → 総クロック数 → 秒")]
    return q


# ------------------------------------------------------------------ B1 指定回（3回目）の直後
B1_DATA = [5, -2, 8, 3, -1, 6]
B1_K = 3
B1_CODE = (
    "○整数型: sumValid(整数型の配列: data)\n"
    "  整数型: i\n"
    "  整数型: total ← 0\n"
    "  整数型: cnt ← 0\n"
    "  for (i を 1 から data の要素数 まで 1 ずつ増やす)\n"
    "    if (data[i] ＜ 0)\n"
    "      continue\n"
    "    endif\n"
    "    total ← total ＋ data[i]\n"
    "    cnt ← cnt ＋ 1\n"
    "  endfor\n"
    "  return total"
)
HAND_B1 = [  # 回＝i, data[i], 飛ばしたか, total, cnt
    (1, 5, False, 5, 1),
    (2, -2, True, 5, 1),
    (3, 8, False, 13, 2),
    (4, 3, False, 16, 3),
    (5, -1, True, 16, 3),
    (6, 6, False, 22, 4),
]


def sim_b1(a, cnt_on_skip=False):
    total = cnt = 0
    tr = []
    for i, x in enumerate(a, 1):
        skip = x < 0
        if skip:
            if cnt_on_skip:
                cnt += 1
        else:
            total += x
            cnt += 1
        tr.append((i, x, skip, total, cnt))
    return tr


def q_b1():
    tr = sim_b1(B1_DATA)
    log("B01: 追跡", tr)
    assert tr == HAND_B1, "手で追った状態とシミュレーションが一致しない"
    log("B01: 手で追った1〜6回目の状態とシミュレーションが一致")
    st = lambda t: (t[3], t[4])
    ok, less, more = st(tr[B1_K - 1]), st(tr[B1_K - 2]), st(tr[B1_K])
    mis = st(sim_b1(B1_DATA, cnt_on_skip=True)[B1_K - 1])
    log("B01: 3回目の直後 (total, cnt)", ok, "／2回目", less, "／4回目", more, "／飛ばした回も cnt を増やした", mis)
    assert len({ok, less, more, mis}) == 4
    assert any(t[2] for t in tr[:B1_K - 1]), "指定回の前に飛ばす回がない"
    items = place([
        (ok, "正解"),
        (less, "2回目の繰返しを終えた直後の状態を答えた（早く止めた）"),
        (more, "4回目の繰返しを終えた直後の状態を答えた（1回先まで進めた）"),
        (mis, "continue で飛ばした回にも cnt を1増やした（飛ばす処理の範囲の取り違え）"),
    ], 2)
    q = common("D1207B01", "B", "アルゴリズムとプログラミング", "配列・繰返し（continue）", "負の値（欠測）を飛ばして測定値の合計と件数を数える処理の、3回目を終えた直後の変数の値を求める",
               "追跡", "〔W-B1〕指定した回（3回目）の直後で止めるトレース。指定回の前に continue で飛ばす回がある", 140, "D1206B01")
    q["body"] = [
        P("ある測定器の記録では、測定できなかった回の値を負の数で表す。関数 sumValid は、整数型の配列 data の要素のうち、0以上の値の合計を total に、その件数を cnt に求める。ここで、配列の要素番号は1から始まる。"),
        P("continue を実行すると、その回の残りの処理を飛ばす。for 文のループ変数は通常どおり更新され、終了条件を満たすまで次の回に進む。"),
        P(f"data が {{{', '.join(map(str, B1_DATA))}}} のときに sumValid(data) を呼び出した。for 文の繰返しの処理を{B1_K}回終えた直後の total と cnt の値の組合せとして、正しいものはどれか。"),
        P("〔プログラム〕"),
        CODE(B1_CODE),
    ]
    q["choice_header"] = ["total", "cnt"]
    finish(q, items, lambda v: {"cols": [str(v[0]), str(v[1])]})
    q["explanation"] = (
        "1回ごとに、data[i]・負の数か・処理・total・cnt を1行ずつ書く。continue で処理を飛ばした回も、繰返しの1回として数える。"
        "1回目は5を足して total ＝ 5、cnt ＝ 1。2回目は −2 が負の数なので continue し、total と cnt は変わらない。"
        "3回目は8を足して total ＝ 13、cnt ＝ 2。ここが答え。"
        "4回目以降は指定より先の状態で、答えには使わない。"
        "〔検算〕疑似言語を Python で再現して各回の状態を記録し、手で追った1〜6回目の状態と一致することを確認。誤答は、2回目・4回目の直後の状態と、飛ばした回にも cnt を増やした場合の3回目の直後の状態を、それぞれ再現したコードから求めた。"
    )
    q["explain"] = [TABLE(["回（i）", "data[i]", "負の数か", "処理", "処理後の total", "処理後の cnt", "指定の回"],
                          [[str(i), str(x), "はい" if s else "いいえ", "continue（残りを飛ばす）" if s else "total と cnt を更新", str(t), str(c),
                            "◀ 3回目の直後（答え）" if i == B1_K else ("指定より先" if i > B1_K else "")] for i, x, s, t, c in tr],
                          "追跡表（各行はその回の繰返しを終えた直後の状態。飛ばした回も1行として数える）")]
    return q


# ------------------------------------------------------------------ B2 二分探索で途中から1回分だけ更新
B2_DATA = [3, 5, 8, 10, 14, 17, 21, 25, 30, 34]
B2_X = 31
B2_START = (7, 11)
HAND_B2 = [  # 回, 比較前 left, right, mid, a[mid], a[mid] < x, 比較後 left, right
    (1, 1, 11, 6, 17, True, 7, 11),
    (2, 7, 11, 9, 30, True, 10, 11),
    (3, 10, 11, 10, 34, False, 10, 10),
]


def q_b2():
    tr, ans = lower_bound_trace(B2_DATA, B2_X)
    log("B02: 追跡（呼出しから）", tr, "／戻り値", ans)
    assert tr == HAND_B2, "手で追った状態とシミュレーションが一致しない"
    assert ans == next(i for i, v in enumerate(B2_DATA, 1) if v >= B2_X) == 10
    # 提示する途中の状態 (7, 11) が実際に通る状態であること
    k0 = [t for t in tr if (t[6], t[7]) == B2_START]
    assert len(k0) == 1
    step = tr[k0[0][0]]  # 次の1回
    n, l0, r0, mid, am, lt, l1, r1 = step
    assert (l0, r0) == B2_START and lt and l1 == mid + 1
    assert len({mid, am, l1}) == 3, "mid・a[mid]・更新後の left が別の数でない"
    ok = (l1, r1)
    nxt = (tr[n][6], tr[n][7])                 # 次の回まで進めた
    conf = (am + 1, r0)                        # a[mid] を添字と取り違えた（left ← a[mid] ＋ 1）
    plus = (mid, r0)                           # left ← mid（＋1 を忘れた）
    log("B02: (7, 11) からの1回：mid", mid, "a[mid]", am, "→", ok, "／次の回まで", nxt, "／a[mid] を添字と取り違え", conf, "／＋1 を忘れた", plus)
    assert len({ok, nxt, conf, plus}) == 4
    items = place([
        (ok, "正解"),
        (nxt, "次の回の繰返しまで進めた（1回先）"),
        (conf, "a[mid] の値を要素番号と取り違え、left ← a[mid] ＋ 1 とした"),
        (plus, "left ← mid とし、＋1 を忘れた（比較済みの mid を範囲に残した）"),
    ], 0)
    q = common("D1207B02", "B", "アルゴリズムとプログラミング", "探索（二分探索）", "指定値以上の最初の位置を探す二分探索で、途中の left・right から次の1回を終えた直後の組を求める",
               "追跡", "二分探索の1回分の更新：mid・a[mid]・更新後の left を区別する。比較対象は left 以上 right 未満、返り値の候補は left 以上 right 以下", 150, "D1206B02")
    q["body"] = [
        P("関数 lowerBound は、昇順に整列された整数型の配列 a から、値が x 以上である最初の要素の要素番号を返す。そのような要素がないときは、a の要素数 ＋ 1 を返す。ここで、配列の要素番号は1から始まる。"),
        P("まだ比較の対象となる要素番号の範囲は、left 以上 right 未満である。関数が最終的に返す位置は、left 以上 right 以下にある。while 文の1回の繰返しで a[mid] と x を1回比べ、比較の対象となる範囲を狭める。÷ は整数の除算で、商の小数点以下を切り捨てる。"),
        P(f"a が {{{', '.join(map(str, B2_DATA))}}}、x が {B2_X} のときに lowerBound(a, x) を呼び出したところ、ある回の繰返しを終えた時点で left ＝ {B2_START[0]}、right ＝ {B2_START[1]} だった。この状態から while 文の繰返しを1回行った直後の left と right の値の組合せとして、正しいものはどれか。"),
        P("〔プログラム〕"),
        CODE(LB_CODE),
    ]
    q["choice_header"] = ["left", "right"]
    finish(q, items, lambda v: {"cols": [str(v[0]), str(v[1])]})
    q["explanation"] = (
        "1回分を、比較前の left・right → mid → a[mid] → 比較 → 比較後の left・right の順に書く。mid は要素番号、a[mid] はその位置の値で、別のものとして扱う。"
        f"比較前は left ＝ {l0}、right ＝ {r0}。mid ＝ ({l0} ＋ {r0}) ÷ 2 ＝ {mid}（小数点以下切捨て）。a[{mid}] ＝ {am}。"
        f"{am} ＜ {B2_X} が成り立つので、要素番号 {mid} 以下には答えがない。left ← {mid} ＋ 1 ＝ {l1}。right は {r1} のまま。"
        f"1回を終えた直後は left ＝ {l1}、right ＝ {r1}。ここが答え。"
        "次の回の比較は、指定より先の処理で、答えには使わない。"
        "〔検算〕疑似言語を Python で再現して呼出しからの各回を記録し、手で追った1〜3回目と一致することを確認。提示した left ＝ 7、right ＝ 11 が実際に通る状態であること、mid・a[mid]・更新後の left が互いに異なることを確認。誤答は、次の回まで進めた組・left ← a[mid] ＋ 1 とした組・left ← mid とした組を、それぞれ再現した計算から求めた。"
    )
    rows = []
    for t in tr[k0[0][0]:]:
        n_, a0, b0, m_, v_, lt_, a1, b1 = t
        rows.append([f"{a0}, {b0}", str(m_), str(v_), f"{v_} ＜ {B2_X} が成り立つ" if lt_ else f"{v_} ＜ {B2_X} が成り立たない",
                     f"left ← {m_} ＋ 1" if lt_ else f"right ← {m_}", f"{a1}, {b1}", "◀ 指定の1回（答え）" if t == step else "指定より先"])
    q["explain"] = [TABLE(["比較前の left, right", "mid", "a[mid]", "比較の結果", "更新", "比較後の left, right", "指定の回"], rows,
                          "追跡表（left, right は、まだ比較の対象となる範囲 left 以上 right 未満を表す。返り値の候補は left 以上 right 以下）")]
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
        "author": "GPTの作問指示書 v1.0（20261206_001）に沿ってClaudeが作問・検算",
        "goal": "秒→分の換算、指定した回で止める読み方、二分探索の1回分の更新を、短い類題で確かめる。CPU 性能の立式を新たに練習する。",
        "note": "科目Aと科目Bは別々のセットなので、別々の空き時間に受験できます。解説・復習の時間は受験時間に含みません。",
        "sets": [
            {"setId": f"daily-{ymd}-A01", "subject": "A", "title": "科目A 2問",
             "goal": "式を、使う式 → 得られる単位 → 指定の単位 の順で確かめて選ぶ。",
             "advice": "式の各部分に単位を書き添える。割るか掛けるかは、単位が消えるかどうかで決める。",
             "detail": "秒→分の換算を含む立式1問、CPU の実行時間の立式1問。",
             "limitSec": 180, "limitNote": "科目A本番の平均 90分÷60問＝1問90秒 × 2問", "questions": qa},
            {"setId": f"daily-{ymd}-B01", "subject": "B", "title": "科目B 2問",
             "goal": "指定した回の行で止める。二分探索は mid と a[mid] を分けて1回分だけ書く。",
             "advice": "回ごとに1行書き、指定の回の行で止める。1問目に5分かけたら保留して2問目へ。",
             "detail": "continue を含む配列のトレース1問、二分探索の1回分の更新1問。",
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
