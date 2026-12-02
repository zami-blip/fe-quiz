# -*- coding: utf-8 -*-
"""2026-12-03 の「今日の学習」弱点克服セット（科目A 2問・科目B 2問）を生成し、検算する。

観点（第1弾12問の1日目・練習1）
  W-A1 条件・境界の読み取り      D1203A01
  W-A2 単位変換を含む立式        D1203A02
  W-B1 指定の繰返しを終えた直後の状態  D1203B01
  W-B2 キューから取り出し、条件に応じて戻す処理  D1203B02

検算
  ・科目A：条件の判定を関数で書き、正しい読み方では正解だけが対象になること、各誤答は1か所の読み違いで
    対象になることを確認する。立式は Fraction で値を求め、4つの式の値が互いに異なることを確認する。
  ・科目B：疑似言語を Python で再現して各回の状態を記録し、解答群の値と照合する。
    さらに、手で追った各回の状態（HAND_*）を別に書き、シミュレーションの記録と一致することを確認する。
    誤答の値は、誤りの型どおりに処理を1か所だけ変えた計算から求める。
出力:
  src/daily/data/2026-12-03.json
  tools/daily/out/20261203_check.log、20261203_manuscript.md
実行: python3 -I tools/daily/build_20261203.py （リポジトリのルートで）
"""
import os, sys, json, random
from fractions import Fraction
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_20261114 as lib  # noqa: E402
from build_20261114 import P, CODE, TABLE, LABELS, check_question  # noqa: E402

ROOT = lib.ROOT
OUT_DIR = lib.OUT_DIR
log = lib.log
DATE = "2026-12-03"


def common(qid, subject, field, cat, topic, skill, measures, sec):
    return {
        "id": qid, "version": 1, "subject": subject, "field": field, "cat": cat, "topic": topic,
        "skill": skill, "measures": measures, "difficulty": "標準", "expected_seconds": sec,
        "kind": "new", "review_of": None, "related_to": None,
        "source_style": f"IPA本番形式準拠・オリジナル（{DATE} 新作・弱点克服）",
    }


def place(items, correct_pos):
    """items[0] が正解。正解を correct_pos 番目に置き、誤答は元の順で前後を埋める。"""
    ok, wrong = items[0], items[1:]
    out = wrong[:correct_pos] + [ok] + wrong[correct_pos:]
    assert [i for i, it in enumerate(out) if it[1] == "正解"] == [correct_pos]
    return out


def finish(q, items, fmt_choice):
    q["choices"] = [dict({"label": LABELS[i]}, **fmt_choice(v)) for i, (v, _) in enumerate(items)]
    q["correct"] = LABELS[[i for i, it in enumerate(items) if it[1] == "正解"][0]]
    q["verify"] = [{"label": LABELS[i], "value": fmt_choice(v).get("cols", fmt_choice(v).get("text")), "reason": why}
                   for i, (v, why) in enumerate(items)]
    return q


def lab(q, reason_prefix):
    return [v["label"] for v in q["verify"] if v["reason"].startswith(reason_prefix)][0]


# ------------------------------------------------------------------ W-A1 条件・境界の読み取り
APPS = [  # 申請者, 受講料（円）, 勤続年数（年）, 業務指定研修か, 受講料の全額を他の制度で支給されるか
    ("Aさん", 30000, 1, False, False),
    ("Bさん", 30000, 2, False, False),
    ("Cさん", 48000, 4, False, True),
    ("Dさん", 27000, 0.5, True, False),
]


def eligible(app, tenure_ge=False, ignore_neg=False, or_instead_of_and=False, fee_gt=False):
    _, fee, years, designated, other_full = app
    c1 = fee > 30000 if fee_gt else fee >= 30000
    c2 = (years >= 1 if tenure_ge else years > 1) or designated
    ok = (c1 or c2) if or_instead_of_and else (c1 and c2)
    if not ignore_neg and other_full:
        ok = False
    return ok


