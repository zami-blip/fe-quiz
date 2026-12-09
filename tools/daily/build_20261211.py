# -*- coding: utf-8 -*-
"""2026-12-11 の「今日の学習」セット（科目A 2問・科目B 2問）を生成し、検算する。

依頼：project-management mailbox/FE/GPT_to_Claude/20261210_001_daily_20261211_authoring.md（v1.0）
基点：fe-quiz main b2b3090dc90e4287f8c5618321f0d53c0e2340af
目的：公式の自力適用と、指定範囲（どこから・どこまで・何を）の読み取り。

  A1 CPU 性能の数値計算（式を示さない）         D1211A01（類題：D1210A02）
  A2 CIDR の間隔反復（ブロードキャストアドレス）  D1211A02（類題：D1208A02）
  B1 配列更新（2要素更新・更新後の値の参照）      D1211B01（類題：D1210B02）
  B2 逆ポーランド記法のスタック（途中から開始）    D1211B02（新規）

検算：段階計算・ipaddress・誤答の再現・手で追った状態との照合。
実行: python3 -I tools/daily/build_20261211.py （リポジトリのルートで）
"""
import os, sys, json, ipaddress
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_20261114 as lib  # noqa: E402
from build_20261114 import P, CODE, TABLE, check_question  # noqa: E402
from build_20261203 import place, finish, lab  # noqa: E402
from build_20261209 import ms, braces  # noqa: E402

ROOT = lib.ROOT
OUT_DIR = lib.OUT_DIR
log = lib.log
DATE = "2026-12-11"
B_ADVICE = "解く前に「どこから・どこまで・何を答えるか」をメモし、指定の回（指定の字句）の行で止める。1問に5分かけても答えが決まらないときは、仮に選ぶか保留して次の問題へ進み、最後に未回答の問題を残さない。"


def common(qid, subject, field, cat, topic, skill, measures, sec, review_of):
    return {
        "id": qid, "version": 1, "subject": subject, "field": field, "cat": cat, "topic": topic,
        "skill": skill, "measures": measures, "difficulty": "標準", "expected_seconds": sec,
        "kind": "similar" if review_of else "new", "review_of": review_of, "related_to": None,
        "source_style": f"IPA本番形式準拠・オリジナル（{DATE} 新作）",
    }


# ------------------------------------------------------------------ A1 CPU 性能の数値計算
def q_a1():
    n, cpi, hz = 9 * 10 ** 7, Fraction(4), 3 * 10 ** 9
    sec = n * cpi / hz
    t_ms = sec * 1000
    log("A01: 総クロック数", n * cpi, "／秒", sec, "／ミリ秒", t_ms)
    assert t_ms == 120
    vals = [
        (t_ms, "正解"),
        (Fraction(n) / hz * 1000, "CPI を使わず、命令数をそのままクロック数とした（CPI の欠落）"),
        (Fraction(n) / cpi / hz * 1000, "CPI で割った（掛けるべきところ。乗除の取り違え）"),
        (sec, "秒で求めた値をそのままミリ秒とした（1,000倍していない。換算の誤り）"),
    ]
    log("A01: 選択肢の値（ミリ秒）", [str(v) for v, _ in vals])
    assert len({v for v, _ in vals}) == 4
    items = place([(ms(v), why) for v, why in vals], 0)
    q = common("D1211A01", "A", "テクノロジ", "コンピュータ構成（CPU の性能）", "命令数・CPI・クロック周波数から、プログラムの実行時間をミリ秒で求める（式は示さない）",
               "計算", "CPU 性能の数値計算：命令数・CPI・周波数を自分で組み合わせる。誤答は CPI の欠落・乗除・単位換算を区別", 80, "D1210A02")
    q["body"] = [
        P("クロック周波数が3GHzの CPU で、あるプログラムを実行する。このプログラムで実行される命令は 9×10⁷ 個で、CPI は4である。このプログラムの実行時間は何ミリ秒か。"),
        P("ここで、CPI は1命令の実行に必要な平均クロック数とし、命令の実行以外にかかる時間は考えないものとする。"),
    ]
    finish(q, items, lambda v: {"text": v})
    b, c, d = lab(q, "CPI を使わず"), lab(q, "CPI で割った"), lab(q, "秒で求めた")
    q["explanation"] = (
        "CPI が4なので、1命令に4クロックかかる。総クロック数＝9×10⁷ × 4＝3.6×10⁸ クロック。"
        "3GHz は1秒当たり 3×10⁹ クロックなので、実行時間＝3.6×10⁸ ÷ (3×10⁹)＝0.12秒。0.12 × 1,000＝120ミリ秒。"
        f"{b}は CPI を掛けていない（1命令1クロックとしている）。{c}は CPI で割っている。{d}は0.12秒をミリ秒に直していない。"
        "〔検算〕分数（Fraction）で段階ごとに計算し、120ミリ秒を確認。誤答の3つは、CPI の欠落・CPI で割る・ミリ秒に直さない、の各計算を再現した値と一致することを確認。"
    )
    q["explain"] = [TABLE(["段階", "式", "値と単位"], [
        ["総クロック数", "9×10⁷ × 4", "3.6×10⁸ クロック"],
        ["実行時間（秒）", "3.6×10⁸ ÷ (3×10⁹)", "0.12 秒"],
        ["実行時間（ミリ秒）", "0.12 × 1,000", "120 ミリ秒"]], "命令数 → 総クロック数 → 秒 → ミリ秒")]
    return q


