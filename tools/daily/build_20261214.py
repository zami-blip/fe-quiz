# -*- coding: utf-8 -*-
"""2026-12-14 の「今日の学習」セット（科目A 2問・科目B 2問）を生成し、検算する。

依頼：project-management mailbox/FE/GPT_to_Claude/20261214_001_daily_20261213_14_authoring.md
基点：12/13 分の作業コミット（その上に積む。12/12・12/13 とは別コミット）

  A1 条件付き確率：対象とする母集団を数える             D1214A01（新規）
  A2 NAT なしの中継区間で宛先 MAC と宛先 IP を読む       D1214A02（新規）
  B1 隣接する同値をまとめる配列処理（離れた位置で再出現） D1214B01（新規）
  B2 セキュリティ事例：架空のログと設問が求める根拠の照合  D1214B02（新規）

模試（MA04・MA28）と同じ分野だが、題材・数値・問い方は新規。
実行: python3 -I tools/daily/build_20261214.py （リポジトリのルートで）
"""
import os, sys, json, ipaddress
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_20261114 as lib  # noqa: E402
from build_20261114 import P, CODE, TABLE, check_question  # noqa: E402
from build_20261203 import place, finish, lab  # noqa: E402
from build_20261209 import braces  # noqa: E402
from build_20261213 import B_ADVICE  # noqa: E402

ROOT = lib.ROOT
OUT_DIR = lib.OUT_DIR
log = lib.log
DATE = "2026-12-14"


def common(qid, subject, field, cat, topic, skill, measures, sec, review_of=None):
    return {
        "id": qid, "version": 1, "subject": subject, "field": field, "cat": cat, "topic": topic,
        "skill": skill, "measures": measures, "difficulty": "標準", "expected_seconds": sec,
        "kind": "similar" if review_of else "new", "review_of": review_of, "related_to": None,
        "source_style": f"IPA本番形式準拠・オリジナル（{DATE} 新作）",
    }


def frac(v):
    return f"{v.numerator}/{v.denominator}"


# ------------------------------------------------------------------ A1 条件付き確率（母集団を数える）
TABLE_A1 = {("2年目以上", "合格"): 36, ("2年目以上", "不合格"): 84, ("1年目", "合格"): 32, ("1年目", "不合格"): 48}


def q_a1():
    tot = sum(TABLE_A1.values())
    passed = TABLE_A1[("2年目以上", "合格")] + TABLE_A1[("1年目", "合格")]
    first = TABLE_A1[("1年目", "合格")] + TABLE_A1[("1年目", "不合格")]
    ok = Fraction(TABLE_A1[("1年目", "合格")], passed)
    swap = Fraction(TABLE_A1[("1年目", "合格")], first)     # 1年目のうち合格者
    whole = Fraction(TABLE_A1[("1年目", "合格")], tot)      # 全体を母集団
    rate = Fraction(passed, tot)                           # 合格率
    log("A01: 合計", tot, "合格者", passed, "1年目", first, "／正", ok, "／1年目のうち合格", swap, "／全体", whole, "／合格率", rate)
    assert ok == Fraction(8, 17) and len({ok, swap, whole, rate}) == 4
    items = place([
        (frac(ok), "正解"),
        (frac(swap), "母集団を「1年目の受験者」とした（1年目のうち合格した割合を求めた）"),
        (frac(whole), "母集団を受験者全体とした（全体のうち1年目の合格者の割合を求めた）"),
        (frac(rate), "1年目かどうかを使わず、受験者全体の合格率を求めた"),
    ], 3)
    q = common("D1214A01", "A", "テクノロジ", "基礎理論（確率）", "社内試験の受験者の表から、「合格者のうち1年目である」確率を、対象とする母集団を数えて求める",
               "計算", "条件付き確率：「〜のうち」が示す母集団（合格者）を先に数え、その中の該当者を数える", 80)
    q["body"] = [
        P("ある会社の社内資格試験の受験者200人について、入社年次と合否を次の表にまとめた。"),
        TABLE(["入社年次", "合格", "不合格"], [["1年目", "32人", "48人"], ["2年目以上", "36人", "84人"]], "受験者の内訳"),
        P("受験者から無作為に1人を選んだところ、合格者であった。この人が1年目の社員である確率はいくらか。"),
    ]
    finish(q, items, lambda v: {"text": v})
    s, w, r = lab(q, "母集団を「1年目"), lab(q, "母集団を受験者全体"), lab(q, "1年目かどうか")
    q["explanation"] = (
        "「合格者であった」ので、対象とする母集団は合格者だけ。合格者は 32 ＋ 36 ＝ 68人。そのうち1年目は32人なので、確率は 32/68 ＝ 8/17。"
        f"{s}は1年目80人のうちの合格者の割合 32/80 ＝ 2/5 で、母集団が違う。{w}は200人全体のうちの1年目の合格者 32/200 ＝ 4/25。{r}は全体の合格率 68/200 ＝ 17/50。"
        "〔検算〕表の4つの人数から、合格者68人・1年目80人・全体200人を数え、正答 8/17 と誤答の3つの値を分数で求めた。4つの値は互いに異なる。"
    )
    q["explain"] = [TABLE(["求めたもの", "分母（母集団）", "分子", "値"], [
        ["合格者のうち1年目（答え）", "合格者 68人", "32人", "8/17"],
        ["1年目のうち合格者", "1年目 80人", "32人", "2/5"],
        ["全体のうち1年目の合格者", "全体 200人", "32人", "4/25"],
        ["全体の合格率", "全体 200人", "68人", "17/50"]], "母集団の違い")]
    return q


