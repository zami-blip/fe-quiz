# -*- coding: utf-8 -*-
"""2026-12-05 の「今日の学習」弱点克服セット（科目A 2問・科目B 2問）を生成し、検算する。

観点（第1弾12問の3日目・確認：題材を変えた初見の類題）
  W-A1 境界・例外の読み取り               D1205A01（前回 D1204A01）
  W-A2 分・秒の換算を含む立式             D1205A02（前回 D1204A02）
  W-B1 指定した回の直後で止める配列トレース  D1205B01（前回 D1204B01）
  W-B2 キューからの取出しと末尾への戻し      D1205B02（前回 D1204B02）
12/4 は科目Bの2問とも時間内に正解。12/5 の結果は「題材を変えた類題で解けたか」の確認に使う。

検算は build_20261203.py と同じ方法（独立の計算・誤答の再現・手で追った状態との照合）。
出力:
  src/daily/data/2026-12-05.json
  tools/daily/out/20261205_check.log、20261205_manuscript.md
実行: python3 -I tools/daily/build_20261205.py （リポジトリのルートで）
"""
import os, sys, json, random
from fractions import Fraction
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_20261114 as lib  # noqa: E402
from build_20261114 import P, CODE, TABLE, check_question  # noqa: E402
from build_20261203 import place, finish, lab  # noqa: E402

ROOT = lib.ROOT
OUT_DIR = lib.OUT_DIR
log = lib.log
DATE = "2026-12-05"


def common(qid, subject, field, cat, topic, skill, measures, sec, review_of):
    return {
        "id": qid, "version": 1, "subject": subject, "field": field, "cat": cat, "topic": topic,
        "skill": skill, "measures": measures, "difficulty": "標準", "expected_seconds": sec,
        "kind": "similar", "review_of": review_of, "related_to": None,
        "source_style": f"IPA本番形式準拠・オリジナル（{DATE} 新作・弱点克服・確認）",
    }


# ------------------------------------------------------------------ W-A1 境界・例外の読み取り
VISITORS = [  # 来館者, 来館日の満年齢, 曜日
    ("来館者K", 65, "土曜"),
    ("来館者L", 12, "水曜"),
    ("来館者M", 65, "木曜"),
    ("来館者N", 2, "日曜"),
]
WEEKEND = {"土曜", "日曜"}


def fee(v, child_lt=False, senior_gt=False, weekend_all=False):
    _, age, day = v
    if age < 3:
        kind = "無料"
    elif (age < 12 if child_lt else age <= 12):
        kind = "子ども"
    elif (age > 65 if senior_gt else age >= 65):
        kind = "シニア"
    else:
        kind = "一般"
    if day in WEEKEND and (kind == "シニア" or (weekend_all and kind != "一般")):
        kind = "一般"
    return kind


