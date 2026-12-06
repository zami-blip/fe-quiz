# -*- coding: utf-8 -*-
"""2026-12-08 の「今日の学習」セット（科目A 2問・科目B 2問）を生成し、検算する。

依頼：project-management mailbox/FE/GPT_to_Claude/20261206_003_daily_20261208_authoring.md（v1.0）
基点：fe-quiz main 90b101c7a5ae37bd2943e355c049fe2b159463bb

  A1 CPI の立式（類題）                   D1208A01（類題：D1207A02）
  A2 CIDR のアドレス範囲                  D1208A02（類題：D1113A01）
  B1 スタック処理の指定2回目の直後          D1208B01（新規）
  B2 配列の走査で最大値と位置の更新         D1208B02（新規）

検算
  ・A1：段階ごとの計算と式の値の一致、CPI ≠ 1 の500通りで誤答の式が正答と同値にならないこと。
  ・A2：Python の ipaddress で範囲を求めて照合し、誤答の型を再現した計算と照合。
  ・B1・B2：疑似言語を Python で再現した記録と、手で追った各回の状態（HAND_*）の照合。誤答はコードを1か所変えて再現。
実行: python3 -I tools/daily/build_20261208.py （リポジトリのルートで）
"""
import os, sys, json, random, ipaddress
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_20261114 as lib  # noqa: E402
from build_20261114 import P, CODE, TABLE, check_question  # noqa: E402
from build_20261203 import place, finish, lab  # noqa: E402

ROOT = lib.ROOT
OUT_DIR = lib.OUT_DIR
log = lib.log
DATE = "2026-12-08"


def common(qid, subject, field, cat, topic, skill, measures, sec, review_of):
    return {
        "id": qid, "version": 1, "subject": subject, "field": field, "cat": cat, "topic": topic,
        "skill": skill, "measures": measures, "difficulty": "標準", "expected_seconds": sec,
        "kind": "similar" if review_of else "new", "review_of": review_of, "related_to": None,
        "source_style": f"IPA本番形式準拠・オリジナル（{DATE} 新作）",
    }


def braces(v):
    return "{" + ", ".join(map(str, v)) + "}"


# ------------------------------------------------------------------ A1 CPI の立式（類題）
def q_a1():
    n_inst, cpi, hz = 8 * 10 ** 8, Fraction(3), 4 * 10 ** 9
    exprs = [
        ("8×10⁸ × 3 ÷ (4×10⁹)", Fraction(n_inst) * cpi / hz, "正解"),
        ("8×10⁸ ÷ 3 ÷ (4×10⁹)", Fraction(n_inst) / cpi / hz, "CPI（1命令当たりのクロック数）で割った"),
        ("8×10⁸ × 3 × (4×10⁹)", Fraction(n_inst) * cpi * hz, "総クロック数に、1秒当たりのクロック数を掛けた（割るべきところ）"),
        ("8×10⁸ ÷ (4×10⁹)", Fraction(n_inst) / hz, "CPI を使わず、命令数をそのままクロック数とした"),
    ]
    clocks = n_inst * cpi
    t = clocks / hz
    log("A01: 総クロック数", clocks, "／実行時間", t, "秒／各式の値", [str(v) for _, v, _ in exprs])
    assert t == exprs[0][1] == Fraction(3, 5)
    assert len({v for _, v, _ in exprs}) == 4
    rnd = random.Random(1208)
    for _ in range(500):
        n, c, h = rnd.randint(1, 90) * 10 ** 7, Fraction(rnd.randint(11, 60), 10), rnd.randint(1, 40) * 10 ** 8
        ok = Fraction(n) * c / h
        vals = [Fraction(n) * c / h, Fraction(n) / c / h, Fraction(n) * c * h, Fraction(n) / h]
        assert vals[0] == ok and all(v != ok for v in vals[1:])
    log("A01: CPI ≠ 1 の数値500通りで、正答の式が段階ごとの計算と一致し、誤答の式は一致しないことを確認")
    items = place([(e[0], e[2]) for e in exprs], 2)
    q = common("D1208A01", "A", "テクノロジ", "コンピュータ構成（CPU の性能）", "画像の圧縮処理の命令数・平均 CPI・1秒当たりのクロック数から、実行時間（秒）を求める式を選ぶ",
               "立式", "CPU 性能の立式（D1207A02 の類題・数値と題材を変更）：命令数 → 総クロック数 → 秒。計算はさせない", 80, "D1207A02")
    q["body"] = [
        P("ある画像の圧縮処理では、8×10⁸ 個の命令が実行される。この処理を実行する CPU の平均 CPI（1命令の実行に必要な平均クロック数）は3で、クロックは1秒当たり 4×10⁹ 回である。"),
        P("この圧縮処理の実行時間（秒）を求める式として、適切なものはどれか。ここで、命令の実行以外にかかる時間は考えないものとする。"),
    ]
    finish(q, items, lambda v: {"text": v})
    b, c, d = lab(q, "CPI（"), lab(q, "総クロック数に"), lab(q, "CPI を使わず")
    q["explanation"] = (
        "命令数 → 総クロック数 → 秒 の順に、単位を付けて求める。"
        "総クロック数＝命令数 × CPI＝8×10⁸（命令）× 3（クロック／命令）で、単位は「クロック」。"
        "実行時間＝総クロック数 ÷ 1秒当たりのクロック数＝8×10⁸ × 3 ÷ (4×10⁹)（クロック ÷ クロック／秒）で、単位は「秒」。"
        f"{b}は CPI で割っていて、1命令に必要なクロック数が増えるほど時間が短くなってしまう。"
        f"{c}は1秒当たりのクロック数を掛けていて、単位が秒にならない。{d}は CPI を使っておらず、1命令が1クロックで終わるとしている。"
        "〔検算〕命令数×CPI で総クロック数を求め、1秒当たりのクロック数で割った値と、正答の式の値が一致することを確認。CPI が1でない数値500通りでも、誤答の3つの式は正答と同じ値にならないことを確認。"
    )
    q["explain"] = [TABLE(["段階", "式", "単位"], [
        ["命令数", "8×10⁸", "命令"],
        ["総クロック数", "8×10⁸ × 3", "クロック（命令 × クロック／命令）"],
        ["実行時間", "8×10⁸ × 3 ÷ (4×10⁹)", "秒（クロック ÷ クロック／秒）"]], "命令数 → 総クロック数 → 秒")]
    return q


