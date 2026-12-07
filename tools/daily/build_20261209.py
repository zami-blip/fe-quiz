# -*- coding: utf-8 -*-
"""2026-12-09 の「今日の学習」セット（科目A 2問・科目B 2問）を生成し、検算する。

依頼：project-management mailbox/FE/GPT_to_Claude/20261207_001_daily_20261209_authoring.md（v1.0）
基点：fe-quiz main 86fa24ea9ebf334ce5d011d735a2b16e7dbae4d2

  A1 CPU 性能：実行時間を ms まで計算         D1209A01（類題：D1208A01）
  A2 外部結合と集計（初見）                  D1209A02（類題：D1206A02）
  B1 二分探索：途中から終了まで（間隔反復）    D1209B01（類題：D1207B02）
  B2 配列更新と条件分岐の複合トレース（初見）  D1209B02（新規）

検算
  ・A1：段階ごとの計算（Fraction）と選択肢の値の一致。誤答は型ごとに再現。
  ・A2：sqlite3 で SQL を実行し、定義どおりの Python 集計と照合。誤答は SQL を書き換えて再現。
  ・B1・B2：疑似言語を Python で再現した記録と、手で追った各回の状態（HAND_*）の照合。誤答はコードを1か所変えて再現。
実行: python3 -I tools/daily/build_20261209.py （リポジトリのルートで）
"""
import os, sys, json, sqlite3
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_20261114 as lib  # noqa: E402
from build_20261114 import P, CODE, TABLE, check_question  # noqa: E402
from build_20261203 import place, finish, lab  # noqa: E402
from build_20261206 import sim_b2 as lower_bound_trace, B2_CODE as LB_CODE  # noqa: E402

ROOT = lib.ROOT
OUT_DIR = lib.OUT_DIR
log = lib.log
DATE = "2026-12-09"


def common(qid, subject, field, cat, topic, skill, measures, sec, review_of):
    return {
        "id": qid, "version": 1, "subject": subject, "field": field, "cat": cat, "topic": topic,
        "skill": skill, "measures": measures, "difficulty": "標準", "expected_seconds": sec,
        "kind": "similar" if review_of else "new", "review_of": review_of, "related_to": None,
        "source_style": f"IPA本番形式準拠・オリジナル（{DATE} 新作）",
    }


def braces(v):
    return "{" + ", ".join(map(str, v)) + "}"


def ms(v):
    s = str(float(v)).rstrip("0").rstrip(".") if v != int(v) else str(int(v))
    return f"{s} ミリ秒"