def q_a1():
    names = lambda **kw: [v[0] for v in VISITORS if fee(v, **kw) == "一般"]
    right = names()
    log("A01: 正しい読み方で一般料金になる来館者", right, "／各来館者の区分", [fee(v) for v in VISITORS])
    assert right == ["来館者K"]
    v_c, v_s, v_w = names(child_lt=True), names(senior_gt=True), names(weekend_all=True)
    log("A01: 「12歳以下」を「12歳未満」と読む", v_c, "／「65歳以上」を「65歳を超える」と読む", v_s, "／ただし書きを無料・子ども料金にも当てる", v_w)
    assert v_c == ["来館者K", "来館者L"] and v_s == ["来館者K", "来館者M"] and v_w == ["来館者K", "来館者N"]
    items = place([
        ("来館者K", "正解"),
        ("来館者L", "「12歳以下」を「12歳未満」と読み、12歳を子ども料金から外した"),
        ("来館者M", "「65歳以上」を「65歳を超える」と読み、65歳をシニア料金から外した"),
        ("来館者N", "ただし書き（土曜・日曜はシニア料金を適用しない）を、無料や子ども料金にも当てた"),
    ], 2)
    q = common("D1205A01", "A", "ストラテジ", "条件・境界の読み取り", "博物館の入館料の区分を4人の来館者に当てはめ、一般料金になる来館者を選ぶ",
               "条件読解", "〔W-A1〕確認（初見の類題）：境界（以下・以上・未満）、例外の適用範囲の読み取り", 80, "D1204A01")
    q["body"] = [
        P("ある博物館では、入館料の区分を次のように定めている。年齢は来館日の満年齢とする。"),
        P("(1) 3歳未満は無料とする。"),
        P("(2) 3歳以上12歳以下は子ども料金とする。"),
        P("(3) 65歳以上はシニア料金とする。"),
        P("(4) (1)〜(3)に当たらない来館者は一般料金とする。"),
        P("ただし、土曜と日曜は、シニア料金を適用せず一般料金とする。"),
        TABLE(["来館者", "来館日の満年齢", "来館日の曜日"], [[v[0], f"{v[1]}歳", v[2]] for v in VISITORS], "来館者の一覧"),
        P("来館者の一覧のうち、一般料金になる来館者はどれか。"),
    ]
    finish(q, items, lambda v: {"text": v})
    l, m, n = lab(q, "「12歳"), lab(q, "「65歳"), lab(q, "ただし書き")
    q["explanation"] = (
        "来館者ごとに、年齢で(1)〜(4)のどれに当たるかを決め、次にただし書きが当たるかを確かめる。"
        "来館者Kは65歳で「65歳以上」に当たりシニア料金の区分だが、来館日が土曜なので、ただし書きにより一般料金になる。"
        f"{l}の来館者Lは12歳で「3歳以上12歳以下」に当たり、子ども料金。"
        f"{m}の来館者Mは65歳で平日なので、シニア料金のまま。"
        f"{n}の来館者Nは2歳で「3歳未満」に当たり無料。ただし書きが変えるのはシニア料金だけで、無料や子ども料金は変わらない。"
        "「以下」「以上」は境界の値を含み、「未満」は含まない。ただし書きは、書かれた区分だけに当たる。"
        "〔検算〕料金の区分を関数で書いて4人を判定し、一般料金は来館者Kだけであることを確認。「以下」を「未満」と読む・「以上」を「超える」と読む・ただし書きを全区分に当てる、の各読み違いを再現すると、それぞれ来館者L・M・Nが新たに一般料金になることを確認。"
    )
    base = lambda v: "無料" if v[1] < 3 else "子ども" if v[1] <= 12 else "シニア" if v[1] >= 65 else "一般"
    q["explain"] = [TABLE(["来館者", "年齢による区分", "ただし書き", "料金"],
                          [[v[0], base(v), "当たる（土曜・日曜のシニア）" if base(v) == "シニア" and v[2] in WEEKEND else "当たらない", fee(v)] for v in VISITORS],
                          "来館者ごとの判定")]
    return q


# ------------------------------------------------------------------ W-A2 分・秒の換算を含む立式
def q_a2():
    exprs = [
        ("1.2 × 1,000 ÷ 300 × 60", Fraction(12, 10) * 1000 / 300 * 60, "正解"),
        ("1.2 × 1,000 ÷ 300 ÷ 60", Fraction(12, 10) * 1000 / 300 / 60, "分を秒に直すときに60を掛けずに割った"),
        ("1.2 × 1,000 ÷ 300", Fraction(12, 10) * 1000 / 300, "分のままで、秒に直していない"),
        ("1.2 ÷ 300 × 60", Fraction(12, 10) / 300 * 60, "GバイトをMバイトに直していない（×1,000 がない）"),
    ]
    per_sec = Fraction(300 * 10 ** 6, 60)  # 1秒に書き込めるバイト数
    t = Fraction(12, 10) * 10 ** 9 / per_sec
    log("A02: バイト・秒単位で求めた時間", t, "秒／各式の値", [str(v) for _, v, _ in exprs])
    assert t == exprs[0][1] == 240
    assert len({v for _, v, _ in exprs}) == 4
    rnd = random.Random(1205)
    for _ in range(500):
        g, m = Fraction(rnd.randint(1, 50), 10), rnd.choice([60, 100, 150, 300, 600, 1200])
        ok = g * 10 ** 9 / Fraction(m * 10 ** 6, 60)
        vals = [g * 1000 / m * 60, g * 1000 / m / 60, g * 1000 / m, g / m * 60]
        assert vals[0] == ok and all(v != ok for v in vals[1:])
    log("A02: 数値を変えた500通りで、正答の式がバイト・秒単位の計算と一致し、誤答の式は一致しないことを確認")
    items = place([(e[0], e[2]) for e in exprs], 3)
    q = common("D1205A02", "A", "テクノロジ", "ストレージ（処理時間）", "バックアップの書込みにかかる時間（秒）を求める式を、分・秒とG・Mの換算に注意して選ぶ",
               "立式", "〔W-A2〕確認（初見の類題）：分・秒の換算を含む立式（毎分→秒、G→M）。計算はさせない", 70, "D1204A02")
    q["body"] = [
        P("1.2Gバイトのバックアップデータを、毎分300Mバイトの速度で書き込める装置に書き込む。"),
        P("書込みにかかる時間（秒）を求める式として、適切なものはどれか。ここで、1Gバイト＝10⁹バイト、1Mバイト＝10⁶バイトとし、書込みの速度は一定とする。"),
    ]
    finish(q, items, lambda v: {"text": v})
    a, b, c = lab(q, "分を秒に"), lab(q, "分のまま"), lab(q, "Gバイト")
    q["explanation"] = (
        "時間＝データ量÷速度 で式を立て、単位をそろえる。"
        "データ量は 1.2Gバイト＝1.2 × 1,000 Mバイト。速度は毎分300Mバイトなので、1.2 × 1,000 ÷ 300 で求まるのは「分」。"
        "1分＝60秒なので、秒にするには60を掛けて 1.2 × 1,000 ÷ 300 × 60。"
        f"{a}は60で割っていて、秒より大きな単位（時間）の向きに換算している。{b}は分のままで止まっている。{c}は GバイトをMバイトに直していない。"
        "〔検算〕1秒あたりの書込み量（300×10⁶÷60 バイト）で 1.2×10⁹ バイトを割って独立に求めた時間と、正答の式の値が一致することを確認。数値を変えた500通りでも、誤答の3つの式は正答と同じ値にならないことを確認。"
    )
    q["explain"] = [TABLE(["手順", "内容", "単位"], [
        ["1", "1.2Gバイト → 1.2 × 1,000", "Mバイト"],
        ["2", "÷ 300（毎分300Mバイト）", "分"],
        ["3", "× 60（1分＝60秒）", "秒"]], "式の組み立て")]
    return q