# ------------------------------------------------------------------ A2 CIDR のアドレス範囲
A2_ADDR = "192.168.10.70"
A2_PREFIX = 27


def q_a2():
    net = ipaddress.ip_network(f"{A2_ADDR}/{A2_PREFIX}", strict=False)
    lo, hi = net.network_address, net.broadcast_address
    log("A02: ipaddress", net, "／範囲", lo, "〜", hi, "／アドレス数", net.num_addresses)
    # 独立の計算：最後のオクテットをブロックの大きさ（2^(32−27)＝32）で切り捨てる
    size = 2 ** (32 - A2_PREFIX)
    last = int(A2_ADDR.split(".")[-1])
    base = last // size * size
    assert (base, base + size - 1) == (int(str(lo).split(".")[-1]), int(str(hi).split(".")[-1])) == (64, 95)
    rng = lambda a, b: f"192.168.10.{a} 〜 192.168.10.{b}"
    ok = rng(base, base + size - 1)
    add = rng(last, last + size - 1)                      # 元のアドレスからブロックの大きさ分を数えた
    p28 = ipaddress.ip_network(f"{A2_ADDR}/28", strict=False)  # ブロックの大きさを16とした（/28 と取り違え）
    s28 = rng(int(str(p28.network_address).split(".")[-1]), int(str(p28.broadcast_address).split(".")[-1]))
    nxt = rng(base + size, base + 2 * size - 1)           # 隣のブロック
    log("A02: 正", ok, "／元のアドレスから数えた", add, "／/28 と取り違え", s28, "／隣のブロック", nxt)
    assert s28 == rng(64, 79) and len({ok, add, s28, nxt}) == 4
    assert ipaddress.ip_address(A2_ADDR) not in ipaddress.ip_network("192.168.10.96/27")
    items = place([
        (ok, "正解"),
        (add, "ネットワークの先頭でなく、与えられたアドレス（.70）からブロックの大きさ分を数えた"),
        (s28, "ブロックの大きさを16（/28 の場合）とした"),
        (nxt, "隣のブロック（.70 を含まない範囲）を選んだ"),
    ], 1)
    q = common("D1208A02", "A", "テクノロジ", "ネットワーク（CIDR）", "CIDR 表記のアドレスから、それが属するネットワークのアドレス範囲を選ぶ",
               "計算", "CIDR：プレフィックス長からブロックの大きさを求め、アドレスが属するブロックの先頭と末尾を求める", 80, "D1113A01")
    q["body"] = [
        P(f"IPv4 アドレス {A2_ADDR}/{A2_PREFIX} が属するネットワークについて、ネットワークアドレスからブロードキャストアドレスまでのアドレス範囲として、適切なものはどれか。"),
    ]
    finish(q, items, lambda v: {"text": v})
    a, b, c = lab(q, "ネットワークの先頭"), lab(q, "ブロックの大きさを16"), lab(q, "隣のブロック")
    q["explanation"] = (
        f"/{A2_PREFIX} は、先頭の {A2_PREFIX} ビットがネットワーク部で、残り {32 - A2_PREFIX} ビットがホスト部。"
        f"1つのネットワーク（ブロック）に含まれるアドレスの数は 2^{32 - A2_PREFIX}＝{size}個。"
        f"第4オクテットは0から{size}ずつ区切られるので、ブロックは 0〜31、32〜63、64〜95、96〜127、…。"
        f"{last} は 64〜95 のブロックに入る。ネットワークアドレスは 192.168.10.64、ブロードキャストアドレスは 192.168.10.95。"
        f"{a}は、与えられたアドレス {last} から{size}個を数えていて、ブロックの区切りに合っていない。{b}はブロックの大きさを16（/28）としている。{c}は {last} を含まない隣のブロック。"
        "〔検算〕Python の ipaddress モジュールで 192.168.10.70/27 のネットワークを求め、範囲が 192.168.10.64〜192.168.10.95 であることを確認。第4オクテットを32で切り捨てて求めた範囲とも一致。誤答の3つは、それぞれの誤りの型を再現した計算から求めた。"
    )
    q["explain"] = [TABLE(["手順", "内容"], [
        ["1", f"ホスト部のビット数：32 − {A2_PREFIX} ＝ {32 - A2_PREFIX}"],
        ["2", f"ブロックの大きさ：2^{32 - A2_PREFIX} ＝ {size}"],
        ["3", f"{last} を含むブロック：{last} ÷ {size} の商 {last // size} → 先頭 {base}"],
        ["4", f"範囲：192.168.10.{base}（ネットワーク）〜 192.168.10.{base + size - 1}（ブロードキャスト）"]], "アドレス範囲の求め方")]
    return q