def q_a1():
    names = lambda **kw: [a[0] for a in APPS if eligible(a, **kw)]
    right = names()
    log("A01: 正しい読み方で対象になる申請", right)
    assert right == ["Bさん"]
    v_ge = names(tenure_ge=True)
    v_neg = names(ignore_neg=True)
    v_or = names(or_instead_of_and=True)
    v_gt = names(fee_gt=True)
    log("A01: 「1年を超える」を「1年以上」と読む", v_ge, "／ただし書きを読み落とす", v_neg, "／「かつ」を「または」と読む", v_or, "／「30,000円以上」を「超える」と読む", v_gt)
    assert v_ge == ["Aさん", "Bさん"] and v_neg == ["Bさん", "Cさん"] and v_or == ["Aさん", "Bさん", "Dさん"] and v_gt == []
    # 各誤答は、それぞれ1つの読み違いでだけ新たに対象になる
    for who, kw in [("Aさん", "tenure_ge"), ("Cさん", "ignore_neg"), ("Dさん", "or_instead_of_and")]:
        hits = [k for k in ["tenure_ge", "ignore_neg", "or_instead_of_and", "fee_gt"] if who in names(**{k: True})]
        assert hits == [kw] or (who == "Aさん" and set(hits) == {"tenure_ge", "or_instead_of_and"}), (who, hits)
    items = place([
        ("Bさん", "正解"),
        ("Aさん", "「勤続年数が1年を超える」を「1年以上」と読み、境界の1年ちょうどを含めた"),
        ("Cさん", "ただし書き（受講料の全額を他の制度で支給される場合は対象外）を読み落とした"),
        ("Dさん", "(1)と(2)の「両方を満たす」を「どちらかを満たす」と読み、受講料の条件を外した"),
    ], 2)
    q = common("D1203A01", "A", "ストラテジ", "条件・境界の読み取り", "研修費の補助規程を4件の申請に当てはめ、対象になる申請を選ぶ",
               "条件読解", "〔W-A1〕練習1：境界（以上・超える）、ただし書きの否定、「かつ」の読み取り", 80)
    q["body"] = [
        P("ある会社では、社員が社外の研修を受けるときの受講料の補助について、次のように定めている。"),
        P("補助の対象は、次の(1)と(2)の両方を満たす申請とする。"),
        P("(1) 受講料が30,000円以上である。"),
        P("(2) 申請者の勤続年数が1年を超えている、又は受講する研修が業務指定研修である。"),
        P("ただし、受講料の全額を他の制度で支給される申請は、補助の対象としない。"),
        TABLE(["申請者", "受講料", "勤続年数", "業務指定研修", "他の制度での全額支給"],
              [[a[0], f"{a[1]:,}円", ("半年" if a[2] == 0.5 else f"{a[2]}年"), "該当" if a[3] else "非該当", "あり" if a[4] else "なし"] for a in APPS],
              "申請の一覧"),
        P("申請の一覧のうち、補助の対象となる申請はどれか。"),
    ]
    finish(q, items, lambda v: {"text": f"{v}の申請"})
    a, c, d = lab(q, "「勤続"), lab(q, "ただし"), lab(q, "(1)と(2)")
    q["explanation"] = (
        "申請ごとに(1)・(2)・ただし書きを順に確かめる。"
        "Bさんは受講料30,000円で「以上」に当たり(1)を満たす。勤続2年で1年を超えるので(2)も満たし、他の制度での全額支給もないので対象になる。"
        f"{a}のAさんは受講料が30,000円で(1)は満たすが、勤続1年ちょうどは「1年を超える」に当たらず、業務指定研修でもないので(2)を満たさない。"
        f"{c}のCさんは(1)・(2)とも満たすが、受講料の全額を他の制度で支給されるので、ただし書きにより対象外。"
        f"{d}のDさんは業務指定研修なので(2)は満たすが、受講料27,000円は30,000円未満で(1)を満たさない。"
        "「以上」と「以下」は境界の値を含み、「を超える」と「未満」は含まない。"
        "〔検算〕条件を判定する関数で4件を判定し、対象はBさんだけであることを確認。境界を「以上」と読む・ただし書きを読み落とす・「かつ」を「または」と読む、の各読み違いを再現すると、それぞれAさん・Cさん・Dさんが新たに対象になることを確認。"
    )
    rows = []
    for ap in APPS:
        _, fee, years, des, other = ap
        c1 = fee >= 30000
        c2 = years > 1 or des
        rows.append([ap[0], "○" if c1 else "×（30,000円未満）",
                     "○" + ("（業務指定研修）" if des else "（1年を超える）") if c2 else "×（1年ちょうどは超えない・指定研修でない）",
                     "対象外になる" if other else "当たらない", "対象" if eligible(ap) else "対象外"])
    q["explain"] = [TABLE(["申請者", "(1) 30,000円以上", "(2) 勤続1年超 又は 指定研修", "ただし書き", "判定"], rows, "申請ごとの判定")]
    return q


