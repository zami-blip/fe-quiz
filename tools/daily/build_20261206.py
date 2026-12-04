# -*- coding: utf-8 -*-
"""2026-12-06 の「今日の学習」セット（科目A 2問・科目B 2問）を生成し、検算する。

指示書：project-management mailbox/FE/GPT_to_Claude/20261205_001_daily_next_set.md（v1.0）
        および 20261205_002_daily_continue_decision.md（B1 は continue を問題文で定義、B2 は半開区間）
基点：fe-quiz main 7bd8337c68e79a72b018ef155e579b0b5bdaa9f1

  A1 単位換算を含む立式（毎秒→分）        D1206A01（類題：D1205A02）
  A2 データベースの外部結合               D1206A02（類題：D1115A05）
  B1 continue を含む指定回のトレース       D1206B01（類題：D1205B01）
  B2 二分探索の境界更新（指定値以上の最初の位置） D1206B02（新規）

検算
  ・A1：件・秒で独立に求めた時間と式の値の一致。数値を変えた500通りで誤答の式が正答と同値にならないこと。
  ・A2：sqlite3 で同じ表を作り、正答の SQL と、誤答の型（内部結合・右外部結合・完全外部結合）を再現した SQL を実行して照合。
  ・B1・B2：疑似言語を Python で再現した記録と、手で追った各回の状態（HAND_*）の照合。誤答はコードを1か所変えて再現。
実行: python3 -I tools/daily/build_20261206.py （リポジトリのルートで）
"""
import os, sys, json, random, sqlite3
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_20261114 as lib  # noqa: E402
from build_20261114 import P, CODE, TABLE, check_question  # noqa: E402
from build_20261203 import place, finish, lab  # noqa: E402

ROOT = lib.ROOT
OUT_DIR = lib.OUT_DIR
log = lib.log
DATE = "2026-12-06"


def common(qid, subject, field, cat, topic, skill, measures, sec, review_of):
    return {
        "id": qid, "version": 1, "subject": subject, "field": field, "cat": cat, "topic": topic,
        "skill": skill, "measures": measures, "difficulty": "標準", "expected_seconds": sec,
        "kind": "similar" if review_of else "new", "review_of": review_of, "related_to": None,
        "source_style": f"IPA本番形式準拠・オリジナル（{DATE} 新作）",
    }


# ------------------------------------------------------------------ A1 単位換算を含む立式（毎秒→分）
def q_a1():
    exprs = [
        ("96,000 ÷ 40 ÷ 60", Fraction(96000, 40) / 60, "正解"),
        ("96,000 ÷ 40 × 60", Fraction(96000, 40) * 60, "秒を分に直すときに、60で割らずに掛けた（換算の向きが逆）"),
        ("96,000 ÷ 40", Fraction(96000, 40), "秒のままで、分に直していない"),
        ("96,000 ÷ 40 ÷ 3,600", Fraction(96000, 40) / 3600, "分でなく時間に直した（3,600で割った）"),
    ]
    sec = Fraction(96000, 40)          # 件 ÷ 件/秒 ＝ 秒
    minutes = sec / 60
    log("A01: 秒で求めた時間", sec, "秒 →", minutes, "分／各式の値", [str(v) for _, v, _ in exprs])
    assert minutes == exprs[0][1] == 40
    assert len({v for _, v, _ in exprs}) == 4
    rnd = random.Random(1206)
    for _ in range(500):
        n, r = rnd.randint(1, 500) * 60, rnd.choice([5, 8, 10, 20, 25, 40, 50, 100])
        ok = Fraction(n, r) / 60
        vals = [Fraction(n, r) / 60, Fraction(n, r) * 60, Fraction(n, r), Fraction(n, r) / 3600]
        assert vals[0] == ok and all(v != ok for v in vals[1:])
    log("A01: 数値を変えた500通りで、正答の式が秒→分の計算と一致し、誤答の式は一致しないことを確認")
    items = place([(e[0], e[2]) for e in exprs], 0)
    q = common("D1206A01", "A", "テクノロジ", "システムの性能（処理時間）", "毎秒の処理件数から、一括処理にかかる時間（分）を求める式を選ぶ",
               "立式", "〔W-A2〕単位換算を含む立式（毎秒→分。前回の毎分→秒と向きが逆）。計算はさせない", 70, "D1205A02")
    q["body"] = [
        P("ある受注システムでは、夜間の一括処理で、1秒当たり40件の受注データを処理できる。処理の速さは一定とする。"),
        P("96,000件の受注データを処理するのにかかる時間（分）を求める式として、適切なものはどれか。"),
    ]
    finish(q, items, lambda v: {"text": v})
    b, c, d = lab(q, "秒を分に"), lab(q, "秒のまま"), lab(q, "分でなく")
    q["explanation"] = (
        "時間＝件数÷1秒当たりの件数 で、まず秒を求める。96,000 ÷ 40 は「秒」。"
        "1分＝60秒なので、秒を分にするには60で割り、96,000 ÷ 40 ÷ 60（分）。"
        "小さい単位（秒）から大きい単位（分）に直すと、数値は小さくなる。"
        f"{b}は60を掛けていて、分に直したのに数値が大きくなっている。{c}は秒のまま。{d}は3,600で割っていて、時間に直している。"
        "〔検算〕件数÷件数／秒で秒を求め、それを60で割った値と、正答の式の値が一致することを確認。数値を変えた500通りでも、誤答の3つの式は正答と同じ値にならないことを確認。"
    )
    q["explain"] = [TABLE(["手順", "内容", "単位"], [
        ["1", "96,000 ÷ 40（件 ÷ 件／秒）", "秒"],
        ["2", "÷ 60（1分＝60秒）", "分"]], "式の組み立て")]
    return q