# ------------------------------------------------------------------ A2 中継区間の宛先 MAC と宛先 IP
DEV = {  # 機器・インタフェース: (MAC, IP)
    "PC-A": ("MAC-a", "192.168.10.21"),
    "R の IF1（PC-A 側）": ("MAC-r1", "192.168.10.1"),
    "R の IF2（サーバ側）": ("MAC-r2", "10.20.0.1"),
    "サーバS": ("MAC-s", "10.20.0.50"),
}


def q_a2():
    # 区間1（PC-A → R）：宛先 MAC は次の中継先（R の IF1）、宛先 IP は最終の宛先（サーバS）。NAT なしなので IP は変わらない
    net1 = ipaddress.ip_network("192.168.10.0/24")
    assert ipaddress.ip_address(DEV["PC-A"][1]) in net1 and ipaddress.ip_address(DEV["サーバS"][1]) not in net1   # 別のネットワーク → ルータ経由
    nexthop = "R の IF1（PC-A 側）"
    ok = (DEV[nexthop][0], DEV["サーバS"][1])
    final_mac = (DEV["サーバS"][0], DEV["サーバS"][1])
    ip_hop = (DEV[nexthop][0], DEV[nexthop][1])
    far_if = (DEV["R の IF2（サーバ側）"][0], DEV["サーバS"][1])
    log("A02: 区間1の (宛先MAC, 宛先IP)", ok, "／最終宛先のMAC", final_mac, "／宛先IPもルータ", ip_hop, "／ルータの反対側IF", far_if)
    assert len({ok, final_mac, ip_hop, far_if}) == 4
    items = place([
        (ok, "正解"),
        (final_mac, "宛先 MAC アドレスも最終の宛先（サーバS）のものとした（MAC は区間ごとに次の中継先を指す）"),
        (ip_hop, "宛先 IP アドレスもルータのものとした（NAT なしでは、IP パケットの宛先は最終の宛先のまま）"),
        (far_if, "宛先 MAC アドレスを、ルータの反対側（サーバ側）のインタフェースのものとした"),
    ], 1)
    q = common("D1214A02", "A", "テクノロジ", "ネットワーク（MAC と IP）", "ルータを1台経由する通信で、PC 側の区間を流れるフレームの宛先 MAC アドレスと宛先 IP アドレスを選ぶ",
               "表読解", "区間ごとの宛先：MAC は次の中継先、IP は最終の宛先（NAT なし）。模試 MA28 と別の構成・区間・アドレス", 80)
    q["body"] = [
        P("PC-A とサーバS は、ルータR を1台経由して接続されている。PC-A は R の IF1 と同じネットワーク（192.168.10.0/24）にあり、サーバS は R の IF2 と同じネットワーク（10.20.0.0/24）にある。NAT は行わない。各機器のアドレスは次のとおりである。"),
        TABLE(["機器・インタフェース", "MAC アドレス", "IP アドレス"], [[k, m, i] for k, (m, i) in DEV.items()], "アドレスの一覧"),
        P("PC-A がサーバS に IP パケットを送るとき、PC-A と R の IF1 の間の区間を流れるフレームの宛先 MAC アドレスと、IP パケットの宛先 IP アドレスの組合せとして、適切なものはどれか。"),
    ]
    q["choice_header"] = ["宛先 MAC アドレス", "宛先 IP アドレス"]
    finish(q, items, lambda v: {"cols": [v[0], v[1]]})
    f, i, r = lab(q, "宛先 MAC アドレスも"), lab(q, "宛先 IP アドレスも"), lab(q, "宛先 MAC アドレスを、ルータの反対側")
    q["explanation"] = (
        "サーバS は PC-A と別のネットワークにあるので、PC-A はまずルータR に送る。フレームの宛先 MAC アドレスは、その区間で次に受け取る機器（R の IF1）の MAC-r1。"
        "IP パケットの宛先 IP アドレスは、NAT がないので最終の宛先であるサーバS の 10.20.0.50 のまま変わらない。"
        f"{f}は MAC アドレスまで最終の宛先にしている。{i}は IP アドレスまでルータにしている。{r}はルータのサーバ側インタフェースの MAC で、この区間には現れない。"
        "〔検算〕PC-A とサーバS のアドレスが別のネットワークにあることを ipaddress で確認し、区間1の宛先 MAC ＝ 次の中継先、宛先 IP ＝ 最終の宛先、の規則で正答を求めた。誤答の3つは、それぞれの読み違いを再現した組で、4つの組は互いに異なる。"
    )
    q["explain"] = [TABLE(["区間", "宛先 MAC アドレス", "宛先 IP アドレス"], [
        ["PC-A → R の IF1（問われた区間）", "MAC-r1（次の中継先）", "10.20.0.50（最終の宛先）"],
        ["R の IF2 → サーバS（参考）", "MAC-s", "10.20.0.50（変わらない）"]], "区間ごとの宛先")]
    return q