# ------------------------------------------------------------------ A1 CPU 性能：ms まで計算
def q_a1():
    n_inst, cpi, ghz = Fraction(12, 10) * 10 ** 8, Fraction(5, 2), 2
    hz = ghz * 10 ** 9
    clocks = n_inst * cpi                      # 命令 × クロック／命令
    sec = clocks / hz                          # クロック ÷ クロック／秒
    t_ms = sec * 1000                          # 秒 → ミリ秒
    log("A01: 総クロック数", clocks, "／秒", sec, "／ミリ秒", t_ms)
    assert t_ms == 150
    vals = [
        (t_ms, "正解"),
        (n_inst / cpi / hz * 1000, "CPI で割った（掛けるべきところ）"),
        (sec, "秒で求めた値をそのままミリ秒とした（1,000倍していない）"),
        (n_inst / hz * 1000, "CPI を使わず、命令数をそのままクロック数とした"),
    ]
    log("A01: 選択肢の値（ミリ秒）", [str(v) for v, _ in vals])
    assert len({v for v, _ in vals}) == 4
    items = place([(ms(v), why) for v, why in vals], 3)
    q = common("D1209A01", "A", "テクノロジ", "コンピュータ構成（CPU の性能）", "命令数・平均 CPI・クロック周波数から、プログラムの実行時間をミリ秒で求める",
               "計算", "CPU 性能：命令数 → 総クロック数 → 秒 → ミリ秒まで計算（D1208A01 の類題。立式から数値計算と単位の指定へ）", 80, "D1208A01")
    q["body"] = [
        P("あるプログラムを実行すると、1.2×10⁸ 個の命令が実行される。この CPU の平均 CPI（1命令の実行に必要な平均クロック数）は2.5で、クロック周波数は2GHzである。"),
        P("このプログラムの実行時間は何ミリ秒か。ここで、1GHz＝10⁹Hz（1秒当たり 10⁹ 回のクロック）とし、命令の実行以外にかかる時間は考えないものとする。"),
    ]
    finish(q, items, lambda v: {"text": v})
    b, c, d = lab(q, "CPI で割った"), lab(q, "秒で求めた"), lab(q, "CPI を使わず")
    q["explanation"] = (
        "命令数 → 総クロック数 → 秒 → ミリ秒 の順に、単位を付けて求める。"
        "総クロック数＝1.2×10⁸（命令）× 2.5（クロック／命令）＝3×10⁸ クロック。"
        "2GHz は1秒当たり 2×10⁹ クロックなので、実行時間＝3×10⁸ ÷ (2×10⁹)＝0.15秒。"
        "1秒＝1,000ミリ秒なので、0.15 × 1,000＝150ミリ秒。"
        f"{b}は CPI で割っている。{c}は0.15秒の数値をそのままミリ秒としていて、1,000倍していない。{d}は CPI を使っておらず、1命令が1クロックで終わるとしている。"
        "〔検算〕分数（Fraction）で段階ごとに計算し、150ミリ秒を確認。誤答の3つは、CPI で割る・ミリ秒に直さない・CPI を使わない、の各計算を再現した値と一致することを確認。"
    )
    q["explain"] = [TABLE(["段階", "式", "値と単位"], [
        ["総クロック数", "1.2×10⁸ × 2.5", "3×10⁸ クロック"],
        ["実行時間（秒）", "3×10⁸ ÷ (2×10⁹)", "0.15 秒"],
        ["実行時間（ミリ秒）", "0.15 × 1,000", "150 ミリ秒"]], "命令数 → 総クロック数 → 秒 → ミリ秒")]
    return q


# ------------------------------------------------------------------ A2 外部結合と集計
DEPTS = [("D1", "営業"), ("D2", "開発"), ("D3", "総務")]
EMPS = [(101, "D1"), (102, "D2"), (103, "D1"), (104, "D1"), (105, "D9")]
A2_SQL = ("SELECT 部署.部署名, COUNT(社員.社員番号)\n"
          "  FROM 部署 LEFT OUTER JOIN 社員\n"
          "    ON 部署.部署コード = 社員.部署コード\n"
          "  GROUP BY 部署.部署名")


def run(sql):
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE 部署 (部署コード TEXT PRIMARY KEY, 部署名 TEXT)")
    con.execute("CREATE TABLE 社員 (社員番号 INTEGER PRIMARY KEY, 部署コード TEXT)")
    con.executemany("INSERT INTO 部署 VALUES (?, ?)", DEPTS)
    con.executemany("INSERT INTO 社員 VALUES (?, ?)", EMPS)
    rows = con.execute(sql).fetchall()
    con.close()
    order = {n: i for i, (_, n) in enumerate(DEPTS)}
    return sorted(rows, key=lambda r: order.get(r[0], 99))


def show(rows):
    return "、".join(f"({'NULL' if a is None else a}, {b})" for a, b in rows)