# ------------------------------------------------------------------ A2 外部結合
GOODS = [("P1", "ノート"), ("P2", "ペン"), ("P3", "定規")]
ORDERS = [(101, "P1"), (102, "P3"), (103, "P1"), (104, "P5")]
SQL_LEFT = ("SELECT 商品.商品名, 注文.注文番号\n"
            "  FROM 商品 LEFT OUTER JOIN 注文\n"
            "    ON 商品.商品コード = 注文.商品コード")


def run_sql(join):
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE 商品 (商品コード TEXT PRIMARY KEY, 商品名 TEXT)")
    con.execute("CREATE TABLE 注文 (注文番号 INTEGER PRIMARY KEY, 商品コード TEXT)")
    con.executemany("INSERT INTO 商品 VALUES (?, ?)", GOODS)
    con.executemany("INSERT INTO 注文 VALUES (?, ?)", ORDERS)
    rows = con.execute(f"SELECT 商品.商品名, 注文.注文番号 FROM 商品 {join} 注文 ON 商品.商品コード = 注文.商品コード").fetchall()
    con.close()
    return rows


def norm(rows):
    order = {n: i for i, (_, n) in enumerate(GOODS)}
    return sorted(rows, key=lambda r: (order.get(r[0], 99), r[1] if r[1] is not None else 9999))


def show(rows):
    return "、".join(f"({'NULL' if a is None else a}, {'NULL' if b is None else b})" for a, b in rows)