# ------------------------------------------------------------------ W-A2 単位変換を含む立式
def q_a2():
    size_gb, rate_mbps, eff = 3, 400, Fraction(75, 100)
    exprs = [  # (表示する式, 値)
        ("(3 × 1,000 × 8) ÷ (400 × 0.75)", Fraction(3 * 1000 * 8) / (400 * eff), "正解"),
        ("(3 × 1,000) ÷ (400 × 0.75)", Fraction(3 * 1000) / (400 * eff), "バイトをビットに直す ×8 が欠けている"),
        ("(3 × 1,000 × 8 × 0.75) ÷ 400", Fraction(3 * 1000 * 8) * eff / 400, "伝送効率を回線速度でなくデータ量に掛けている（効率で割るべきところを掛けた）"),
        ("(3 × 8) ÷ (400 × 0.75)", Fraction(3 * 8) / (400 * eff), "GバイトとMビットの桁の違い（×1,000）を直していない"),
    ]
    # 独立の計算：ビット単位で求める
    bits = size_gb * 10 ** 9 * 8
    effective_bps = Fraction(rate_mbps * 10 ** 6) * eff
    t = bits / effective_bps
    log("A02: ビット単位で求めた転送時間", t, "秒／各式の値", [str(v) for _, v, _ in exprs])
    assert t == exprs[0][1] == 80
    assert len({v for _, v, _ in exprs}) == 4, "式の値が重複"
    # 数値を変えても、誤答の式が正答の式と同じ値にならない（数学的に同値でない）ことを確認
    rnd = random.Random(1203)
    for _ in range(500):
        g, r, e = rnd.randint(1, 50), rnd.choice([10, 50, 100, 400, 1000]), Fraction(rnd.randint(50, 95), 100)
        vals = [Fraction(g * 1000 * 8) / (r * e), Fraction(g * 1000) / (r * e), Fraction(g * 1000 * 8) * e / r, Fraction(g * 8) / (r * e)]
        assert vals[0] == Fraction(g * 10 ** 9 * 8) / (Fraction(r * 10 ** 6) * e)
        assert all(v != vals[0] for v in vals[1:])
    log("A02: 数値を変えた500通りで、正答の式がビット単位の計算と一致し、誤答の式は一致しないことを確認")
    items = place([(e[0], e[2]) for e in exprs], 0)
    q = common("D1203A02", "A", "テクノロジ", "ネットワーク（伝送時間）", "ファイルの転送時間を求める式を、単位の変換と伝送効率に注意して選ぶ",
               "立式", "〔W-A2〕練習1：単位変換を含む立式（バイト→ビット、G→M、伝送効率）。計算はさせない", 70)
    q["body"] = [
        P("3Gバイトのファイルを、回線速度400Mビット／秒の回線で転送する。回線の伝送効率は75％で、回線速度のうち75％だけがデータの転送に使えるものとする。"),
        P("転送にかかる時間（秒）を求める式として、適切なものはどれか。ここで、1Gバイト＝10⁹バイト、1Mビット＝10⁶ビットとする。"),
    ]
    finish(q, items, lambda v: {"text": v})
    b8, be, bk = lab(q, "バイトを"), lab(q, "伝送効率"), lab(q, "Gバイト")
    q["explanation"] = (
        "単位をそろえてから、転送時間＝データ量÷実際に使える速度 で式を立てる。"
        "データ量は 3Gバイト＝3×1,000Mバイト で、1バイト＝8ビットなので 3×1,000×8 Mビット。"
        "実際に使える速度は、回線速度に伝送効率を掛けた 400×0.75 Mビット／秒。"
        "したがって (3 × 1,000 × 8) ÷ (400 × 0.75) 秒。"
        f"{b8}は ×8 がなく、バイトのまま割っている。{be}は伝送効率をデータ量に掛けていて、効率が低いほど時間が短くなってしまう。"
        f"{bk}は Gバイトを Mビットに直すときの ×1,000 がない。"
        "〔検算〕ビット単位（3×10⁹×8 ÷ (400×10⁶×0.75)）で独立に求めた時間と正答の式の値が一致することを確認。数値を変えた500通りでも、誤答の3つの式は正答と同じ値にならないことを確認。"
    )
    q["explain"] = [TABLE(["手順", "内容", "単位"], [
        ["1", "3Gバイト → 3 × 1,000 Mバイト", "Mバイト"],
        ["2", "× 8 でビットに直す → 3 × 1,000 × 8", "Mビット"],
        ["3", "使える速度 → 400 × 0.75", "Mビット／秒"],
        ["4", "データ量 ÷ 使える速度", "秒"]], "式の組み立て")]
    return q