def q_a2():
    base = "SELECT 部署.部署名, {c} FROM 部署 {j} 社員 ON 部署.部署コード = 社員.部署コード GROUP BY 部署.部署名"
    ok = run(base.format(c="COUNT(社員.社員番号)", j="LEFT OUTER JOIN"))
    star = run(base.format(c="COUNT(*)", j="LEFT OUTER JOIN"))
    inner = run(base.format(c="COUNT(社員.社員番号)", j="INNER JOIN"))
    full = run(base.format(c="COUNT(社員.社員番号)", j="FULL OUTER JOIN"))
    log("A02: sqlite3", sqlite3.sqlite_version, "／正", ok, "／COUNT(*)", star, "／INNER", inner, "／FULL", full)
    manual = [(name, sum(1 for _, c in EMPS if c == code)) for code, name in DEPTS]
    assert ok == manual == [("営業", 3), ("開発", 1), ("総務", 0)]
    assert len({show(x) for x in [ok, star, inner, full]}) == 4
    items = place([
        (show(ok), "正解"),
        (show(star), "COUNT(社員.社員番号) を COUNT(*) と同じに扱い、社員のいない総務の行（社員の列が NULL の1行）も1と数えた"),
        (show(inner), "内部結合と同じに扱い、社員のいない総務の行を残さなかった"),
        (show(full), "部署にない部署コード（D9）の社員の行も残した（完全外部結合の結果）"),
    ], 0)
    q = common("D1209A02", "A", "テクノロジ", "データベース（外部結合と集計）", "部署表と社員表の左外部結合を部署ごとに集計したときの、社員数の結果を選ぶ",
               "表とSQLの照合", "外部結合と集計：結合相手がない行が残ること、COUNT(列) が NULL を数えないこと（D1206A02 の類題に集計を加えた初見問題）", 95, "D1206A02")
    q["body"] = [
        P("次の表「部署」と表「社員」がある。"),
        TABLE(["部署コード", "部署名"], [list(d) for d in DEPTS], "部署"),
        TABLE(["社員番号", "部署コード"], [[str(e), c] for e, c in EMPS], "社員"),
        P("次の SQL 文を実行したときに得られる結果の行の組（部署名, 社員数）として、適切なものはどれか。ここで、行の並び順は問わない。COUNT(列名) は、その列の値が NULL でない行の数を返す。"),
        CODE(A2_SQL),
    ]
    finish(q, items, lambda v: {"text": v})
    s, i, f = lab(q, "COUNT(社員"), lab(q, "内部結合"), lab(q, "部署にない")
    q["explanation"] = (
        "まず左外部結合の結果を作り、次に部署名ごとに集計する。"
        "LEFT OUTER JOIN は左の表（部署）の行をすべて残す。営業（D1）には社員101・103・104の3行、開発（D2）には102の1行が結び付く。"
        "総務（D3）には一致する社員がないが、行は1行残り、社員の列は NULL になる。社員105の部署コード D9 は部署にないので、結果に現れない。"
        "COUNT(社員.社員番号) は NULL を数えないので、総務は0。結果は (営業, 3)、(開発, 1)、(総務, 0)。"
        f"{s}は総務を1としていて、NULL の行も数える COUNT(*) の結果。{i}は総務の行がなく、内部結合の結果。{f}は部署名が NULL の行があり、完全外部結合の結果。"
        "〔検算〕sqlite3 に同じ表を作って SQL 文を実行し、3行の結果を確認。部署ごとに社員を数える Python の処理とも一致。誤答の3つは、COUNT(*)・INNER JOIN・FULL OUTER JOIN に書き換えた SQL 文の実行結果と一致することを確認。"
    )
    q["explain"] = [TABLE(["部署（左の表）", "結合後の行", "COUNT(社員.社員番号)"],
                          [["営業（D1）", "社員 101、103、104 の3行", "3"],
                           ["開発（D2）", "社員 102 の1行", "1"],
                           ["総務（D3）", "社員の列が NULL の1行", "0（NULL は数えない）"],
                           ["（部署にない D9）", "社員 105 は結果に残らない", "—"]], "左外部結合のあとで部署ごとに集計")]
    return q


# ------------------------------------------------------------------ B1 二分探索：途中から終了まで
B1_DATA = [2, 5, 7, 7, 11, 13, 16, 20, 24]
B1_X = 7
B1_START = (1, 5)
HAND_B1 = [  # 回, 比較前 left, right, mid, a[mid], a[mid] < x, 比較後 left, right
    (1, 1, 10, 5, 11, False, 1, 5),
    (2, 1, 5, 3, 7, False, 1, 3),
    (3, 1, 3, 2, 5, True, 3, 3),
]