def q_a2():
    left, inner = norm(run_sql("LEFT OUTER JOIN")), norm(run_sql("INNER JOIN"))
    right, full = norm(run_sql("RIGHT OUTER JOIN")), norm(run_sql("FULL OUTER JOIN"))
    log("A02: sqlite3", sqlite3.sqlite_version, "／LEFT", left, "／INNER", inner, "／RIGHT", right, "／FULL", full)
    # 独立の計算（Python で左外部結合を定義どおりに求める）
    manual = []
    for code, name in GOODS:
        hit = [o for o, c in ORDERS if c == code]
        manual += [(name, o) for o in hit] or [(name, None)]
    assert norm(manual) == left == [("ノート", 101), ("ノート", 103), ("ペン", None), ("定規", 102)]
    assert len({show(x) for x in [left, inner, right, full]}) == 4
    items = place([
        (show(left), "正解"),
        (show(inner), "内部結合と同じに扱い、結合相手のない商品（ペン）の行を残さなかった"),
        (show(right), "左右を逆にし、注文の行をすべて残した（右外部結合の結果）"),
        (show(full), "両方の表の行をすべて残した（完全外部結合の結果）"),
    ], 2)
    q = common("D1206A02", "A", "テクノロジ", "データベース（外部結合）", "商品表と注文表の左外部結合で、残る行と NULL になる列を選ぶ",
               "表とSQLの照合", "外部結合：結合相手がない行が残るか、どの列が NULL になるか（集計・WHERE なし）", 80, "D1115A05")
    q["body"] = [
        P("次の表「商品」と表「注文」がある。"),
        TABLE(["商品コード", "商品名"], [list(g) for g in GOODS], "商品"),
        TABLE(["注文番号", "商品コード"], [[str(o), c] for o, c in ORDERS], "注文"),
        P("次の SQL 文を実行したときに得られる結果の行の組（商品名, 注文番号）として、適切なものはどれか。ここで、行の並び順は問わない。NULL は値がないことを表す。"),
        CODE(SQL_LEFT),
    ]
    finish(q, items, lambda v: {"text": v})
    i, r, f = lab(q, "内部結合"), lab(q, "左右を逆"), lab(q, "両方の表")
    q["explanation"] = (
        "LEFT OUTER JOIN は、FROM 句で左に書いた表（商品）の行をすべて残す。"
        "商品の各行に、商品コードが一致する注文の行を結び付ける。ノート（P1）には注文101と103の2行が結び付くので2行になる。"
        "定規（P3）には注文102が結び付く。ペン（P2）には一致する注文がないが、行は残り、注文番号は NULL になる。"
        "注文104の商品コード P5 は商品にないので、左外部結合の結果には現れない。結果は4行。"
        f"{i}はペンの行がなく、内部結合の結果。{r}は注文の行をすべて残していて、右外部結合の結果。{f}は両方の表の行をすべて残していて、完全外部結合の結果。"
        "〔検算〕sqlite3 に同じ表を作って SQL 文を実行し、4行の結果を確認。定義どおりに左外部結合を求める Python の処理でも同じ4行になることを確認。誤答の3つは、INNER JOIN・RIGHT OUTER JOIN・FULL OUTER JOIN に書き換えた SQL 文の実行結果と一致することを確認。"
    )
    q["explain"] = [TABLE(["商品（左の表）", "一致する注文", "結果の行"],
                          [["ノート（P1）", "101、103", "(ノート, 101)、(ノート, 103)"],
                           ["ペン（P2）", "なし", "(ペン, NULL)"],
                           ["定規（P3）", "102", "(定規, 102)"],
                           ["（商品にない P5）", "104", "残らない"]], "左外部結合の結び付け")]
    return q


# ------------------------------------------------------------------ B1 continue を含む指定回のトレース
B1_DATA = [4, 6, 5, 9, 7, 2, 3]
B1_K = 5
B1_CODE = (
    "○整数型: sumOthers(整数型の配列: a)\n"
    "  整数型: i\n"
    "  整数型: total ← 0\n"
    "  整数型: cnt ← 0\n"
    "  for (i を 1 から a の要素数 まで 1 ずつ増やす)\n"
    "    if (a[i] mod 3 ＝ 0)\n"
    "      continue\n"
    "    endif\n"
    "    total ← total ＋ a[i]\n"
    "    cnt ← cnt ＋ 1\n"
    "  endfor\n"
    "  return total"
)
# 手で追った各回の終了直後の状態（回＝i, a[i], 飛ばしたか, total, cnt）
HAND_B1 = [
    (1, 4, False, 4, 1),
    (2, 6, True, 4, 1),
    (3, 5, False, 9, 2),
    (4, 9, True, 9, 2),
    (5, 7, False, 16, 3),
    (6, 2, False, 18, 4),
    (7, 3, True, 18, 4),
]