# ------------------------------------------------------------------ B1 隣接する同値をまとめる配列処理
B1_DATA = [4, 4, 7, 7, 7, 4, 2, 2, 4]
B1_CODE = (
    "○整数型の配列: squeeze(整数型の配列: a)\n"
    "  整数型: i\n"
    "  整数型の配列: out ← {a[1]}\n"
    "  for (i を 2 から a の要素数 まで 1 ずつ増やす)\n"
    "    if (a[i] ≠ a[i − 1])\n"
    "      out の末尾に a[i] の値を追加する\n"
    "    endif\n"
    "  endfor\n"
    "  return out"
)
HAND_B1 = [  # i, a[i], a[i−1], 追加したか, 処理後の out
    (2, 4, 4, False, [4]), (3, 7, 4, True, [4, 7]), (4, 7, 7, False, [4, 7]), (5, 7, 7, False, [4, 7]),
    (6, 4, 7, True, [4, 7, 4]), (7, 2, 4, True, [4, 7, 4, 2]), (8, 2, 2, False, [4, 7, 4, 2]), (9, 4, 2, True, [4, 7, 4, 2, 4]),
]


def sim_b1(a, eq=False):
    out, tr = [a[0]], []
    for i in range(2, len(a) + 1):
        x, prev = a[i - 1], a[i - 2]
        add = (x == prev) if eq else (x != prev)
        if add:
            out.append(x)
        tr.append((i, x, prev, add, list(out)))
    return tr


def runs(a):
    r, n = [], 1
    for i in range(1, len(a)):
        if a[i] == a[i - 1]:
            n += 1
        else:
            r.append(n); n = 1
    return r + [n]