def from_state(a, x, l, r, mode="ok"):
    A = [None] + list(a)
    n = 0
    while l < r and n < 50:
        n += 1
        mid = (l + r) // 2
        go = A[mid] <= x if mode == "le" else A[mid] < x
        if go:
            l = mid + 1
        else:
            r = mid - 1 if mode == "minus" else mid
    return n, l


def q_b1():
    tr, ans = lower_bound_trace(B1_DATA, B1_X)
    log("B01: 追跡（呼出しから）", tr, "／戻り値", ans)
    assert tr == HAND_B1, "手で追った状態とシミュレーションが一致しない"
    assert ans == next(i for i, v in enumerate(B1_DATA, 1) if v >= B1_X) == 3
    k0 = [t for t in tr if (t[6], t[7]) == B1_START]
    assert len(k0) == 1, "提示する途中の状態を実際に通らない"
    rest = len(tr) - k0[0][0]
    ok = from_state(B1_DATA, B1_X, *B1_START)
    assert ok == (rest, ans) == (2, 3)
    le = from_state(B1_DATA, B1_X, *B1_START, mode="le")
    minus = from_state(B1_DATA, B1_X, *B1_START, mode="minus")
    count_all = (len(tr), ans)
    log("B01: (1, 5) から終了まで (回数, 戻り値)", ok, "／等しいときも left を進めた", le, "／right ← mid − 1", minus, "／呼出しからの回数を数えた", count_all)
    assert len({ok, le, minus, count_all}) == 4
    items = place([
        (ok, "正解"),
        (le, "a[mid] が x と等しいときも left ← mid ＋ 1 とした（等しい要素を飛び越した）"),
        (minus, "right ← mid − 1 とし、x 以上である a[mid] の位置を返り値の候補から外した"),
        (count_all, "提示した状態からでなく、呼出しからの繰返しの回数を数えた"),
    ], 2)
    q = common("D1209B01", "B", "アルゴリズムとプログラミング", "探索（二分探索）", "同じ値が並ぶ配列で、指定値以上の最初の位置を探す二分探索を、途中の状態から終了まで進める",
               "追跡", "二分探索の間隔反復：途中の状態から複数回の更新、終了条件（left ＝ right）、同じ値が並ぶときの最初の位置", 200, "D1207B02")
    q["body"] = [
        P("関数 lowerBound は、昇順に整列された整数型の配列 a から、値が x 以上である最初の要素の要素番号を返す。そのような要素がないときは、a の要素数 ＋ 1 を返す。ここで、配列の要素番号は1から始まる。"),
        P("まだ比較の対象となる要素番号の範囲は、left 以上 right 未満である。関数が最終的に返す位置は、left 以上 right 以下にある。÷ は整数の除算で、商の小数点以下を切り捨てる。"),
        P(f"a が {braces(B1_DATA)}、x が {B1_X} のときに lowerBound(a, x) を呼び出したところ、ある回の繰返しを終えた時点で left ＝ {B1_START[0]}、right ＝ {B1_START[1]} だった。この状態から関数が終了するまでに行われる while 文の繰返しの回数と、関数の戻り値の組合せとして、正しいものはどれか。"),
        P("〔プログラム〕"),
        CODE(LB_CODE),
    ]
    q["choice_header"] = ["繰返しの回数", "戻り値"]
    finish(q, items, lambda v: {"cols": [f"{v[0]}回", str(v[1])]})
    q["explanation"] = (
        "提示された状態から、1回ごとに比較前の left・right → mid → a[mid] → 比較 → 比較後の left・right を書き、left ＝ right になったら終了する。"
        "1回目：left ＝ 1、right ＝ 5。mid ＝ 3、a[3] ＝ 7。7 ＜ 7 は成り立たないので right ← 3。a[3] は x 以上なので、返り値の候補として right に残る。"
        "2回目：left ＝ 1、right ＝ 3。mid ＝ 2、a[2] ＝ 5。5 ＜ 7 なので left ← 3。"
        "left ＝ right ＝ 3 となり、while 文の条件 left ＜ right が成り立たないので終了する。繰返しは2回、戻り値は3。"
        "a[3] と a[4] はどちらも7だが、最初の位置の3が返る。"
        "〔検算〕疑似言語を Python で再現して呼出しからの各回を記録し、手で追った状態と一致することを確認。提示した left ＝ 1、right ＝ 5 が実際に通る状態であること、戻り値が「x 以上の最初の位置」と一致することを確認。誤答は、等しいときも left を進めた場合・right ← mid − 1 とした場合・呼出しから数えた場合を、それぞれ再現した計算から求めた。"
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


# ------------------------------------------------------------------ B2 配列更新と条件分岐の複合トレース
B2_DATA = [2, 7, 4, 9, 13, 6, 12]
B2_LIMIT = 3
B2_K = 4
B2_CODE = (
    "○smooth(整数型の配列: a, 整数型: limit)\n"
    "  整数型: i\n"
    "  for (i を 2 から a の要素数 まで 1 ずつ増やす)\n"
    "    if (a[i] ＜ a[i − 1])\n"
    "      a[i] ← a[i − 1]\n"
    "    elseif (a[i] − a[i − 1] ＞ limit)\n"
    "      a[i] ← a[i − 1] ＋ limit\n"
    "    endif\n"
    "  endfor"
)
HAND_B2 = [  # 回, i, 比べた値 (a[i], a[i−1]), 処理, 処理後の a
    (1, 2, (7, 2), "増分を制限", [2, 5, 4, 9, 13, 6, 12]),
    (2, 3, (4, 5), "前の値にそろえる", [2, 5, 5, 9, 13, 6, 12]),
    (3, 4, (9, 5), "増分を制限", [2, 5, 5, 8, 13, 6, 12]),
    (4, 5, (13, 8), "増分を制限", [2, 5, 5, 8, 11, 6, 12]),
    (5, 6, (6, 11), "前の値にそろえる", [2, 5, 5, 8, 11, 11, 12]),
    (6, 7, (12, 11), "変更なし", [2, 5, 5, 8, 11, 11, 12]),
]


def sim_b2(data, limit, original=False):
    A = [None] + list(data)
    O = list(A)
    tr = []
    for n, i in enumerate(range(2, len(data) + 1), 1):
        prev = O[i - 1] if original else A[i - 1]
        cur = A[i]
        if cur < prev:
            A[i] = prev; act = "前の値にそろえる"
        elif cur - prev > limit:
            A[i] = prev + limit; act = "増分を制限"
        else:
            act = "変更なし"
        tr.append((n, i, (cur, prev), act, A[1:]))
    return tr


def q_b2():
    tr = sim_b2(B2_DATA, B2_LIMIT)
    log("B02: 追跡", tr)
    assert tr == HAND_B2, "手で追った状態とシミュレーションが一致しない"
    log("B02: 手で追った1〜6回目の状態とシミュレーションが一致")
    ok, less, more = tr[B2_K - 1][4], tr[B2_K - 2][4], tr[B2_K][4]
    orig = sim_b2(B2_DATA, B2_LIMIT, original=True)[B2_K - 1][4]
    log("B02: 4回目の直後", ok, "／3回目", less, "／5回目", more, "／書き換える前の a[i − 1] と比べた", orig)
    assert len({json.dumps(v) for v in [ok, less, more, orig]}) == 4
    items = place([
        (ok, "正解"),
        (orig, "直前の回で書き換えた a[i − 1] ではなく、呼出し時の値と比べた"),
        (less, "3回目の繰返しを終えた直後の状態を答えた（早く止めた。i は2から始まるので4回目は i ＝ 5）"),
        (more, "5回目の繰返しを終えた直後の状態を答えた（1回先まで進めた）"),
    ], 1)
    q = common("D1209B02", "B", "アルゴリズムとプログラミング", "配列の更新・条件分岐", "センサー値の急な変化をならす処理で、配列を書き換えながら進む繰返しの、指定した回の直後の配列を求める",
               "追跡", "初見の複合トレース：配列の書換えと if・elseif の分岐、直前に書き換えた値の参照、指定時点（4回目・i は2から）", 240, None)
    q["body"] = [
        P("ある装置では、センサーの測定値を整数型の配列 a に記録している。手続 smooth は、記録の急な変化をならすために、a の2番目の要素から順に、1つ前の要素と比べて値を書き換える。値が1つ前より小さいときは1つ前と同じ値にし、1つ前からの増加が limit を超えるときは、増加を limit までにする。ここで、配列の要素番号は1から始まる。"),
        P(f"a が {braces(B2_DATA)}、limit が {B2_LIMIT} のときに smooth(a, limit) を呼び出した。for 文の繰返しの処理を{B2_K}回終えた直後の a の中身はどれか。"),
        P("〔プログラム〕"),
        CODE(B2_CODE),
    ]
    finish(q, items, lambda v: {"text": braces(v)})
    q["explanation"] = (
        "1回ごとに、i・比べる2つの値・どの分岐か・処理後の a を1行ずつ書き、4回目の行で止める。i は2から始まるので、4回目は i ＝ 5。比べる a[i − 1] は、直前の回で書き換えた後の値を使う。"
        "1回目（i ＝ 2）：7 − 2 ＝ 5 ＞ 3 なので a[2] ← 2 ＋ 3 ＝ 5。"
        "2回目（i ＝ 3）：4 ＜ 5 なので a[3] ← 5。"
        "3回目（i ＝ 4）：9 − 5 ＝ 4 ＞ 3 なので a[4] ← 5 ＋ 3 ＝ 8。"
        "4回目（i ＝ 5）：13 − 8 ＝ 5 ＞ 3 なので a[5] ← 8 ＋ 3 ＝ 11。4回目を終えた直後は {2, 5, 5, 8, 11, 6, 12}。ここが答え。"
        "5回目以降は指定より先の状態で、答えには使わない。"
        "〔検算〕疑似言語を Python で再現して各回の状態を記録し、手で追った1〜6回目の状態と一致することを確認。誤答は、3回目・5回目の直後の状態と、呼出し時の値と比べた場合の4回目の直後の状態を、それぞれ再現したコードから求めた。"
    )
    q["explain"] = [TABLE(["回", "i", "a[i] と a[i − 1]", "分岐", "処理後の a", "指定の回"],
                          [[str(n), str(i), f"{p[0]} と {p[1]}", a, braces(v), "◀ 4回目の直後（答え）" if n == B2_K else ("指定より先" if n > B2_K else "")]
                           for n, i, p, a, v in tr], "追跡表（各行はその回の繰返しを終えた直後の状態）")]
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
        "author": "GPTの作問依頼 v1.0（20261207_001）に沿ってClaudeが作問・検算",
        "goal": "短問で身に付けた手順を、数値計算まで進める問題と、初見の複合問題で使う。二分探索は日を空けて確かめる。",
        "note": "科目Aと科目Bは別々のセットなので、別々の空き時間に受験できます。解説・復習の時間は受験時間に含みません。",
        "sets": [
            {"setId": f"daily-{ymd}-A01", "subject": "A", "title": "科目A 2問",
             "goal": "単位を付けて計算を最後まで進める。外部結合のあとの集計で NULL の扱いを確かめる。",
             "advice": "答える単位を先に確かめる。SQL は結合の結果を作ってから集計する。",
             "detail": "CPU の実行時間の計算1問、外部結合と集計1問。",
             "limitSec": 180, "limitNote": "科目A本番の平均 90分÷60問＝1問90秒 × 2問", "questions": qa},
            {"setId": f"daily-{ymd}-B01", "subject": "B", "title": "科目B 2問",
             "goal": "二分探索を終了まで追う。初見の処理も、回ごとに1行書いて指定の回で止める。",
             "advice": "1問目に5分かけたら保留して2問目へ。",
             "detail": "二分探索を途中から終了まで追う1問、配列の書換えと分岐の複合トレース1問。",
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