def sim_b1(a, cnt_on_skip=False):
    total = cnt = 0
    tr = []
    for i in range(1, len(a) + 1):
        x = a[i - 1]
        skip = x % 3 == 0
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
    log("B01: 手で追った1〜7回目の状態とシミュレーションが一致")
    st = lambda t: (t[3], t[4])
    ok, less, more = st(tr[B1_K - 1]), st(tr[B1_K - 2]), st(tr[B1_K])
    mis = st(sim_b1(B1_DATA, cnt_on_skip=True)[B1_K - 1])
    log("B01: 5回目の直後 (total, cnt)", ok, "／4回目", less, "／6回目", more, "／飛ばした回も cnt を増やした", mis)
    assert len({v for v in [ok, less, more, mis]}) == 4
    items = place([
        (ok, "正解"),
        (less, "4回目の繰返しを終えた直後の状態を答えた（早く止めた）"),
        (mis, "continue で飛ばした回にも cnt を1増やした（飛ばす処理の範囲の取り違え）"),
        (more, "6回目の繰返しを終えた直後の状態を答えた（1回先まで進めた）"),
    ], 3)
    q = common("D1206B01", "B", "アルゴリズムとプログラミング", "配列・繰返し（continue）", "3の倍数を飛ばして合計と個数を数える処理の、指定した回を終えた直後の変数の値を求める",
               "追跡", "〔W-B1〕指定した回の直後で止めるトレース。continue で処理を飛ばした回も1回と数える", 150, "D1205B01")
    q["body"] = [
        P("関数 sumOthers は、整数型の配列 a の要素のうち、3の倍数でない値の合計を total に、その個数を cnt に求める。ここで、配列の要素番号は1から始まる。x mod y は、x を y で割った余りを表す。"),
        P("continue を実行すると、その回の残りの処理を飛ばす。for 文のループ変数は通常どおり更新され、終了条件を満たすまで次の回に進む。"),
        P(f"a が {{{', '.join(map(str, B1_DATA))}}} のときに sumOthers(a) を呼び出した。for 文の繰返しの処理を{B1_K}回終えた直後の total と cnt の値の組合せとして、正しいものはどれか。"),
        P("〔プログラム〕"),
        CODE(B1_CODE),
    ]
    q["choice_header"] = ["total", "cnt"]
    finish(q, items, lambda v: {"cols": [str(v[0]), str(v[1])]})
    q["explanation"] = (
        "1回ごとに、a[i]・3の倍数か・処理・total・cnt を1行ずつ書く。continue で処理を飛ばした回も、繰返しの1回として数える。"
        "1回目は4を足して total ＝ 4、cnt ＝ 1。2回目は6が3の倍数なので continue し、total と cnt は変わらない。"
        "3回目は5を足して total ＝ 9、cnt ＝ 2。4回目は9が3の倍数なので continue。"
        "5回目は7を足して total ＝ 16、cnt ＝ 3。ここが答え。"
        "6回目以降は指定より先の状態で、答えには使わない。"
        "〔検算〕疑似言語を Python で再現して各回の状態を記録し、手で追った1〜7回目の状態と一致することを確認。誤答は、4回目・6回目の直後の状態と、飛ばした回にも cnt を増やした場合の5回目の直後の状態を、それぞれ再現したコードから求めた。"
    )
    q["explain"] = [TABLE(["回（i）", "a[i]", "3の倍数か", "処理", "処理後の total", "処理後の cnt", "指定の回"],
                          [[str(i), str(x), "はい" if s else "いいえ", "continue（残りを飛ばす）" if s else "total と cnt を更新", str(t), str(c),
                            "◀ 5回目の直後（答え）" if i == B1_K else ("指定より先" if i > B1_K else "")] for i, x, s, t, c in tr],
                          "追跡表（各行はその回の繰返しを終えた直後の状態。飛ばした回も1行として数える）")]
    return q