# ------------------------------------------------------------------ A2 CIDR（ブロードキャストアドレス）
A2_ADDR, A2_PREFIX = "172.16.5.200", 28


def q_a2():
    net = ipaddress.ip_network(f"{A2_ADDR}/{A2_PREFIX}", strict=False)
    size = 2 ** (32 - A2_PREFIX)
    last = int(A2_ADDR.split(".")[-1])
    base = last // size * size
    bc = str(net.broadcast_address)
    log("A02: ipaddress", net, "／ブロードキャスト", bc, "／ブロックの大きさ", size)
    assert bc == f"172.16.5.{base + size - 1}" == "172.16.5.207"
    ok = bc
    netaddr = str(net.network_address)                                       # ネットワークアドレスと取り違え
    from_addr = f"172.16.5.{last + size - 1}"                                # 与えられたアドレスから数えた
    p27 = str(ipaddress.ip_network(f"{A2_ADDR}/27", strict=False).broadcast_address)  # /27 と取り違え
    log("A02: 正", ok, "／ネットワークアドレス", netaddr, "／元のアドレスから数えた", from_addr, "／/27", p27)
    assert len({ok, netaddr, from_addr, p27}) == 4
    items = place([
        (ok, "正解"),
        (netaddr, "ブロードキャストアドレスでなく、ネットワークアドレス（ブロックの先頭）を選んだ"),
        (from_addr, "ブロックの先頭でなく、与えられたアドレス（.200）からブロックの大きさ分を数えた"),
        (p27, "ブロックの大きさを32（/27 の場合）とした"),
    ], 3)
    q = common("D1211A02", "A", "テクノロジ", "ネットワーク（CIDR）", "CIDR 表記のアドレスが属するネットワークのブロードキャストアドレスを求める",
               "計算", "CIDR の間隔反復：ブロックの大きさ、属するブロックの先頭と末尾（D1208A02 と別のアドレス・プレフィックス長・問い方）", 80, "D1208A02")
    q["body"] = [P(f"IPv4 アドレス {A2_ADDR}/{A2_PREFIX} が属するネットワークのブロードキャストアドレスはどれか。")]
    finish(q, items, lambda v: {"text": v})
    a, b, c = lab(q, "ブロードキャストアドレスでなく"), lab(q, "ブロックの先頭でなく"), lab(q, "ブロックの大きさを32")
    q["explanation"] = (
        f"/{A2_PREFIX} はホスト部が {32 - A2_PREFIX} ビットなので、1つのブロックは 2^{32 - A2_PREFIX}＝{size}個のアドレス。"
        f"第4オクテットは {size} ずつ、…、176〜191、192〜207、208〜223、…と区切られる。{last} は 192〜207 のブロックに入る。"
        "ブロードキャストアドレスはブロックの末尾なので 172.16.5.207。"
        f"{a}はブロックの先頭（ネットワークアドレス）。{b}は {last} から{size}個を数えていて、ブロックの区切りに合っていない。{c}は /27（32個ずつ）の区切りで求めている。"
        "〔検算〕Python の ipaddress モジュールで 172.16.5.200/28 のブロードキャストアドレスを求め、172.16.5.207 であることを確認。第4オクテットを16で切り捨てて求めた値とも一致。誤答の3つは、それぞれの誤りの型を再現した計算から求めた。"
    )
    q["explain"] = [TABLE(["手順", "内容"], [
        ["1", f"ホスト部のビット数：32 − {A2_PREFIX} ＝ {32 - A2_PREFIX}"],
        ["2", f"ブロックの大きさ：2^{32 - A2_PREFIX} ＝ {size}"],
        ["3", f"{last} を含むブロック：{last} ÷ {size} の商 {last // size} → 先頭 {base}、末尾 {base + size - 1}"],
        ["4", f"ブロードキャストアドレス：172.16.5.{base + size - 1}"]], "ブロードキャストアドレスの求め方")]
    return q