# ------------------------------------------------------------------ B1 スタック処理の指定2回目の直後
B1_DATA = [4, 6, 3, 5, 2]
B1_K = 2
B1_CODE = (
    "○keepLarger(整数型の配列: data)\n"
    "  整数型: i, x\n"
    "  for (i を 1 から data の要素数 まで 1 ずつ増やす)\n"
    "    x ← data[i]\n"
    "    while (stack.isEmpty() が false and stack.top() ＜ x)\n"
    "      stack.pop()\n"
    "    endwhile\n"
    "    stack.push(x)\n"
    "  endfor"
)
HAND_B1 = [  # 回＝i, x, 取り出した値の列, 処理後のスタック（底→頂上）
    (1, 4, [], [4]),
    (2, 6, [4], [6]),
    (3, 3, [], [6, 3]),
    (4, 5, [3], [6, 5]),
    (5, 2, [], [6, 5, 2]),
]


def sim_b1(data, reverse=False):
    st, tr = [], []
    for i, x in enumerate(data, 1):
        popped = []
        while st and ((st[-1] > x) if reverse else (st[-1] < x)):
            popped.append(st.pop())
        st.append(x)
        tr.append((i, x, popped, list(st)))
    return tr


def q_b1():
    tr = sim_b1(B1_DATA)
    log("B01: 追跡", tr)
    assert tr == HAND_B1, "手で追った状態とシミュレーションが一致しない"
    log("B01: 手で追った1〜5回目の状態とシミュレーションが一致")
    ok, first, third = tr[B1_K - 1][3], tr[B1_K - 2][3], tr[B1_K][3]
    rev = sim_b1(B1_DATA, reverse=True)[B1_K - 1][3]
    log("B01: 2回目の直後", ok, "／1回目", first, "／3回目", third, "／比較の向きを逆にした", rev)
    assert len({json.dumps(v) for v in [ok, first, third, rev]}) == 4
    items = place([
        (ok, "正解"),
        (first, "1回目の繰返しを終えた直後の状態を答えた（早く止めた）"),
        (rev, "比較の向きを逆にし、top() が x より大きいときに取り出すとした（2回目は取り出さずに積んだ）"),
        (third, "3回目の繰返しを終えた直後の状態を答えた（1回先まで進めた）"),
    ], 3)
    q = common("D1208B01", "B", "アルゴリズムとプログラミング", "スタック", "新しい値より小さい値をスタックから取り出してから積む処理の、2回目を終えた直後のスタックを求める",
               "追跡", "スタック：指定した回（2回目）の直後の状態。1回の中で pop と push が両方起こる", 150, None)
    q["body"] = [
        P("手続 keepLarger は、整数型の配列 data の値を先頭から順に1つずつ取り出し、スタック stack の頂上の値がその値より小さい間は頂上の値を取り除いてから、その値をスタックに積む。stack は大域変数で、呼出し時は空である。ここで、配列の要素番号は1から始まる。"),
        P("スタックは Stack型 で表し、次の操作を使う。スタックの中身は { } の中に底から頂上の順に書く。例えば {9, 1} は、底が 9、頂上が 1 である。"),
        TABLE(["操作", "説明"], [
            ["stack.push(x)", "x をスタックの頂上に積む。"],
            ["stack.pop()", "スタックの頂上の値を取り除き、その値を返す。"],
            ["stack.top()", "スタックの頂上の値を返す（取り除かない）。"],
            ["stack.isEmpty()", "スタックが空なら true、そうでなければ false を返す。"]], "Stack型の操作"),
        P("while 文の条件の and は、左の条件が false のときは右の条件を評価しない。"),
        P(f"data が {braces(B1_DATA)} のときに keepLarger(data) を呼び出した。for 文の繰返しの処理を{B1_K}回終えた直後のスタックの中身はどれか。"),
        P("〔プログラム〕"),
        CODE("大域: Stack型: stack ← 空のスタック\n\n" + B1_CODE),
    ]
    finish(q, items, lambda v: {"text": braces(v)})
    q["explanation"] = (
        "1回ごとに、取り出した x・スタックから取り除いた値・処理後のスタックを1行ずつ書き、2回目の行で止める。"
        "1回目は x ＝ 4。スタックは空なので何も取り除かず、4を積んで {4}。"
        "2回目は x ＝ 6。頂上の4は6より小さいので取り除き、スタックが空になったので while 文を終えて6を積む。{6}。ここが答え。"
        "3回目以降は指定より先の状態で、答えには使わない。"
        "〔検算〕疑似言語を Python で再現して各回の状態を記録し、手で追った1〜5回目の状態と一致することを確認。誤答は、1回目・3回目の直後の状態と、比較の向きを逆にした場合の2回目の直後の状態を、それぞれ再現したコードから求めた。"
    )
    q["explain"] = [TABLE(["回（i）", "x", "取り除いた値", "処理後のスタック（底→頂上）", "指定の回"],
                          [[str(i), str(x), "、".join(map(str, p)) if p else "なし", braces(s),
                            "◀ 2回目の直後（答え）" if i == B1_K else ("指定より先" if i > B1_K else "")] for i, x, p, s in tr],
                          "追跡表（各行はその回の繰返しを終えた直後の状態）")]
    return q