# ------------------------------------------------------------------ B2 二分探索の境界更新
B2_DATA = [2, 4, 4, 7, 9, 9, 12, 15]
B2_X = 9
B2_K = 2
B2_CODE = (
    "○整数型: lowerBound(整数型の配列: a, 整数型: x)\n"
    "  整数型: left ← 1\n"
    "  整数型: right ← a の要素数 ＋ 1\n"
    "  整数型: mid\n"
    "  while (left ＜ right)\n"
    "    mid ← (left ＋ right) ÷ 2\n"
    "    if (a[mid] ＜ x)\n"
    "      left ← mid ＋ 1\n"
    "    else\n"
    "      right ← mid\n"
    "    endif\n"
    "  endwhile\n"
    "  return left"
)
# 手で追った各回（回, 比較前の left, right, mid, a[mid], a[mid] < x, 比較後の left, right）
HAND_B2 = [
    (1, 1, 9, 5, 9, False, 1, 5),
    (2, 1, 5, 3, 4, True, 4, 5),
    (3, 4, 5, 4, 7, True, 5, 5),
]


def sim_b2(a, x, mode="ok"):
    """mode: ok／le（等しいときも left を進める）／minus（right ← mid − 1）"""
    A = [None] + list(a)
    left, right, tr, n = 1, len(a) + 1, [], 0
    while left < right:
        n += 1
        mid = (left + right) // 2
        go_right = A[mid] <= x if mode == "le" else A[mid] < x
        l0, r0 = left, right
        if go_right:
            left = mid + 1
        else:
            right = mid - 1 if mode == "minus" else mid
        tr.append((n, l0, r0, mid, A[mid], A[mid] < x, left, right))
        if n > 20:
            break
    return tr, left