def q_b1():
    tr = sim_b1(B1_DATA)
    log("B01: 追跡", tr)
    assert tr == HAND_B1, "手で追った状態とシミュレーションが一致しない"
    ok = tr[-1][4]
    uniq = list(dict.fromkeys(B1_DATA))
    lens = runs(B1_DATA)
    eq = sim_b1(B1_DATA, eq=True)[-1][4]
    log("B01: 戻り値", ok, "／重複を除いた値", uniq, "／連の長さ", lens, "／条件を等しいときにした", eq)
    assert ok == [4, 7, 4, 2, 4] and len({json.dumps(v) for v in [ok, uniq, lens, eq]}) == 4
    items = place([
        (ok, "正解"),
        (uniq, "一度出た値は二度と追加しないと考え、離れた位置で再び現れた4を追加しなかった"),
        (lens, "値ではなく、同じ値が続いた個数（連の長さ）を並べた"),
        (eq, "条件 a[i] ≠ a[i − 1] を、等しいときに追加すると読んだ"),
    ], 0)
    q = common("D1214B01", "B", "アルゴリズムとプログラミング", "配列の走査（隣接する同値）", "隣り合う同じ値を1つにまとめる処理で、一度途切れた値が離れた位置で再び現れるときの結果を求める",
               "追跡", "隣接する同値のまとめ：比べるのは直前の要素だけ。離れた位置で再び現れた値は、もう一度追加される", 180)
    q["body"] = [
        P("関数 squeeze は、整数型の配列 a の要素を先頭から順に調べ、直前の要素と同じ値が続く部分を1つにまとめた配列を返す。ここで、配列の要素番号は1から始まり、a の要素数は1以上とする。"),
        P(f"a が {braces(B1_DATA)} のときに squeeze(a) を呼び出した。"),
        P("関数の戻り値はどれか。"),
        P("〔プログラム〕"),
        CODE(B1_CODE),
    ]
    finish(q, items, lambda v: {"text": braces(v)})
    u, l, e = lab(q, "一度出た値"), lab(q, "値ではなく"), lab(q, "条件 a[i]")
    q["explanation"] = (
        "out は {4}（a[1]）から始まる。i ＝ 2 から順に、a[i] を直前の a[i − 1] と比べ、異なるときだけ out の末尾に追加する。"
        "4,4 → 7（追加）→ 7,7 → 4（7と異なるので追加）→ 2（追加）→ 2 → 4（2と異なるので追加）。戻り値は {4, 7, 4, 2, 4}。"
        "比べるのは直前の要素だけなので、6番目の4や9番目の4のように、一度途切れた値が離れた位置で再び現れると、もう一度追加される。"
        f"{u}は重複を除く処理と混同している。{l}は連の長さを並べている。{e}は条件を逆にしている。"
        "〔検算〕疑似言語を Python で再現して i ＝ 2〜9 の各回を記録し、手で追った状態と一致することを確認。誤答は、重複を除いた値・連の長さ・条件を逆にした場合を、それぞれ計算して求めた。"
    )
    q["explain"] = [TABLE(["i", "a[i]", "a[i − 1]", "異なるか", "処理後の out"],
                          [[str(i), str(x), str(p), "異なる（追加）" if ad else "同じ", braces(o)] for i, x, p, ad, o in tr],
                          "追跡表（始めは out ＝ {4}）")]
    return q


# ------------------------------------------------------------------ B2 セキュリティ事例（ログと根拠の照合）
LOG = [  # 行, 時刻, 利用者ID, 接続元IPアドレス, 結果
    (1, "09:00", "u101", "192.0.2.15", "成功"),
    (2, "09:04", "u102", "203.0.113.8", "失敗"),
    (3, "09:04", "u102", "203.0.113.8", "失敗"),
    (4, "09:05", "u102", "203.0.113.8", "成功"),
    (5, "09:30", "u102", "192.0.2.40", "成功"),
    (6, "09:31", "u103", "203.0.113.8", "成功"),
]
OFFICE = ipaddress.ip_network("192.0.2.0/24")


def is_evidence(row, user="u102"):
    """設問が求める根拠：u102 のログインが、社外の接続元から成功した記録"""
    _, _, uid, ip, res = row
    return uid == user and res == "成功" and ipaddress.ip_address(ip) not in OFFICE