# ------------------------------------------------------------------ W-B1 指定した回の直後で止める配列トレース
B1_DATA = [3, 1, 4, 1, 5, 9]
B1_K = 3
B1_CODE = (
    "○accumulate(整数型の配列: a)\n"
    "  整数型: i\n"
    "  for (i を 2 から a の要素数 まで 1 ずつ増やす)\n"
    "    a[i] ← a[i] ＋ a[i − 1]\n"
    "  endfor"
)
# 手で追った各回の終了直後の状態（回, i, 足した a[i]（変更前）と a[i−1], 処理後の a）
HAND_B1 = [
    (1, 2, (1, 3), [3, 4, 4, 1, 5, 9]),
    (2, 3, (4, 4), [3, 4, 8, 1, 5, 9]),
    (3, 4, (1, 8), [3, 4, 8, 9, 5, 9]),
    (4, 5, (5, 9), [3, 4, 8, 9, 14, 9]),
    (5, 6, (9, 14), [3, 4, 8, 9, 14, 23]),
]


def sim_b1(data, use_original=False):
    a = [None] + list(data)
    orig = list(a)
    tr = []
    for n, i in enumerate(range(2, len(data) + 1), 1):
        prev = orig[i - 1] if use_original else a[i - 1]
        pair = (a[i], prev)
        a[i] = a[i] + prev
        tr.append((n, i, pair, a[1:]))
    return tr