# ------------------------------------------------------------------ B1 配列更新（2要素更新・更新後の値の参照）
B1_DATA = [2, 5, 4, 3, 6]
B1_LOW = 4
B1_K = 3
B1_CODE = (
    "○refill(整数型の配列: stock, 整数型: low)\n"
    "  整数型: i, need\n"
    "  for (i を 1 から stock の要素数 − 1 まで 1 ずつ増やす)\n"
    "    if (stock[i] ＜ low)\n"
    "      need ← low − stock[i]\n"
    "      stock[i] ← low\n"
    "      stock[i ＋ 1] ← stock[i ＋ 1] − need\n"
    "    endif\n"
    "  endfor"
)
HAND_B1 = [  # 回＝i, 比べた stock[i], 補充した量, 処理後の stock
    (1, 2, 2, [4, 3, 4, 3, 6]),
    (2, 3, 1, [4, 4, 3, 3, 6]),
    (3, 3, 1, [4, 4, 4, 2, 6]),
    (4, 2, 2, [4, 4, 4, 4, 4]),
]


def sim_b1(data, low, original=False):
    S = [None] + list(data)
    O = list(S)
    tr = []
    for i in range(1, len(data)):
        cur = O[i] if original else S[i]
        need = 0
        if cur < low:
            need = low - cur
            S[i] = low
            S[i + 1] = S[i + 1] - need
        tr.append((i, cur, need, S[1:]))
    return tr


def q_b1():
    tr = sim_b1(B1_DATA, B1_LOW)
    log("B01: 追跡", tr)
    assert tr == HAND_B1, "手で追った状態とシミュレーションが一致しない"
    log("B01: 手で追った1〜4回目の状態とシミュレーションが一致")
    ok, final, less = tr[B1_K - 1][3], tr[-1][3], tr[B1_K - 2][3]
    orig = sim_b1(B1_DATA, B1_LOW, original=True)[B1_K - 1][3]
    log("B01: 3回目の直後", ok, "／全処理の終了時", final, "／2回目", less, "／呼出し時の値で判定した", orig)
    assert len({json.dumps(v) for v in [ok, final, less, orig]}) == 4
    assert final != tr[B1_K][3] or len(tr) == B1_K + 1
    items = place([
        (ok, "正解"),
        (final, "全処理が終わった後（4回目の直後）の状態を答えた（指定の回で止めていない）"),
        (orig, "前の回で減らした stock[i] ではなく、呼出し時の値で判定・補充した（更新後の値を参照していない）"),
        (less, "2回目の繰返しを終えた直後の状態を答えた（早く止めた）"),
    ], 1)
    q = common("D1211B01", "B", "アルゴリズムとプログラミング", "配列の更新・条件分岐", "下限に足りない在庫を補充し、不足分を次の店舗から融通する処理の、3回目を終えた直後の配列を求める",
               "追跡", "配列更新の類題：1回で2つの要素を書き換え、前の回で書き換えた値を次の判定に使う。全4回のうち3回目の直後", 180, "D1210B02")
    q["body"] = [
        P("配列 stock には、店舗1から順に、各店舗の在庫数が入っている。手続 refill は、店舗1から順に、在庫数が下限 low を下回っていれば、不足分 need を次の店舗から融通して下限まで補充する。ここで、配列の要素番号は1から始まる。"),
        P(f"stock が {braces(B1_DATA)}、low が {B1_LOW} のときに refill(stock, low) を呼び出した。for 文の繰返しの処理を{B1_K}回終えた直後の stock の中身はどれか。"),
        P("〔プログラム〕"),
        CODE(B1_CODE),
    ]
    finish(q, items, lambda v: {"text": braces(v)})
    q["explanation"] = (
        "1回ごとに、i・比べる stock[i]・補充した量・処理後の stock を1行ずつ書き、3回目の行で止める。stock[i] は、前の回で書き換えた後の値を使う。"
        "1回目（i ＝ 1）：2 ＜ 4 なので need ＝ 2。stock[1] を4にし、stock[2] を 5 − 2 ＝ 3 にする。{4, 3, 4, 3, 6}。"
        "2回目（i ＝ 2）：stock[2] は1回目で3に減っている。3 ＜ 4 なので need ＝ 1。stock[2] を4にし、stock[3] を 4 − 1 ＝ 3 にする。{4, 4, 3, 3, 6}。"
        "3回目（i ＝ 3）：stock[3] は2回目で3に減っている。3 ＜ 4 なので need ＝ 1。stock[3] を4にし、stock[4] を 3 − 1 ＝ 2 にする。{4, 4, 4, 2, 6}。ここが答え。"
        "4回目は指定より先の処理で、答えには使わない。"
        "〔検算〕疑似言語を Python で再現して各回の状態を記録し、手で追った1〜4回目の状態と一致することを確認。誤答は、全処理の終了時（4回目の直後）・2回目の直後の状態と、呼出し時の値で判定した場合の3回目の直後の状態を、それぞれ再現したコードから求めた。"
    )
    q["explain"] = [TABLE(["回（i）", "比べた stock[i]", "補充した量 need", "処理後の stock", "指定の回"],
                          [[str(i), str(c), str(n) if n else "なし", braces(v), "◀ 3回目の直後（答え）" if i == B1_K else ("指定より先（全処理の終了）" if i > B1_K else "")]
                           for i, c, n, v in tr], "追跡表（各行はその回の繰返しを終えた直後の状態）")]
    return q