# ------------------------------------------------------------------ W-B1 指定の繰返しを終えた直後の状態
B1_DATA = [5, 2, 7, 4, 9, 5]
B1_K = 3
B1_CODE = (
    "○pickBoth(整数型の配列: data)\n"
    "  整数型: left, right\n"
    "  整数型の配列: order ← {}\n"
    "  left ← 1\n"
    "  right ← data の要素数\n"
    "  while (left ≦ right)\n"
    "    if (data[left] ≦ data[right])\n"
    "      order の末尾に data[left] の値を追加する\n"
    "      left ← left ＋ 1\n"
    "    else\n"
    "      order の末尾に data[right] の値を追加する\n"
    "      right ← right − 1\n"
    "    endif\n"
    "  endwhile"
)
# 手で追った各回の終了直後の状態（回, 比べた値の組, 取った値, left, right, order）
HAND_B1 = [
    (1, (5, 5), 5, 2, 6, [5]),
    (2, (2, 5), 2, 3, 6, [5, 2]),
    (3, (7, 5), 5, 3, 5, [5, 2, 5]),
    (4, (7, 9), 7, 4, 5, [5, 2, 5, 7]),
]


def sim_b1(data, strict=False):
    """1始まりの添字で再現。strict=True は ≦ を ＜ と読んだ場合。"""
    a = [None] + list(data)
    left, right, order, tr = 1, len(data), [], []
    it = 0
    while left <= right:
        it += 1
        pair = (a[left], a[right])
        if (a[left] < a[right]) if strict else (a[left] <= a[right]):
            took = a[left]; order.append(took); left += 1
        else:
            took = a[right]; order.append(took); right -= 1
        tr.append((it, pair, took, left, right, list(order)))
    return tr


def q_b1():
    tr = sim_b1(B1_DATA)
    log("B01: 追跡", tr)
    assert tr[:4] == HAND_B1, "手で追った状態とシミュレーションが一致しない"
    log("B01: 手で追った1〜4回目の状態とシミュレーションが一致")
    st = lambda t: (t[3], t[4], t[5])
    ok = st(tr[B1_K - 1])
    less = st(tr[B1_K - 2])
    more = st(tr[B1_K])
    strict = st(sim_b1(B1_DATA, strict=True)[B1_K - 1])
    log("B01: 3回目の直後", ok, "／2回目の直後", less, "／4回目の直後", more, "／≦を＜と読んだ3回目の直後", strict)
    assert len({json.dumps(v) for v in [ok, less, more, strict]}) == 4
    items = place([
        (ok, "正解"),
        (less, "2回目の繰返しを終えた直後の状態を答えた（1回少ない）"),
        (strict, "data[left] ≦ data[right] を ＜ と読み、等しいとき右端の値を取った"),
        (more, "4回目の繰返しを終えた直後の状態を答えた（1回多い）"),
    ], 3)
    q = common("D1203B01", "B", "アルゴリズムとプログラミング", "配列・繰返し", "配列の両端から小さいほうの値を取り出して並べる処理の、指定した回の直後の状態を求める",
               "追跡", "〔W-B1〕練習1：指定の繰返しを終えた直後の変数と配列（等しいときの分岐を含む）", 200)
    q["body"] = [
        P("手続 pickBoth は、整数型の配列 data の左端と右端の値を比べ、小さいほうの値を配列 order の末尾に追加して、その端を1つ内側へ進める。両端の値が等しいときは左端の値を取る。これを、まだ取っていない値がなくなるまで繰り返す。ここで、配列の要素番号は1から始まる。"),
        P(f"data が {{{', '.join(map(str, B1_DATA))}}} のときに pickBoth(data) を呼び出した。while 文の繰返しの処理を{B1_K}回終えた直後の left、right、order の組合せとして、正しいものはどれか。"),
        P("〔プログラム〕"),
        CODE(B1_CODE),
    ]
    q["choice_header"] = ["left", "right", "order"]
    finish(q, items, lambda v: {"cols": [str(v[0]), str(v[1]), "{" + ", ".join(map(str, v[2])) + "}"]})
    rows, l0, r0 = [], 1, len(B1_DATA)
    for it, p, tk, l, r, o in tr[:4]:
        rows.append([str(it), f"data[{l0}] ＝ {p[0]}、data[{r0}] ＝ {p[1]}", "左" if l != l0 else "右", str(tk), str(l), str(r), "{" + ", ".join(map(str, o)) + "}"])
        l0, r0 = l, r
    q["explanation"] = (
        "繰返しの1回ごとに、比べる2つの値・取った値・left と right・order を1行ずつ書いて追う。"
        "1回目は data[1] ＝ 5 と data[6] ＝ 5 が等しく、≦ が成り立つので左端の5を取り、left が2になる。"
        "2回目は data[2] ＝ 2 と data[6] ＝ 5 を比べ、左端の2を取って left が3になる。"
        "3回目は data[3] ＝ 7 と data[6] ＝ 5 を比べ、右端の5を取って right が5になる。"
        "したがって3回目を終えた直後は left ＝ 3、right ＝ 5、order ＝ {5, 2, 5}。"
        "「直後」は、その回の if 文の処理と left・right の更新をすべて終えた時点を指す。"
        "〔検算〕疑似言語を Python で再現して各回の状態を記録し、手で追った1〜4回目の状態と一致することを確認。誤答は、2回目・4回目の直後の状態と、≦ を ＜ と読んだ場合の3回目の直後の状態を、それぞれ再現したコードから求めた。"
    )
    q["explain"] = [TABLE(["回", "比べた値", "取った端", "取った値", "left", "right", "order（処理後）"],
                          rows[:B1_K], "追跡表（各行はその回の繰返しを終えた直後の状態。始めは left ＝ 1、right ＝ 6、order ＝ {}）")]
    return q