def q_b1():
    tr = sim_b1(B1_DATA)
    log("B01: 追跡", tr)
    assert tr == HAND_B1, "手で追った状態とシミュレーションが一致しない"
    log("B01: 手で追った1〜5回目の状態とシミュレーションが一致")
    ok, less, more = tr[B1_K - 1][3], tr[B1_K - 2][3], tr[B1_K][3]
    orig = sim_b1(B1_DATA, use_original=True)[B1_K - 1][3]
    log("B01: 3回目の直後", ok, "／2回目（i ＝ 3 で止めた）", less, "／4回目", more, "／変更前の a[i−1] を足した", orig)
    assert len({json.dumps(v) for v in [ok, less, more, orig]}) == 4
    items = place([
        (ok, "正解"),
        (less, "「3回目」を「i が 3 のとき」と取り違え、2回目の直後で止めた（i は 2 から始まる）"),
        (more, "4回目の繰返しを終えた直後の状態を答えた（1回先まで進めた）"),
        (orig, "直前の回で書き換えた a[i − 1] ではなく、呼出し時の値を足した"),
    ], 0)
    q = common("D1205B01", "B", "アルゴリズムとプログラミング", "配列・繰返し", "配列の各要素に1つ前の要素を足していく処理の、指定した回を終えた直後の配列を求める（添字は2から始まる）",
               "追跡", "〔W-B1〕確認（初見の類題）：指定した回の直後で止める配列トレース。回の数と添字の値が異なる", 150, "D1204B01")
    fmt = lambda v: {"text": "{" + ", ".join(map(str, v)) + "}"}
    q["body"] = [
        P("手続 accumulate は、整数型の配列 a の2番目の要素から順に、その要素に1つ前の要素の値を足して書き換える。ここで、配列の要素番号は1から始まる。"),
        P(f"a が {fmt(B1_DATA)['text']} のときに accumulate(a) を呼び出した。for 文の繰返しの処理を{B1_K}回終えた直後の a の中身はどれか。"),
        P("〔プログラム〕"),
        CODE(B1_CODE),
    ]
    finish(q, items, fmt)
    q["explanation"] = (
        "1回ごとに、i の値・足した2つの値・処理後の a を1行ずつ書き、3回目の行で止める。i は2から始まるので、1回目は i ＝ 2、3回目は i ＝ 4 になる。"
        "1回目（i ＝ 2）は a[2] ← 1 ＋ 3 ＝ 4。2回目（i ＝ 3）は a[3] ← 4 ＋ 4 ＝ 8 で、足す a[2] は1回目で書き換えた4。"
        "3回目（i ＝ 4）は a[4] ← 1 ＋ 8 ＝ 9。3回目を終えた直後は {3, 4, 8, 9, 5, 9}。ここが答え。"
        "4回目以降の行は、指定より先の状態で、答えには使わない。"
        "〔検算〕疑似言語を Python で再現して各回の状態を記録し、手で追った1〜5回目の状態と一致することを確認。誤答は、2回目・4回目の直後の状態と、呼出し時の値を足した場合の3回目の直後の状態を、それぞれ再現したコードから求めた。"
    )
    q["explain"] = [TABLE(["回", "i", "a[i] ＋ a[i − 1]（足した値）", "処理後の a", "指定の回"],
                          [[str(n), str(i), f"{p[0]} ＋ {p[1]} ＝ {p[0] + p[1]}", fmt(a)["text"], "◀ 3回目の直後（答え）" if n == B1_K else ("指定より先" if n > B1_K else "")]
                           for n, i, p, a in tr], "追跡表（各行はその回の繰返しを終えた直後の状態）")]
    return q


# ------------------------------------------------------------------ W-B2 キューからの取出しと末尾への戻し
B2_QUE = [3, 8, 1, 6, 4, 9, 2]
B2_K = 3
B2_CODE = (
    "○deal(整数型: k)\n"
    "  整数型: i, x, y\n"
    "  for (i を 1 から k まで 1 ずつ増やす)\n"
    "    x ← que.dequeue()\n"
    "    out の末尾に x を追加する\n"
    "    if (que が空でない)\n"
    "      y ← que.dequeue()\n"
    "      que.enqueue(y)\n"
    "    endif\n"
    "  endfor"
)
# 手で追った各回の終了直後の状態（回, 取り出して out に並べた x, 末尾へ回した y, 処理後の que, 処理後の out）
HAND_B2 = [
    (1, 3, 8, [1, 6, 4, 9, 2, 8], [3]),
    (2, 1, 6, [4, 9, 2, 8, 6], [3, 1]),
    (3, 4, 9, [2, 8, 6, 9], [3, 1, 4]),
    (4, 2, 8, [6, 9, 8], [3, 1, 4, 2]),
]


def sim_b2(que, k, swap_roles=False, front=False):
    q, out, tr = deque(que), [], []
    for i in range(1, k + 1):
        if swap_roles:  # 先に1枚を末尾へ回し、次の1枚を out に並べると読んだ
            y = q.popleft(); q.append(y)
            x = q.popleft(); out.append(x)
        else:
            x = q.popleft(); out.append(x)
            y = None
            if q:
                y = q.popleft()
                (q.appendleft if front else q.append)(y)
        tr.append((i, x, y, list(q), list(out)))
    return tr