def q_b2():
    hits = [r[0] for r in LOG if is_evidence(r)]
    log("B02: 根拠に当たる行", hits)
    assert hits == [4]
    # 誤答の型：社内からの成功（条件「社外」を落とす）／失敗だけの行（条件「成功」を落とす）／別の利用者（条件「u102」を落とす）
    inside = [r[0] for r in LOG if r[2] == "u102" and r[4] == "成功" and r[0] not in hits]
    fail = [r[0] for r in LOG if r[2] == "u102" and r[4] == "失敗"]
    other = [r[0] for r in LOG if r[2] != "u102" and r[4] == "成功" and ipaddress.ip_address(r[3]) not in OFFICE]
    log("B02: 社内からの成功", inside, "／u102 の失敗", fail, "／別利用者の社外からの成功", other)
    assert inside == [5] and fail == [2, 3] and other == [6]
    # 各誤答は、3条件（利用者・社外・成功）のうちちょうど1つだけを満たさない
    conds = lambda r: (r[2] == "u102", ipaddress.ip_address(r[3]) not in OFFICE, r[4] == "成功")
    for rows, miss in ((inside, 1), (fail, 2), (other, 0)):
        for n in rows:
            c = conds(LOG[n - 1])
            assert c.count(False) == 1 and not c[miss], (n, c)
    log("B02: 誤答の各行は、3条件のうちちょうど1つだけを満たさない（行5＝社外、行2・3＝成功、行6＝利用者）")
    items = place([
        ("行4", "正解"),
        ("行5", "u102 の成功だが、接続元が社内（192.0.2.0/24）で、条件「社外から」を満たさない記録を選んだ"),
        ("行2と行3", "u102 の社外からの記録だが、結果が失敗で、条件「成功」を満たさない記録を選んだ"),
        ("行6", "社外からの成功だが、利用者が u103 で、条件「u102」を満たさない記録を選んだ"),
    ], 2)
    q = common("D1214B02", "B", "情報セキュリティ", "ログの確認（不正ログイン）", "架空の認証ログから、設問が求める条件（利用者・社外・成功）をすべて満たす記録を根拠として選ぶ",
               "事例・表読解", "セキュリティ事例：設問が求める根拠の条件を書き出し、ログの各行と照合する（防御・確認の観点）", 200)
    q["body"] = [
        P("ある会社では、社内の端末の接続元 IP アドレスは 192.0.2.0/24 の範囲にある。社外からのログインは許可していない。次の表は、業務システムの認証ログの一部である（架空の例）。"),
        TABLE(["行", "時刻", "利用者ID", "接続元 IP アドレス", "結果"], [[str(r[0]), r[1], r[2], r[3], r[4]] for r in LOG], "認証ログ"),
        P("情報システム部門は、利用者ID u102 のアカウントについて、「社外から不正にログインされた可能性がある」と判断した。"),
        P("この判断の直接の根拠となる記録として、最も適切なものはどれか。"),
    ]
    finish(q, items, lambda v: {"text": v})
    a, b, c = lab(q, "u102 の成功だが"), lab(q, "u102 の社外からの記録"), lab(q, "社外からの成功だが")
    q["explanation"] = (
        "何を答えるか：u102 が「社外から」「ログインに成功した」ことを示す記録。条件は、利用者ID が u102、接続元が 192.0.2.0/24 の外、結果が成功、の3つ。"
        "行4は u102、接続元 203.0.113.8（社外）、成功で、3つとも満たす。社外からのログインは許可していないので、不正にログインされた可能性を直接示す。"
        f"{a}の行5は u102 の成功だが、接続元が 192.0.2.0/24 の中なので「社外から」を満たさない。{b}の行2・行3は u102 の社外からの記録だが、失敗なので「成功」を満たさない（ログインされたことは示さない）。{c}の行6は社外からの成功だが、利用者が u103 なので、u102 についての根拠にならない。"
        "〔検算〕3つの条件（利用者・社外・成功）でログの各行を判定し、すべて満たすのは行4だけであることを確認。誤答の行5・行2と行3・行6は、それぞれ3条件のうちちょうど1つ（社外・成功・利用者）だけを満たさないことを確認。"
    )
    q["explain"] = [TABLE(["行", "利用者が u102", "社外から", "成功", "判定"],
                          [[str(r[0]), "○" if r[2] == "u102" else "×", "○" if ipaddress.ip_address(r[3]) not in OFFICE else "×", "○" if r[4] == "成功" else "×",
                            "根拠（答え）" if is_evidence(r) else "—"] for r in LOG], "条件とログの照合")]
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
        "author": "GPTの作問依頼（20261214_001）に沿ってClaudeが作問・検算",
        "goal": "模試の解き直しで優先とされた基礎理論・ネットワークと、条件境界・事例読解を、新しい題材で確かめる。",
        "note": "科目Aと科目Bは別々のセットなので、別々の空き時間に受験できます。解説・復習の時間は受験時間に含みません。",
        "sets": [
            {"setId": f"daily-{ymd}-A01", "subject": "A", "title": "科目A 2問",
             "goal": "何を母集団にするか、どの区間の宛先かを読み取ってから答える。",
             "advice": "問題文の「〜であった」「この区間」の言葉に印を付けてから計算・判断する。",
             "detail": "条件付き確率1問、宛先 MAC と宛先 IP 1問。",
             "limitSec": 180, "limitNote": "科目A本番の平均 90分÷60問＝1問90秒 × 2問", "questions": qa},
            {"setId": f"daily-{ymd}-B01", "subject": "B", "title": "科目B 2問",
             "goal": "何を答えるかを1行書いてから、配列やログを1行ずつ確かめる。",
             "advice": B_ADVICE,
             "detail": "隣接する同値をまとめる配列処理1問、ログと根拠を照合するセキュリティ事例1問。",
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