# ------------------------------------------------------------------ W-B2 キューから取り出し、条件に応じて戻す
B2_QUE = [4, 2, 6, 5, 7, 3]
B2_K = 5
B2_CODE = (
    "○arrange(整数型: k)\n"
    "  整数型: i, x\n"
    "  整数型: last ← 0\n"
    "  for (i を 1 から k まで 1 ずつ増やす)\n"
    "    x ← que.dequeue()\n"
    "    if (x ≧ last)\n"
    "      done の末尾に x を追加する\n"
    "      last ← x\n"
    "    else\n"
    "      que.enqueue(x)\n"
    "    endif\n"
    "  endfor"
)
# 手で追った各回の終了直後の状態（回, 取り出した値, 比べた last, 処理, 処理後の que, done, 処理後の last）
HAND_B2 = [
    (1, 4, 0, "done", [2, 6, 5, 7, 3], [4], 4),
    (2, 2, 4, "戻す", [6, 5, 7, 3, 2], [4], 4),
    (3, 6, 4, "done", [5, 7, 3, 2], [4, 6], 6),
    (4, 5, 6, "戻す", [7, 3, 2, 5], [4, 6], 6),
    (5, 7, 6, "done", [3, 2, 5], [4, 6, 7], 7),
    (6, 3, 7, "戻す", [2, 5, 3], [4, 6, 7], 7),
]


def sim_b2(que, k, front=False, no_update=False):
    q, done, last, tr = deque(que), [], 0, []
    for i in range(1, k + 1):
        x = q.popleft()
        cmp = last
        if x >= last:
            done.append(x)
            if not no_update:
                last = x
            act = "done"
        else:
            (q.appendleft if front else q.append)(x)
            act = "戻す"
        tr.append((i, x, cmp, act, list(q), list(done), last))
    return tr