def q_b2():
    tr = sim_b2(B2_QUE, 4)
    log("B02: 追跡", tr)
    assert tr == HAND_B2, "手で追った状態とシミュレーションが一致しない"
    log("B02: 手で追った1〜4回目の状態とシミュレーションが一致")
    ok, more = tr[B2_K - 1][3], tr[B2_K][3]
    swap = sim_b2(B2_QUE, B2_K, swap_roles=True)[-1][3]
    front = sim_b2(B2_QUE, B2_K, front=True)[-1][3]
    log("B02: 3回目の直後の que", ok, "／4回目", more, "／並べる・回すの順を逆にした", swap, "／回す値を先頭に入れた", front)
    assert len({json.dumps(v) for v in [ok, more, swap, front]}) == 4
    items = place([
        (ok, "正解"),
        (swap, "並べる処理と末尾へ回す処理の順を逆にした（先に1つ回してから並べた）"),
        (more, "4回目の繰返しを終えた直後の状態を答えた（1回先まで進めた）"),
        (front, "enqueue で回した値がキューの先頭に入ると考えた"),
    ], 1)
    q = common("D1205B02", "B", "アルゴリズムとプログラミング", "キュー", "先頭の1つを並べ、次の1つを末尾へ回す処理を繰り返したときの、3回目を終えた直後のキューを求める",
               "追跡", "〔W-B2〕確認（初見の類題）：1回の中で取出しが2度あり、片方を末尾へ戻すキューのトレース", 180, "D1204B02")
    q["body"] = [
        P("カードの番号が待ち行列 que に入っている。手続 deal は、繰返しの1回ごとに、先頭のカードを取り出して配列 out の末尾に並べ、続けて次の先頭のカードを取り出して que の末尾に回す。out は大域変数で、初期値は {}（要素なし）である。"),
        P("待ち行列は Queue型 で表し、次の操作を使う。キューの中身は { } の中に先頭から末尾の順に書く。例えば {9, 1} は、先頭が 9、末尾が 1 である。"),
        TABLE(["操作", "説明"], [["que.enqueue(x)", "x をキューの末尾に追加する。"], ["que.dequeue()", "キューの先頭の値をキューから取り除き、その値を返す。"]], "Queue型の操作"),
        P(f"que が {{{', '.join(map(str, B2_QUE))}}} のときに deal({B2_K}) を呼び出した。{B2_K}回目の繰返しの処理を終えた直後の que の中身はどれか。"),
        P("〔プログラム〕"),
        CODE("大域: 整数型の配列: out ← {}\n\n" + B2_CODE),
    ]
    fmt = lambda v: {"text": "{" + ", ".join(map(str, v)) + "}"}
    finish(q, items, fmt)
    q["explanation"] = (
        "1回の中で dequeue が2回ある。1回ごとに、out に並べた値 x・末尾へ回した値 y・処理後の que を1行ずつ書く。"
        "1回目は3を out に並べ、8を末尾へ回して {1, 6, 4, 9, 2, 8}。"
        "2回目は1を並べ、6を末尾へ回して {4, 9, 2, 8, 6}。"
        "3回目は4を並べ、9を末尾へ回して {2, 8, 6, 9}。3回目を終えた直後の que はこれ。"
        "〔検算〕疑似言語を Python で再現して各回の状態を記録し、手で追った1〜4回目の状態と一致することを確認。誤答は、並べる・回すの順を逆にした場合、回した値を先頭に入れた場合、4回目の直後を、それぞれ再現したコードから求めた。"
    )
    q["explain"] = [TABLE(["回", "取り出して out に並べた値 x", "取り出して末尾へ回した値 y", "処理後の que（先頭→末尾）", "処理後の out"],
                          [[str(i), str(x), str(y), fmt(qq)["text"], fmt(o)["text"]] for i, x, y, qq, o in tr[:B2_K]],
                          "追跡表（各行はその回の繰返しを終えた直後の状態）")]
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
        "author": "GPTの計画に沿ってClaudeが作問・検算（弱点克服・第1弾3日目・確認）",
        "goal": "弱点克服の3日目（確認）。12/3・12/4 と同じ4観点を、題材を変えた初見の類題で確かめる。",
        "note": "初見の類題です。解説を読む前に、ヒントなしで解いてください。科目Aと科目Bは別々のセットなので、別々の空き時間に受験できます。",
        "sets": [
            {"setId": f"daily-{ymd}-A01", "subject": "A", "title": "弱点克服 科目A 2問（確認）",
             "goal": "境界・例外の読み取りと、分・秒の換算を含む立式を、初見の題材で確かめる。",
             "advice": "規程は区分ごとに境界を確かめ、ただし書きがどの区分に当たるかを見る。式は単位を書き添えて選ぶ。",
             "detail": "境界・例外の読み取り1問、分・秒の換算を含む立式1問（初見の類題）。",
             "limitSec": 180, "limitNote": "科目A本番の平均 90分÷60問＝1問90秒 × 2問", "questions": qa},
            {"setId": f"daily-{ymd}-B01", "subject": "B", "title": "弱点克服 科目B 2問（確認）",
             "goal": "指定した回で止める配列のトレースと、キューの取出し・戻しを、初見の題材で確かめる。",
             "advice": "回ごとに1行書き、指定の回の行で止める。1問目に5分かけたら保留して2問目へ。",
             "detail": "指定回で止める配列トレース1問、キューのトレース1問（初見の類題）。",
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