# ------------------------------------------------------------------ B2 配列の走査で最大値と位置の更新
B2_DATA = [7, 3, 9, 4, 9, 6]
B2_CODE = (
    "○findMax(整数型の配列: a)\n"
    "  整数型: i\n"
    "  整数型: maxV ← a[1]\n"
    "  整数型: pos ← 1\n"
    "  for (i を 2 から a の要素数 まで 1 ずつ増やす)\n"
    "    if (a[i] ＞ maxV)\n"
    "      maxV ← a[i]\n"
    "      pos ← i\n"
    "    endif\n"
    "  endfor"
)
HAND_B2 = [  # i, a[i], 更新したか, maxV, pos
    (2, 3, False, 7, 1),
    (3, 9, True, 9, 3),
    (4, 4, False, 9, 3),
    (5, 9, False, 9, 3),
    (6, 6, False, 9, 3),
]


def sim_b2(a, ge=False, no_pos=False):
    A = [None] + list(a)
    maxV, pos, tr = A[1], 1, []
    for i in range(2, len(a) + 1):
        up = A[i] >= maxV if ge else A[i] > maxV
        if up:
            maxV = A[i]
            if not no_pos:
                pos = i
        tr.append((i, A[i], up, maxV, pos))
    return tr


def q_b2():
    tr = sim_b2(B2_DATA)
    log("B02: 追跡", tr)
    assert tr == HAND_B2, "手で追った状態とシミュレーションが一致しない"
    ok = (tr[-1][3], tr[-1][4])
    assert ok == (max(B2_DATA), B2_DATA.index(max(B2_DATA)) + 1) == (9, 3)
    ge = sim_b2(B2_DATA, ge=True)[-1][3:]
    zero = (ok[0], ok[1] - 1)
    nopos = sim_b2(B2_DATA, no_pos=True)[-1][3:]
    log("B02: 終了後 (maxV, pos)", ok, "／＞ を ≧ と読んだ", ge, "／要素番号を0から数えた", zero, "／pos を更新しなかった", nopos)
    assert len({ok, tuple(ge), zero, tuple(nopos)}) == 4
    items = place([
        (ok, "正解"),
        (tuple(ge), "a[i] ＞ maxV を ≧ と読み、同じ最大値が後に出たときにも pos を更新した"),
        (zero, "要素番号を0から数えた"),
        (tuple(nopos), "maxV だけを更新し、pos を更新しなかった"),
    ], 0)
    q = common("D1208B02", "B", "アルゴリズムとプログラミング", "配列の走査（最大値と位置）", "配列を先頭から走査して最大値とその位置を求める処理で、同じ最大値が2回現れるときの結果を求める",
               "追跡", "最大値と位置の更新：添字の起点、比較条件（＞）と同じ値の扱い、値と位置を別々に追う", 150, None)
    q["body"] = [
        P("手続 findMax は、整数型の配列 a を先頭から走査し、最大の値を maxV に、その値がある要素番号を pos に求める。最大の値が複数あるときは、最も前にある要素番号を pos とする。ここで、配列の要素番号は1から始まる。"),
        P(f"a が {braces(B2_DATA)} のときに findMax(a) を呼び出した。繰返しを終えた後の maxV と pos の値の組合せとして、正しいものはどれか。"),
        P("〔プログラム〕"),
        CODE(B2_CODE),
    ]
    q["choice_header"] = ["maxV", "pos"]
    finish(q, items, lambda v: {"cols": [str(v[0]), str(v[1])]})
    q["explanation"] = (
        "1回ごとに、i・a[i]・a[i] ＞ maxV が成り立つか・maxV・pos を1行ずつ書く。maxV（値）と pos（要素番号）は別の列に書く。"
        "始めは maxV ＝ a[1] ＝ 7、pos ＝ 1。i ＝ 2 は 3 ＞ 7 が成り立たない。i ＝ 3 は 9 ＞ 7 が成り立つので maxV ＝ 9、pos ＝ 3。"
        "i ＝ 5 の a[5] ＝ 9 は maxV と等しいが、条件は「＞」なので更新しない。このため、同じ最大値のうち前にある要素番号3が残る。"
        "終了後は maxV ＝ 9、pos ＝ 3。"
        "〔検算〕疑似言語を Python で再現して各回の状態を記録し、手で追った状態と一致することを確認。結果は、定義どおりに求めた最大値と最初の位置とも一致。誤答は、＞ を ≧ とした場合・要素番号を0から数えた場合・pos を更新しなかった場合を、それぞれ再現した計算から求めた。"
    )
    q["explain"] = [TABLE(["i", "a[i]", "a[i] ＞ maxV", "処理後の maxV", "処理後の pos"],
                          [[str(i), str(x), "成り立つ（更新）" if u else ("成り立たない（等しい）" if x == m else "成り立たない"), str(m), str(p)] for i, x, u, m, p in tr],
                          "追跡表（始めは maxV ＝ 7、pos ＝ 1。各行はその回の繰返しを終えた直後の状態）")]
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
        "author": "GPTの作問依頼 v1.0（20261206_003）に沿ってClaudeが作問・検算",
        "goal": "CPU 性能の立式を数値と題材を変えて確かめ、CIDR のアドレス範囲、スタックの指定回の状態、最大値と位置の更新を練習する。",
        "note": "科目Aと科目Bは別々のセットなので、別々の空き時間に受験できます。解説・復習の時間は受験時間に含みません。",
        "sets": [
            {"setId": f"daily-{ymd}-A01", "subject": "A", "title": "科目A 2問",
             "goal": "単位を書き添えて式を選ぶ。CIDR はブロックの大きさから範囲を求める。",
             "advice": "式は単位が消えるかどうかで、掛けるか割るかを決める。CIDR は 2^(32−プレフィックス長) でブロックの大きさを出す。",
             "detail": "CPU の実行時間の立式1問、CIDR のアドレス範囲1問。",
             "limitSec": 180, "limitNote": "科目A本番の平均 90分÷60問＝1問90秒 × 2問", "questions": qa},
            {"setId": f"daily-{ymd}-B01", "subject": "B", "title": "科目B 2問",
             "goal": "スタックは指定した回の行で止める。最大値は値と位置を別々に追う。",
             "advice": "回ごとに1行書く。1問目に5分かけたら保留して2問目へ。",
             "detail": "スタックの指定回の状態1問、最大値と位置の更新1問。",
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