def q_b2():
    tr = sim_b2(B2_QUE, 6)
    log("B02: 追跡", tr)
    assert tr == HAND_B2, "手で追った状態とシミュレーションが一致しない"
    log("B02: 手で追った1〜6回目の状態とシミュレーションが一致")
    ok = tr[B2_K - 1][4]
    less = tr[B2_K - 2][4]
    front = sim_b2(B2_QUE, B2_K, front=True)[-1][4]
    noupd = sim_b2(B2_QUE, B2_K, no_update=True)[-1][4]
    log("B02: 5回目の直後の que", ok, "／4回目の直後", less, "／戻す値を先頭に入れた", front, "／last を更新しない", noupd)
    assert len({json.dumps(v) for v in [ok, less, front, noupd]}) == 4
    items = place([
        (ok, "正解"),
        (front, "enqueue で戻した値がキューの先頭に入ると考えた"),
        (noupd, "done に追加したときに last を更新せず、基準を0のまま比べた"),
        (less, "4回目の繰返しを終えた直後の状態を答えた（1回少ない）"),
    ], 1)
    q = common("D1203B02", "B", "アルゴリズムとプログラミング", "キュー", "直前に並べた値を基準に、取り出した値を並べるかキューに戻すかを決める処理の、指定した回の直後の状態を求める",
               "追跡", "〔W-B2〕練習1：キューから取り出し、基準（処理とともに変わる）と比べて戻す処理の、指定した回の直後の状態", 200)
    q["body"] = [
        P("倉庫で、荷物の重さ（kg、正の整数）を到着順に待ち行列 que に格納している。手続 arrange は、先頭の荷物を取り出し、その重さが直前に配列 done に並べた荷物の重さ last 以上なら done の末尾に並べ、last をその重さにする。last より軽い荷物は、que の末尾に戻す。last の初期値は0である。"),
        P("待ち行列は Queue型 で表し、次の操作を使う。キューの中身は { } の中に先頭から末尾の順に書く。例えば {9, 1} は、先頭が 9、末尾が 1 である。手続 arrange を呼び出すときに que が空になることはない。"),
        TABLE(["操作", "説明"], [["que.enqueue(x)", "x をキューの末尾に追加する。"], ["que.dequeue()", "キューの先頭の値をキューから取り除き、その値を返す。"]], "Queue型の操作"),
        P(f"que が {{{', '.join(map(str, B2_QUE))}}}、done が {{}}（要素なし）のときに arrange({B2_K}) を呼び出した。{B2_K}回目の繰返しの処理を終えた直後の que の中身はどれか。"),
        P("〔プログラム〕"),
        CODE(B2_CODE),
    ]
    fmt = lambda v: {"text": "{" + ", ".join(map(str, v)) + "}"}
    finish(q, items, fmt)
    q["explanation"] = (
        "1回ごとに、取り出した値・比べた last・処理・処理後の que を1行ずつ書いて追う。比べる基準 last は、done に並べるたびに変わる。"
        "1回目は4を取り出し、4 ≧ 0 なので done へ（last ＝ 4）。2回目は2を取り出し、2 ＜ 4 なので末尾へ戻す。"
        "3回目は6を取り出し、6 ≧ 4 なので done へ（last ＝ 6）。4回目は5を取り出し、5 ＜ 6 なので末尾へ戻す。"
        "5回目は7を取り出し、7 ≧ 6 なので done へ（last ＝ 7）。5回目を終えた直後の que は {3, 2, 5}。"
        "〔検算〕疑似言語を Python で再現して各回の状態を記録し、手で追った1〜6回目の状態と一致することを確認。誤答は、戻す値を先頭に入れる・last を更新しない・4回目の直後、の各場合を再現したコードから求めた。"
    )
    q["explain"] = [TABLE(["回", "取り出した値", "比べた last", "処理", "処理後の que（先頭→末尾）", "done", "処理後の last"],
                          [[str(i), str(x), str(c), "done の末尾へ" if a == "done" else "que の末尾へ戻す", "{" + ", ".join(map(str, qq)) + "}", "{" + ", ".join(map(str, d)) + "}", str(l)]
                           for i, x, c, a, qq, d, l in tr[:B2_K]],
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
        "author": "GPTの計画に沿ってClaudeが作問・検算（弱点克服・第1弾1日目）",
        "goal": "弱点克服の1日目。科目Aは条件の境界と単位の変換、科目Bは指定した回の直後の状態とキューの出し入れを、1問ずつ確かめる。",
        "note": "弱点克服の練習問題です。科目Aと科目Bは別々のセットなので、別々の空き時間に受験できます。解説・復習の時間は受験時間に含みません。",
        "sets": [
            {"setId": f"daily-{ymd}-A01", "subject": "A", "title": "弱点克服 科目A 2問",
             "goal": "条件の境界（以上・超える）とただし書き、単位の変換を、読み落とさずに確かめる。",
             "advice": "条件は(1)・(2)・ただし書きを1つずつ確かめる。式の問題は計算せず、単位をそろえる手順で選ぶ。",
             "detail": "条件・境界の読み取り1問、単位変換を含む立式1問（新作）。",
             "limitSec": 180, "limitNote": "科目A本番の平均 90分÷60問＝1問90秒 × 2問", "questions": qa},
            {"setId": f"daily-{ymd}-B01", "subject": "B", "title": "弱点克服 科目B 2問",
             "goal": "指定した回を終えた直後の状態を、1回ずつ書きながら追う。",
             "advice": "1回ごとに、比べた値・取った値・処理後の状態を1行ずつ書く。指定の回で止める。",
             "detail": "配列の両端からの取出し1問、キューから取り出して条件で戻す処理1問（新作）。",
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
