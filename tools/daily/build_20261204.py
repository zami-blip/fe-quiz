# -*- coding: utf-8 -*-
"""2026-12-04 の「今日の学習」弱点克服セット（科目A 2問・科目B 2問）を生成し、検算する。

観点（第1弾12問の2日目・練習2）
  W-A1 境界・例外の読み取り          D1204A01（前回 D1203A01）
  W-A2 単位変換を含む立式            D1204A02（前回 D1203A02）
  W-B1 指定した回の直後で止める配列トレース  D1204B01（前回 D1203B01）
  W-B2 last の更新とキュー末尾への戻し      D1204B02（前回 D1203B02）
12/3 の初回結果（科目A 2/2、科目B 0/2）のうち、根拠にするのは
  B01：指定より1回先の状態を選んだ　B02：時間切れで未回答　の2点だけ。

検算は build_20261203.py と同じ方法（独立の計算・誤答の再現・手で追った状態との照合）。
出力:
  src/daily/data/2026-12-04.json
  tools/daily/out/20261204_check.log、20261204_manuscript.md
実行: python3 -I tools/daily/build_20261204.py （リポジトリのルートで）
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
DATE = "2026-12-04"


def common(qid, subject, field, cat, topic, skill, measures, sec, review_of):
    return {
        "id": qid, "version": 1, "subject": subject, "field": field, "cat": cat, "topic": topic,
        "skill": skill, "measures": measures, "difficulty": "標準", "expected_seconds": sec,
        "kind": "similar", "review_of": review_of, "related_to": None,
        "source_style": f"IPA本番形式準拠・オリジナル（{DATE} 新作・弱点克服）",
    }


# ------------------------------------------------------------------ W-A1 境界・例外の読み取り
ORDERS = [  # 注文者, 会員か, 商品の合計（円）, クーポンの値引き（円）, 重さ（kg）
    ("注文P", False, 4800, 0, 3),
    ("注文Q", True, 5500, 0, 10.5),
    ("注文R", True, 3000, 300, 4),
    ("注文S", False, 5000, 0, 10),
]


def free(o, member_rule_for_all=False, ignore_weight=False, ignore_coupon=False, weight_ge=False):
    _, member, total, coupon, kg = o
    amount = total if ignore_coupon else total - coupon
    need = 3000 if (member or member_rule_for_all) else 5000
    ok = amount >= need
    heavy = kg >= 10 if weight_ge else kg > 10
    if heavy and not ignore_weight:
        ok = False
    return ok


def q_a1():
    names = lambda **kw: [o[0] for o in ORDERS if free(o, **kw)]
    right = names()
    log("A01: 正しい読み方で送料無料になる注文", right)
    assert right == ["注文S"]
    v_mem, v_w, v_c, v_ge = names(member_rule_for_all=True), names(ignore_weight=True), names(ignore_coupon=True), names(weight_ge=True)
    log("A01: 会員の基準を全員に当てる", v_mem, "／重さの例外を読み落とす", v_w, "／クーポン適用後の定義を読み落とす", v_c, "／「10kgを超える」を「10kg以上」と読む", v_ge)
    assert v_mem == ["注文P", "注文S"] and v_w == ["注文Q", "注文S"] and v_c == ["注文R", "注文S"] and v_ge == []
    items = place([
        ("注文S", "正解"),
        ("注文P", "会員だけの基準（3,000円以上）を、会員でない注文にも当てた"),
        ("注文Q", "ただし書き（重さが10kgを超える注文は送料がかかる）を読み落とした"),
        ("注文R", "購入金額はクーポン適用後の金額とする、という定義を読み落とし、値引き前の3,000円で判定した"),
    ], 3)
    q = common("D1204A01", "A", "ストラテジ", "条件・境界の読み取り", "通信販売の送料無料の規程を4件の注文に当てはめ、送料無料になる注文を選ぶ",
               "条件読解", "〔W-A1〕練習2：境界（以上・超える）、例外（ただし書き）、用語の定義の読み取り", 80, "D1203A01")
    q["body"] = [
        P("ある通信販売の店では、送料について次のように定めている。"),
        P("(1) 購入金額が5,000円以上の注文は、送料を無料とする。"),
        P("(2) 会員の注文は、購入金額が3,000円以上であれば、送料を無料とする。"),
        P("ただし、重さが10kgを超える注文は、(1)・(2)にかかわらず送料がかかる。"),
        P("ここで、購入金額は、商品の合計からクーポンの値引きを差し引いた金額とする。"),
        TABLE(["注文", "会員", "商品の合計", "クーポンの値引き", "重さ"],
              [[o[0], "会員" if o[1] else "会員でない", f"{o[2]:,}円", f"{o[3]:,}円" if o[3] else "なし", f"{o[4]}kg"] for o in ORDERS],
              "注文の一覧"),
        P("注文の一覧のうち、送料が無料になる注文はどれか。"),
    ]
    finish(q, items, lambda v: {"text": v})
    p, qq, r = lab(q, "会員だけ"), lab(q, "ただし書き"), lab(q, "購入金額は")
    q["explanation"] = (
        "注文ごとに、購入金額（値引き後）・(1)と(2)のどちらの基準か・重さの例外の順に確かめる。"
        "注文Sは会員でないので(1)の基準で判定する。購入金額5,000円は「5,000円以上」に当たる。重さ10kgちょうどは「10kgを超える」に当たらないので、送料は無料になる。"
        f"{p}の注文Pは会員でないので基準は5,000円で、4,800円では無料にならない。"
        f"{qq}の注文Qは会員で金額は足りるが、重さ10.5kgが10kgを超えるので送料がかかる。"
        f"{r}の注文Rは会員だが、購入金額は3,000円−300円＝2,700円で、3,000円に届かない。"
        "「以上」は境界の値を含み、「を超える」は含まない。ただし書きは(1)・(2)の両方より優先する。"
        "〔検算〕送料の判定を関数で書いて4件を判定し、無料は注文Sだけであることを確認。会員の基準を全員に当てる・重さの例外を読み落とす・値引き前の金額で判定する、の各読み違いを再現すると、それぞれ注文P・注文Q・注文Rが新たに無料になることを確認。"
    )
    rows = []
    for o in ORDERS:
        n, member, total, coupon, kg = o
        amount = total - coupon
        need = 3000 if member else 5000
        rows.append([n, f"{amount:,}円", f"{need:,}円以上（{'(2) 会員' if member else '(1)'}）", "○" if amount >= need else "×",
                     "超える（送料あり）" if kg > 10 else "超えない", "無料" if free(o) else "送料あり"])
    q["explain"] = [TABLE(["注文", "購入金額（値引き後）", "基準", "金額の判定", "重さ10kg", "結果"], rows, "注文ごとの判定")]
    return q


# ------------------------------------------------------------------ W-A2 単位変換を含む立式
def q_a2():
    exprs = [
        ("100 × 0.8 × 60 ÷ 8", Fraction(100) * Fraction(8, 10) * 60 / 8, "正解"),
        ("100 × 0.8 × 60 × 8", Fraction(100) * Fraction(8, 10) * 60 * 8, "ビットをバイトに直すときに ÷8 でなく ×8 にした"),
        ("100 ÷ 0.8 × 60 ÷ 8", Fraction(100) / Fraction(8, 10) * 60 / 8, "伝送効率で割り、使える速度を回線速度より大きくした"),
        ("100 × 0.8 ÷ 8", Fraction(100) * Fraction(8, 10) / 8, "1分を60秒に直していない（1秒分の量になっている）"),
    ]
    mbits = Fraction(100 * 10 ** 6) * Fraction(80, 100) * 60  # 1分間に送れるビット数
    mbytes = mbits / 8 / 10 ** 6
    log("A02: ビット単位で求めた1分間のデータ量", mbytes, "Mバイト／各式の値", [str(v) for _, v, _ in exprs])
    assert mbytes == exprs[0][1] == 600
    assert len({v for _, v, _ in exprs}) == 4
    rnd = random.Random(1204)
    for _ in range(500):
        r, e, m = rnd.choice([10, 50, 100, 200, 1000]), Fraction(rnd.randint(50, 95), 100), rnd.randint(1, 30)
        ok = Fraction(r * 10 ** 6) * e * (m * 60) / 8 / 10 ** 6
        vals = [Fraction(r) * e * (m * 60) / 8, Fraction(r) * e * (m * 60) * 8, Fraction(r) / e * (m * 60) / 8, Fraction(r) * e * m / 8]
        assert vals[0] == ok and all(v != ok for v in vals[1:])
    log("A02: 数値を変えた500通りで、正答の式がビット単位の計算と一致し、誤答の式は一致しないことを確認")
    items = place([(e[0], e[2]) for e in exprs], 1)
    q = common("D1204A02", "A", "テクノロジ", "ネットワーク（伝送量）", "決まった時間に送れるデータ量を求める式を、単位の変換と伝送効率に注意して選ぶ",
               "立式", "〔W-A2〕練習2：単位変換を含む立式（ビット→バイト、分→秒、伝送効率）。計算はさせない", 70, "D1203A02")
    q["body"] = [
        P("回線速度が100Mビット／秒で、伝送効率が80％の回線がある。伝送効率は、回線速度のうちデータの転送に使える割合とする。"),
        P("この回線で1分間に転送できるデータ量（Mバイト）を求める式として、適切なものはどれか。ここで、1Mバイト＝10⁶バイト、1Mビット＝10⁶ビットとする。"),
    ]
    finish(q, items, lambda v: {"text": v})
    a8, ae, am = lab(q, "ビットを"), lab(q, "伝送効率で"), lab(q, "1分")
    q["explanation"] = (
        "転送できるデータ量＝実際に使える速度 × 時間 で式を立て、最後に単位をそろえる。"
        "実際に使える速度は 100 × 0.8 Mビット／秒。1分は60秒なので、1分間に 100 × 0.8 × 60 Mビット。"
        "1バイト＝8ビットなので、Mバイトにするには8で割り、100 × 0.8 × 60 ÷ 8。"
        f"{a8}はビットからバイトへの変換で8を掛けている（バイト→ビットとは逆向き）。{ae}は伝送効率で割っていて、使える速度が回線速度の100Mビット／秒より大きくなってしまう。"
        f"{am}は1分を60秒に直していない。"
        "〔検算〕ビット単位（100×10⁶×0.8×60 ÷ 8 ÷ 10⁶）で独立に求めた量と正答の式の値が一致することを確認。数値を変えた500通りでも、誤答の3つの式は正答と同じ値にならないことを確認。"
    )
    q["explain"] = [TABLE(["手順", "内容", "単位"], [
        ["1", "使える速度 → 100 × 0.8", "Mビット／秒"],
        ["2", "1分＝60秒 → 100 × 0.8 × 60", "Mビット"],
        ["3", "÷ 8 でバイトに直す → 100 × 0.8 × 60 ÷ 8", "Mバイト"]], "式の組み立て")]
    return q


# ------------------------------------------------------------------ W-B1 指定した回の直後で止める配列トレース
B1_DATA = [6, 3, 8, 2, 7, 5]
B1_K = 3
B1_CODE = (
    "○onePass(整数型の配列: a)\n"
    "  整数型: i, tmp\n"
    "  for (i を 1 から a の要素数 − 1 まで 1 ずつ増やす)\n"
    "    if (a[i] ＞ a[i ＋ 1])\n"
    "      tmp ← a[i]\n"
    "      a[i] ← a[i ＋ 1]\n"
    "      a[i ＋ 1] ← tmp\n"
    "    endif\n"
    "  endfor"
)
# 手で追った各回の終了直後の状態（回, 比べた a[i] と a[i+1], 交換したか, 処理後の a）
HAND_B1 = [
    (1, (6, 3), True, [3, 6, 8, 2, 7, 5]),
    (2, (6, 8), False, [3, 6, 8, 2, 7, 5]),
    (3, (8, 2), True, [3, 6, 2, 8, 7, 5]),
    (4, (8, 7), True, [3, 6, 2, 7, 8, 5]),
    (5, (8, 5), True, [3, 6, 2, 7, 5, 8]),
]


def sim_b1(data):
    a = [None] + list(data)
    tr = []
    for i in range(1, len(data)):
        pair = (a[i], a[i + 1])
        sw = a[i] > a[i + 1]
        if sw:
            a[i], a[i + 1] = a[i + 1], a[i]
        tr.append((i, pair, sw, a[1:]))
    return tr


def q_b1():
    tr = sim_b1(B1_DATA)
    log("B01: 追跡", tr)
    assert tr == HAND_B1, "手で追った状態とシミュレーションが一致しない"
    log("B01: 手で追った1〜5回目の状態とシミュレーションが一致")
    ok, less, more, last = tr[B1_K - 1][3], tr[B1_K - 2][3], tr[B1_K][3], tr[-1][3]
    log("B01: 3回目の直後", ok, "／2回目", less, "／4回目", more, "／最後（5回目）", last)
    assert len({json.dumps(v) for v in [ok, less, more, last]}) == 4
    items = place([
        (ok, "正解"),
        (less, "2回目の繰返しを終えた直後の状態を答えた（1回少ない）"),
        (more, "4回目の繰返しを終えた直後の状態を答えた（1回先まで進めた）"),
        (last, "繰返しを最後（5回目）まで進めた後の状態を答えた"),
    ], 2)
    q = common("D1204B01", "B", "アルゴリズムとプログラミング", "配列・繰返し", "隣り合う値を比べて入れ替える処理の、指定した回を終えた直後の配列を求める",
               "追跡", "〔W-B1〕練習2：指定した回の直後で止める短い配列トレース", 150, "D1203B01")
    fmt = lambda v: {"text": "{" + ", ".join(map(str, v)) + "}"}
    q["body"] = [
        P("手続 onePass は、整数型の配列 a の隣り合う2つの値を先頭から順に比べ、前の値のほうが大きければ2つの値を入れ替える。ここで、配列の要素番号は1から始まる。"),
        P(f"a が {fmt(B1_DATA)['text']} のときに onePass(a) を呼び出した。for 文の繰返しの処理を{B1_K}回終えた直後（i が {B1_K} のときの処理を終えた直後）の a の中身はどれか。"),
        P("〔プログラム〕"),
        CODE(B1_CODE),
    ]
    finish(q, items, fmt)
    q["explanation"] = (
        "1回ごとに、比べる2つの値・入れ替えたか・処理後の a を1行ずつ書き、指定の3回目の行で止める。"
        "1回目（i ＝ 1）は 6 ＞ 3 なので入れ替えて {3, 6, 8, 2, 7, 5}。2回目（i ＝ 2）は 6 ＞ 8 が成り立たないので変わらない。"
        "3回目（i ＝ 3）は 8 ＞ 2 なので入れ替えて {3, 6, 2, 8, 7, 5}。ここが答え。"
        "4回目以降の行は、指定より先の状態で、答えには使わない。"
        "〔検算〕疑似言語を Python で再現して各回の状態を記録し、手で追った1〜5回目の状態と一致することを確認。誤答は、2回目・4回目・5回目（最後）の直後の状態から求めた。"
    )
    q["explain"] = [TABLE(["回（i）", "比べた a[i] と a[i＋1]", "入れ替え", "処理後の a", "指定の回"],
                          [[str(i), f"{p[0]} と {p[1]}", "する" if sw else "しない", fmt(a)["text"], "◀ 3回目の直後（答え）" if i == B1_K else ("指定より先" if i > B1_K else "")]
                           for i, p, sw, a in tr], "追跡表（各行はその回の繰返しを終えた直後の状態）")]
    return q


# ------------------------------------------------------------------ W-B2 last の更新とキュー末尾への戻し
B2_QUE = [2, 1, 3, 5, 4]
B2_K = 3
B2_CODE = (
    "大域: 整数型: last ← 0\n"
    "大域: 整数型の配列: shelf ← {}\n"
    "\n"
    "○shelve(整数型: k)\n"
    "  整数型: i, x\n"
    "  for (i を 1 から k まで 1 ずつ増やす)\n"
    "    x ← que.dequeue()\n"
    "    if (x ＝ last ＋ 1)\n"
    "      shelf の末尾に x を追加する\n"
    "      last ← x\n"
    "    else\n"
    "      que.enqueue(x)\n"
    "    endif\n"
    "  endfor"
)
# 手で追った各回の終了直後の状態（回, 取り出した値, 比べた last＋1, 処理, 処理後の last, 処理後の que）
HAND_B2 = [
    (1, 2, 1, "戻す", 0, [1, 3, 5, 4, 2]),
    (2, 1, 1, "棚へ", 1, [3, 5, 4, 2]),
    (3, 3, 2, "戻す", 1, [5, 4, 2, 3]),
    (4, 5, 2, "戻す", 1, [4, 2, 3, 5]),
]


def sim_b2(que, k, front=False, no_update=False):
    q, last, tr = deque(que), 0, []
    for i in range(1, k + 1):
        x = q.popleft()
        want = last + 1
        if x == want:
            if not no_update:
                last = x
            act = "棚へ"
        else:
            (q.appendleft if front else q.append)(x)
            act = "戻す"
        tr.append((i, x, want, act, last, list(q)))
    return tr


def q_b2():
    tr = sim_b2(B2_QUE, 4)
    log("B02: 追跡", tr)
    assert tr == HAND_B2, "手で追った状態とシミュレーションが一致しない"
    log("B02: 手で追った1〜4回目の状態とシミュレーションが一致")
    st = lambda t: (t[5], t[4])
    ok, more = st(tr[B2_K - 1]), st(tr[B2_K])
    noupd = st(sim_b2(B2_QUE, B2_K, no_update=True)[-1])
    front = st(sim_b2(B2_QUE, B2_K, front=True)[-1])
    log("B02: 3回目の直後 (que, last)", ok, "／4回目", more, "／last を更新しない", noupd, "／戻す値を先頭に入れた", front)
    assert len({json.dumps(v) for v in [ok, more, noupd, front]}) == 4
    items = place([
        (ok, "正解"),
        (noupd, "棚に並べたときに last を更新せず、0のままにした"),
        (front, "enqueue で戻した値がキューの先頭に入ると考えた"),
        (more, "4回目の繰返しを終えた直後の状態を答えた（1回先まで進めた）"),
    ], 0)
    q = common("D1204B02", "B", "アルゴリズムとプログラミング", "キュー", "次に並べる巻だけを棚に並べ、それ以外をキューの末尾に戻す処理の、3回目を終えた直後の状態を求める",
               "追跡", "〔W-B2〕練習2：last の更新とキュー末尾への戻しが両方出る、3回のキュートレース", 150, "D1203B02")
    q["body"] = [
        P("全集の本が、巻の番号の順とは限らない順で待ち行列 que に入っている。手続 shelve は、先頭の本を取り出し、その巻の番号 x が、直前に棚に並べた巻の番号 last より1大きければ、配列 shelf の末尾に並べて last を x にする。そうでなければ、本を que の末尾に戻す。last と shelf は大域変数で、初期値はそれぞれ0と {}（要素なし）である。"),
        P("待ち行列は Queue型 で表し、次の操作を使う。キューの中身は { } の中に先頭から末尾の順に書く。例えば {9, 1} は、先頭が 9、末尾が 1 である。"),
        TABLE(["操作", "説明"], [["que.enqueue(x)", "x をキューの末尾に追加する。"], ["que.dequeue()", "キューの先頭の値をキューから取り除き、その値を返す。"]], "Queue型の操作"),
        P(f"que が {{{', '.join(map(str, B2_QUE))}}} のときに shelve({B2_K}) を呼び出した。{B2_K}回目の繰返しの処理を終えた直後の que の中身と last の値の組合せとして、正しいものはどれか。"),
        P("〔プログラム〕"),
        CODE(B2_CODE),
    ]
    q["choice_header"] = ["que", "last"]
    finish(q, items, lambda v: {"cols": ["{" + ", ".join(map(str, v[0])) + "}", str(v[1])]})
    q["explanation"] = (
        "1回ごとに、取り出した値・処理後の last・処理後の que を1行ずつ書く。比べる値は last ＋ 1 で、棚に並べるたびに変わる。"
        "1回目は2を取り出す。last ＋ 1 ＝ 1 と等しくないので末尾に戻す（last は0のまま）。"
        "2回目は1を取り出す。1 ＝ 0 ＋ 1 なので棚に並べ、last を1にする。"
        "3回目は3を取り出す。last ＋ 1 ＝ 2 と等しくないので末尾に戻す。"
        "3回目を終えた直後は que ＝ {5, 4, 2, 3}、last ＝ 1。"
        "〔検算〕疑似言語を Python で再現して各回の状態を記録し、手で追った1〜4回目の状態と一致することを確認。誤答は、last を更新しない・戻す値を先頭に入れる・4回目の直後、の各場合を再現したコードから求めた。"
    )
    q["explain"] = [TABLE(["回", "取り出した値", "比べた last＋1", "処理", "処理後の last", "処理後の que（先頭→末尾）"],
                          [[str(i), str(x), str(w), "shelf の末尾へ" if a == "棚へ" else "que の末尾へ戻す", str(l), "{" + ", ".join(map(str, qq)) + "}"]
                           for i, x, w, a, l, qq in tr[:B2_K]],
                          "追跡表（各行はその回の繰返しを終えた直後の状態。始めは last ＝ 0）")]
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
        "author": "GPTの計画に沿ってClaudeが作問・検算（弱点克服・第1弾2日目）",
        "goal": "弱点克服の2日目。12/3 の科目Bは、配列の問題で指定より1回先の状態を選び、キューの問題は時間切れで未回答だった。今日は、指定した回の行で止めること、キューは3回分を短く追い切ることを確かめる。",
        "note": "前日と同じ観点の練習問題（題材は新しい）です。科目Aと科目Bは別々のセットなので、別々の空き時間に受験できます。解説・復習の時間は受験時間に含みません。",
        "sets": [
            {"setId": f"daily-{ymd}-A01", "subject": "A", "title": "弱点克服 科目A 2問",
             "goal": "境界・例外・用語の定義を読み落とさずに当てはめ、単位をそろえて式を選ぶ。",
             "advice": "規程は(1)・(2)・ただし書き・用語の定義を1つずつ確かめる。式の問題は計算せず、単位をそろえる手順で選ぶ。",
             "detail": "境界・例外の読み取り1問、単位変換を含む立式1問（前日と同じ観点の新作）。",
             "limitSec": 180, "limitNote": "科目A本番の平均 90分÷60問＝1問90秒 × 2問", "questions": qa},
            {"setId": f"daily-{ymd}-B01", "subject": "B", "title": "弱点克服 科目B 2問",
             "goal": "指定した回の行で止める。キューは3回分を、取り出した値・last・キューを1行ずつ書いて追い切る。",
             "advice": "1問目は、指定の回の行を書いたらそこで止める。1問目に5分かけたら保留して2問目へ。",
             "detail": "短い配列トレース1問、3回のキュートレース1問（前日と同じ観点の新作）。",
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