# ------------------------------------------------------------------ B2 逆ポーランド記法のスタック（途中から開始）
TOKENS = ["9", "3", "÷", "7", "2", "−", "×", "4", "＋"]
B2_FROM = 5   # ここまで処理した状態を提示
B2_TO = 7     # この字句を処理した直後を問う
OPS = {"＋": lambda a, b: a + b, "−": lambda a, b: a - b, "×": lambda a, b: a * b, "÷": lambda a, b: a // b}
B2_CODE = (
    "○evaluate(文字列型の配列: tokens)\n"
    "  整数型: i, a, b\n"
    "  for (i を 1 から tokens の要素数 まで 1 ずつ増やす)\n"
    "    if (tokens[i] が数を表す)\n"
    "      stack.push(tokens[i] が表す整数)\n"
    "    else\n"
    "      b ← stack.pop()\n"
    "      a ← stack.pop()\n"
    "      stack.push(a を左、b を右の被演算子として tokens[i] の演算を行った結果)\n"
    "    endif\n"
    "  endfor"
)
HAND_B2 = [  # 処理した字句の番号, 字句, 処理後のスタック（底→頂上）
    (1, "9", [9]), (2, "3", [9, 3]), (3, "÷", [3]), (4, "7", [3, 7]), (5, "2", [3, 7, 2]),
    (6, "−", [3, 5]), (7, "×", [15]), (8, "4", [15, 4]), (9, "＋", [19]),
]


def sim_b2(tokens, swap_after=None):
    """swap_after: この番号より後の字句で、a と b を逆にする（提示した状態から先の誤りを再現）"""
    st, tr = [], []
    for i, t in enumerate(tokens, 1):
        if t in OPS:
            b = st.pop(); a = st.pop()
            if swap_after is not None and i > swap_after:
                a, b = b, a
            st.append(OPS[t](a, b))
        else:
            st.append(int(t))
        tr.append((i, t, list(st)))
    return tr


def q_b2():
    tr = sim_b2(TOKENS)
    log("B02: 追跡", tr)
    assert tr == HAND_B2, "手で追った状態とシミュレーションが一致しない"
    log("B02: 手で追った1〜9番目の字句の処理後の状態とシミュレーションが一致")
    start = tr[B2_FROM - 1][2]
    ok, final, less = tr[B2_TO - 1][2], tr[-1][2], tr[B2_TO - 2][2]
    swap = sim_b2(TOKENS, swap_after=B2_FROM)[B2_TO - 1][2]
    log("B02: 提示する状態（5番目の後）", start, "／7番目の後", ok, "／全字句の後", final, "／6番目の後", less, "／a と b を逆にした", swap)
    assert len({json.dumps(v) for v in [ok, final, less, swap]}) == 4
    items = place([
        (ok, "正解"),
        (swap, "先に取り出した値を左の被演算子 a とし、引き算の左右を逆にした（2 − 7）"),
        (less, "6番目の字句（−）を処理した直後の状態を答えた（早く止めた）"),
        (final, "最後の字句まで処理した後の状態を答えた（指定の字句で止めていない）"),
    ], 2)
    q = common("D1211B02", "B", "アルゴリズムとプログラミング", "スタック（逆ポーランド記法）", "逆ポーランド記法の式をスタックで計算する処理を、途中の状態から始めて、指定した字句を処理した直後のスタックを求める",
               "追跡", "初見のスタックのトレース：途中の状態から開始し、指定した字句の直後で止める。取り出す順と被演算子の左右", 210, None)
    q["body"] = [
        P("手続 evaluate は、逆ポーランド記法で書かれた式を、字句の配列 tokens として受け取り、スタック stack を使って計算する。字句が数ならスタックに積む。演算子なら、スタックから2つの値を取り出して計算し、結果を積む。stack は大域変数で、呼出し時は空である。ここで、配列の要素番号は1から始まる。÷ は整数の除算とする。"),
        P("スタックの中身は { } の中に底から頂上の順に書く。stack.push(x) は x を頂上に積み、stack.pop() は頂上の値を取り除いてその値を返す。"),
        P(f"tokens が {{{', '.join(TOKENS)}}} のときに evaluate(tokens) を呼び出した。{B2_FROM}番目の字句を処理した直後の stack は {braces(start)} だった。この状態から処理を続け、{B2_TO}番目の字句を処理した直後の stack の中身はどれか。"),
        P("〔プログラム〕"),
        CODE("大域: Stack型: stack ← 空のスタック\n\n" + B2_CODE),
    ]
    finish(q, items, lambda v: {"text": braces(v)})
    q["explanation"] = (
        "どこから：5番目の字句の後の {3, 7, 2}。どこまで：7番目の字句（×）を処理した直後。何を：stack の中身。"
        "6番目の字句は −。先に取り出した2が b、次に取り出した7が a で、a − b ＝ 7 − 2 ＝ 5 を積む。{3, 5}。"
        "7番目の字句は ×。b ＝ 5、a ＝ 3 を取り出し、3 × 5 ＝ 15 を積む。{15}。ここが答え。"
        "8番目以降は指定より先の処理で、答えには使わない。"
        "〔検算〕疑似言語を Python で再現して、字句ごとの処理後の状態を記録し、手で追った1〜9番目と一致することを確認。提示した {3, 7, 2} が5番目の字句の後の状態であることを確認。誤答は、a と b を逆にした場合の7番目の後、6番目の後、全字句の後の状態を、それぞれ再現したコードから求めた。"
    )
    q["explain"] = [TABLE(["字句の番号", "字句", "取り出した値（b、a の順）", "処理後の stack（底→頂上）", "指定"],
                          [[str(i), t, (f"b ＝ {HAND_B2[i - 2][2][-1]}、a ＝ {HAND_B2[i - 2][2][-2]}" if t in OPS else "—"), braces(s),
                            "提示した状態" if i == B2_FROM else ("◀ 7番目の直後（答え）" if i == B2_TO else ("指定より先" if i > B2_TO else ""))]
                           for i, t, s in tr if i >= B2_FROM], "追跡表（5番目の字句の後から）")]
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
        "author": "GPTの作問依頼 v1.0（20261210_001）に沿ってClaudeが作問・検算",
        "goal": "公式を自分で組み立てて計算し、問題文の「どこから・どこまで・何を答えるか」を読み取ってから解く。",
        "note": "科目Aと科目Bは別々のセットなので、別々の空き時間に受験できます。解説・復習の時間は受験時間に含みません。",
        "sets": [
            {"setId": f"daily-{ymd}-A01", "subject": "A", "title": "科目A 2問",
             "goal": "CPU の実行時間を自分で式を立てて計算する。CIDR はブロックの大きさから求める。",
             "advice": "答える単位を先に確かめ、式の各部分に単位を書き添える。",
             "detail": "CPU の実行時間の計算1問、CIDR のブロードキャストアドレス1問。",
             "limitSec": 180, "limitNote": "科目A本番の平均 90分÷60問＝1問90秒 × 2問", "questions": qa},
            {"setId": f"daily-{ymd}-B01", "subject": "B", "title": "科目B 2問",
             "goal": "どこから・どこまで・何を答えるかをメモし、指定の行で止める。",
             "advice": B_ADVICE,
             "detail": "配列の書換えを3回目の直後まで追う1問、スタックを途中から指定の字句まで追う1問。",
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