def q_b2():
    tr, ans = sim_b2(B2_DATA, B2_X)
    log("B02: 追跡", tr, "／戻り値", ans)
    assert tr == HAND_B2, "手で追った状態とシミュレーションが一致しない"
    # 戻り値が「x 以上の最初の位置」であること（定義どおりの線形探索と照合）
    assert ans == next(i for i, v in enumerate(B2_DATA, 1) if v >= B2_X) == 5
    for x in range(0, 17):  # どの x でも定義と一致
        assert sim_b2(B2_DATA, x)[1] == next((i for i, v in enumerate(B2_DATA, 1) if v >= x), len(B2_DATA) + 1)
    log("B02: 手で追った1〜3回目の状態とシミュレーションが一致。x ＝ 0〜16 で戻り値が「x 以上の最初の位置」と一致")
    st = lambda t: (t[6], t[7])
    ok, more = st(tr[B2_K - 1]), st(tr[B2_K])
    le = st(sim_b2(B2_DATA, B2_X, "le")[0][B2_K - 1])
    minus = st(sim_b2(B2_DATA, B2_X, "minus")[0][B2_K - 1])
    log("B02: 2回目の比較後 (left, right)", ok, "／3回目", more, "／等しいときも left を進めた", le, "／right ← mid − 1 とした", minus)
    assert len({v for v in [ok, more, le, minus]}) == 4
    items = place([
        (ok, "正解"),
        (le, "a[mid] が x と等しいときも left ← mid ＋ 1 とし、中央の位置を候補から外した"),
        (minus, "right ← mid − 1 とし、中央の位置を候補から外した（閉区間の書き方と混同）"),
        (more, "3回目の比較後の範囲を答えた（1回先まで進めた）"),
    ], 1)
    q = common("D1206B02", "B", "アルゴリズムとプログラミング", "探索（二分探索）", "昇順の配列で指定値以上の最初の位置を探す二分探索の、2回目の比較後の探索範囲を求める",
               "追跡", "二分探索の境界更新：比較対象は left 以上 right 未満、返り値の候補は left 以上 right 以下。等しいときに中央を候補に残すか、整数除算", 180, None)
    q["body"] = [
        P("関数 lowerBound は、昇順に整列された整数型の配列 a から、値が x 以上である最初の要素の要素番号を返す。そのような要素がないときは、a の要素数 ＋ 1 を返す。ここで、配列の要素番号は1から始まる。"),
        P("まだ比較の対象となる要素番号の範囲は、left 以上 right 未満である。関数が最終的に返す位置は、left 以上 right 以下にある。while 文の1回の繰返しで a[mid] と x を1回比べ、比較の対象となる範囲を狭める。÷ は整数の除算で、商の小数点以下を切り捨てる。"),
        P(f"a が {{{', '.join(map(str, B2_DATA))}}}、x が {B2_X} のときに lowerBound(a, x) を呼び出した。while 文の繰返しの処理を{B2_K}回終えた直後の left と right の値の組合せとして、正しいものはどれか。"),
        P("〔プログラム〕"),
        CODE(B2_CODE),
    ]
    q["choice_header"] = ["left", "right"]
    finish(q, items, lambda v: {"cols": [str(v[0]), str(v[1])]})
    q["explanation"] = (
        "1回ごとに、比較前の範囲・mid・a[mid]・比較の結果・比較後の範囲を1行ずつ書く。ここでの「範囲」は、まだ比較の対象となる要素番号の範囲（left 以上 right 未満）を指す。"
        "始めは left ＝ 1、right ＝ 9 で、比較の対象は要素番号1〜8。関数が返す位置の候補は1〜9（9は該当なしを表す）。"
        "1回目は mid ＝ (1 ＋ 9) ÷ 2 ＝ 5、a[5] ＝ 9。9 ＜ 9 は成り立たないので right ← 5。a[5] は x 以上なので、条件を満たす位置として right に記録する。以後の比較の対象は、その位置より左（left 以上 right 未満）になる。left ＝ 1、right ＝ 5。"
        "2回目は mid ＝ (1 ＋ 5) ÷ 2 ＝ 3、a[3] ＝ 4。4 ＜ 9 なので left ← 4。left ＝ 4、right ＝ 5。ここが答え。"
        "a[mid] が x と等しいときに left を進めると、x と等しい最初の要素を飛び越してしまう。right ← mid − 1 とすると、x 以上である a[mid] の位置を返り値の候補から外してしまう。"
        "〔検算〕疑似言語を Python で再現して各回の範囲を記録し、手で追った1〜3回目と一致することを確認。x を0〜16に変えても、戻り値が「x 以上の最初の位置」と一致することを確認。誤答は、等しいときも left を進めた場合・right ← mid − 1 とした場合の2回目の比較後と、3回目の比較後の範囲を、それぞれ再現したコードから求めた。"
    )
    q["explain"] = [TABLE(["回", "比較前の left, right", "mid", "a[mid]", "a[mid] ＜ 9", "更新", "比較後の left, right", "指定の回"],
                          [[str(n), f"{l0}, {r0}", str(m), str(v), "成り立つ" if lt else "成り立たない", f"left ← {m} ＋ 1" if lt else f"right ← {m}",
                            f"{l1}, {r1}", "◀ 2回目の比較後（答え）" if n == B2_K else ("指定より先" if n > B2_K else "")]
                           for n, l0, r0, m, v, lt, l1, r1 in tr],
                          "追跡表（「比較前」「比較後」の left, right は、まだ比較の対象となる範囲 left 以上 right 未満を表す。返り値の候補は left 以上 right 以下。始めは left ＝ 1、right ＝ 9）")]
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
        "author": "GPTの作問指示書 v1.0（20261205_001）に沿ってClaudeが作問・検算",
        "goal": "単位換算と指定した回で止める読み方を続けて確かめ、新たに外部結合と二分探索の範囲の更新を練習する。",
        "note": "科目Aと科目Bは別々のセットなので、別々の空き時間に受験できます。解説・復習の時間は受験時間に含みません。",
        "sets": [
            {"setId": f"daily-{ymd}-A01", "subject": "A", "title": "科目A 2問",
             "goal": "単位をそろえて式を選ぶ。外部結合で残る行と NULL を確かめる。",
             "advice": "式は単位を書き添えて選ぶ。SQL は FROM 句の左右と結合の種類を先に確かめる。",
             "detail": "単位換算を含む立式1問、外部結合1問。",
             "limitSec": 180, "limitNote": "科目A本番の平均 90分÷60問＝1問90秒 × 2問", "questions": qa},
            {"setId": f"daily-{ymd}-B01", "subject": "B", "title": "科目B 2問",
             "goal": "指定した回の行で止める。二分探索は1回ごとの範囲を書いて追う。",
             "advice": "回ごとに1行書き、指定の回の行で止める。1問目に5分かけたら保留して2問目へ。",
             "detail": "continue を含む配列のトレース1問、二分探索の範囲の更新1問。",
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
