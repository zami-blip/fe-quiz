# -*- coding: utf-8 -*-
"""2026-12-21 の「今日の学習」セット（科目A 2問・科目B 2問）を生成し、検算する。

依頼：project-management mailbox/FE/GPT_to_Claude/20261221_001_daily_20261218_21_authoring.md
基点：fe-quiz f132b322cfe54d5a055bbd1f3a1bdea8b69add00（12/18〜20 の修正済み系列の先頭。未 push）

  A1 2進小数→16進数（整数部・小数部とも0を補う）   D1221A01（類題：D1217A01）
  A2 /28 のサブネットのアドレス範囲（全体と割当て）  D1221A02（類題：D1220A02）
  B1 二次元配列の更新と列の集計                     D1221B01（類題：D1217B01）
  B2 初見のキュー（印刷ジョブ）と停止回             D1221B02（類題：D1218B01）

実行: python3 -I tools/daily/build_20261221.py （リポジトリのルートで）
"""
import os, sys, json, ipaddress
from fractions import Fraction
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_20261114 as lib  # noqa: E402
from build_20261114 import P, CODE, TABLE, check_question  # noqa: E402
from build_20261203 import place, finish, lab  # noqa: E402
from build_20261209 import braces  # noqa: E402
from build_20261213 import bin_to_frac, frac_to_hex  # noqa: E402
from build_20261215_17 import common  # noqa: E402
from build_20261218_20 import B_ADVICE2  # noqa: E402

ROOT, OUT_DIR, log = lib.ROOT, lib.OUT_DIR, lib.log
D21, EXAM = "2026-12-21", "2026-12-24"


def q_a1():
    b = "1011010.101"
    v = bin_to_frac(b)
    ok = frac_to_hex(v)
    ip, fp = b.split(".")
    left_pad = f"{int(ip, 2):X}." + f"{int(fp.zfill(4), 2):X}"          # 小数部の左に0を補った（位が変わる）
    int_left = f"{int(ip.ljust(8, '0'), 2):X}." + ok.split(".")[1]      # 整数部の右に0を補った
    no_point = f"{int(ip + fp, 2):X}"                                   # 小数点を無視
    log("D1221A01:", b, "＝", v, f"（{float(v)}）→", ok, "／小数部の左に0", left_pad, "／整数部の右に0", int_left, "／小数点を無視", no_point)
    assert v == Fraction(725, 8) and ok == "5A.A" and Fraction(int("5AA", 16), 16) == v
    assert len(ip) % 4 and len(fp) % 4                                   # 整数部・小数部とも補いが必要
    assert len({ok, left_pad, int_left, no_point}) == 4
    items = place([
        (ok, "正解"),
        (left_pad, "小数部 101 の左に0を補って 0101 とした（小数部は右に0を補う。左に補うと位が変わる）"),
        (int_left, "整数部 1011010 の右に0を補って 1011 0100 とした（整数部は左に0を補う）"),
        (no_point, "小数点を無視し、全体を右から4桁ずつ区切った"),
    ], 1)
    q = common(D21, "D1221A01", "A", "テクノロジ", "基礎理論（基数変換）", "整数部・小数部とも4桁に足りない2進小数を、小数点を起点に区切って16進数に直す",
               "計算", "基数変換：小数点を起点に4桁ずつ。整数部は左、小数部は右に0を補う（D1217A01 と別のビット列）", 75, "D1217A01")
    q["body"] = [P(f"2進数 {b} を16進数で表したものはどれか。")]
    finish(q, items, lambda x: {"text": x})
    l, g, n = lab(q, "小数部 101"), lab(q, "整数部 1011010"), lab(q, "小数点を無視")
    q["explanation"] = (
        "小数点を起点に、整数部は左へ、小数部は右へ4桁ずつ区切り、足りない桁は小数点から遠い側に0を補う。"
        "整数部 1011010（7桁）→ 0101 1010 → 5A。小数部 101（3桁）→ 1010 → A。よって 5A.A。"
        "位取りでの検算：2進では 64 ＋ 16 ＋ 8 ＋ 2 ＋ 0.5 ＋ 0.125 ＝ 90.625。16進では 5 × 16 ＋ 10 ＋ 10/16 ＝ 90.625 で一致する。"
        f"{l}は小数部を 0101 として 5/16 にしていて、値が 0.3125 に変わる。{g}は整数部の右に0を補っていて、値が変わる。{n}は小数点を無視している。"
        "〔検算〕2進数 1011010.101 を分数 725/8（90.625）と求め、16進数 5A.A と同じ値であることを確認。誤答の3つは、各誤りの型を再現した変換の結果と一致し、4つは互いに異なる。"
    )
    q["explain"] = [TABLE(["部分", "2進数（4桁ずつ）", "16進数", "10進の値"], [
        ["整数部", "1011010 → 0101 1010（左に0を補う）", "5A", "90"],
        ["小数部", "101 → 1010（右に0を補う）", "A", "10/16 ＝ 0.625"]], "小数点を起点に4桁ずつ区切る")]
    return q


def q_a2():
    host = ipaddress.ip_interface("10.8.3.46/28")
    net = host.network
    hosts = list(net.hosts())
    ok = f"{net.network_address} 〜 {net.broadcast_address}"
    host_rng = f"{hosts[0]} 〜 {hosts[-1]}"
    nxt = ipaddress.ip_network(f"{net.broadcast_address + 1}/28")
    nxt_rng = f"{nxt.network_address} 〜 {nxt.broadcast_address}"
    n27 = host.network.supernet(new_prefix=27)
    r27 = f"{n27.network_address} 〜 {n27.broadcast_address}"
    log("D1221A02:", host, "→", net, "全体", ok, "／割当て可能", host_rng, "／次のサブネット", nxt_rng, "／/27 と取り違え", r27)
    assert ok == "10.8.3.32 〜 10.8.3.47" and host_rng == "10.8.3.33 〜 10.8.3.46" and nxt_rng == "10.8.3.48 〜 10.8.3.63" and r27 == "10.8.3.32 〜 10.8.3.63"
    assert host.ip == hosts[-1]                         # 対象 IP は割当て可能な範囲の末尾（境界付近）
    assert len({ok, host_rng, nxt_rng, r27}) == 4
    items = place([
        (ok, "正解"),
        (host_rng, "ホストに割り当てられる範囲を答えた（設問はネットワークアドレスからブロードキャストアドレスまでの全体）"),
        (nxt_rng, "46 が範囲の末尾近くにあるため、次のサブネット（48〜63）を選んだ"),
        (r27, "/28 を32ずつの区切りと取り違えた（/28 は16ずつ）"),
    ], 3)
    q = common(D21, "D1221A02", "A", "テクノロジ", "ネットワーク（IP アドレス）", "/28 のアドレスから、所属するサブネットの全体の範囲（ネットワークアドレス〜ブロードキャストアドレス）を選ぶ",
               "計算", "CIDR：プレフィックス長から区切りの大きさ（/28 なら16）を求め、全体の範囲と割当て範囲を区別する（D1220A02 と別のプレフィックス）", 85, "D1220A02")
    q["body"] = [
        P("IP アドレス 10.8.3.46/28 が割り当てられたホストがある。"),
        P("このホストが属するサブネットの、ネットワークアドレスからブロードキャストアドレスまでの全体の範囲はどれか。"),
    ]
    finish(q, items, lambda x: {"text": x})
    h, nx, w = lab(q, "ホストに割り当てられる"), lab(q, "46 が範囲の末尾"), lab(q, "/28 を32ずつ")
    q["explanation"] = (
        "/28 は第4オクテットの上位4ビットがネットワーク部、下位4ビットがホスト部なので、2 の4乗 ＝ 16 ずつに区切られる（…、16〜31、32〜47、48〜63、…）。"
        "46 は 32〜47 に入る。全体の範囲はネットワークアドレス 10.8.3.32 からブロードキャストアドレス 10.8.3.47 まで。46 は、ホストに割り当てられる範囲（33〜46）の末尾にあたる。"
        f"{h}は両端を除いた割当て範囲で、設問の「全体」ではない。{nx}は 47 の次から始まる隣のサブネット。{w}は /27 の範囲。"
        "〔検算〕Python の ipaddress で 10.8.3.46/28 のネットワークを 10.8.3.32/28 と求め、全体の範囲 32〜47、割当て範囲 33〜46、次のサブネット 48〜63、/27 の範囲 32〜63 を確認。4つの範囲は互いに異なる。"
    )
    q["explain"] = [TABLE(["第4オクテット", "区分", "10.8.3.46 との関係"], [
        ["16〜31", "前のサブネット", "—"],
        ["32〜47", "このサブネットの全体（32 がネットワーク、47 がブロードキャスト）", "含む（答え）"],
        ["33〜46", "このサブネットで割り当てられる範囲", "46 は末尾"],
        ["48〜63", "次のサブネット", "—"]], "/28 の区切り（16ずつ）")]
    return q


T21 = [[2, 7, 4], [6, 3, 9], [1, 5, 8]]
CALLS21 = [(3, 2, 4), (1, 3, 6)]
CODE21 = (
    "大域: 整数型の二次元配列: t ← {{2, 7, 4}, {6, 3, 9}, {1, 5, 8}}\n"
    "\n"
    "○add(整数型: r, 整数型: c, 整数型: v)\n"
    "  t[r, c] ← t[r, c] ＋ v\n"
    "\n"
    "○整数型: colSum(整数型: c)\n"
    "  整数型: r, s ← 0\n"
    "  for (r を 1 から 3 まで 1 ずつ増やす)\n"
    "    s ← s ＋ t[r, c]\n"
    "  endfor\n"
    "  return s\n"
    "\n"
    "○整数型: main()\n"
    "  add(3, 2, 4)\n"
    "  add(1, 3, 6)\n"
    "  return colSum(2)"
)


def q_b1():
    t = [row[:] for row in T21]
    tr = []
    for r, c, v in CALLS21:
        b = t[r - 1][c - 1]
        t[r - 1][c - 1] += v
        tr.append((r, c, v, b, t[r - 1][c - 1]))
    ok = sum(t[k][1] for k in range(3))
    row2 = sum(t[1])                                            # 2行目を合計した
    noup = sum(T21[k][1] for k in range(3))                     # 更新を反映しない
    both = noup + sum(v for _, _, v in CALLS21)                 # 両方の更新を列2に加えた
    log("D1221B01: 更新", tr, "／colSum(2)", ok, "／2行目の合計", row2, "／更新なし", noup, "／両方を列2に", both)
    assert tr == [(3, 2, 4, 5, 9), (1, 3, 6, 4, 10)] and ok == 7 + 3 + 9 == 19
    assert [c for _, c, _ in CALLS21].count(2) == 1             # 2つの更新のうち片方だけが集計対象の列2に影響
    assert len({ok, row2, noup, both}) == 4
    items = place([
        (str(ok), "正解"),
        (str(row2), "colSum(2) を、2行目の要素の合計と読んだ（c は列番号で、r を1〜3と動かす）"),
        (str(noup), "add による更新を反映せず、初めの t で列2を合計した"),
        (str(both), "2回の更新の両方が列2に影響すると考えた（add(1, 3, 6) は列3を更新する）"),
    ], 0)
    q = common(D21, "D1221B01", "B", "アルゴリズムとプログラミング", "二次元配列（列の集計）", "3行3列の配列を引数で2回更新し、指定した列の合計を求める（片方の更新だけが集計対象の列に影響）",
               "追跡", "二次元配列：t[行, 列]。集計で固定するのは列 c、動かすのは行 r。更新ごとに引数 → 行・列 → 更新値を書く（D1217B01 の初見の類題）", 230, "D1217B01")
    q["body"] = [
        P("大域変数 t は、3行3列の整数型の二次元配列で、t[r, c] は r 行 c 列の要素を表す。行番号・列番号は1から始まる。初期値は次の表のとおりである。"),
        TABLE(["", "列1", "列2", "列3"], [[f"行{i + 1}"] + [str(x) for x in row] for i, row in enumerate(T21)], "t の初期値"),
        P("手続 add(r, c, v) は、r 行 c 列の要素に v を加える。関数 colSum(c) は、列番号 c を固定し、行番号 r を1から3まで変えながら、c 列の3つの要素の合計を返す。"),
        P("関数 main を呼び出したときの戻り値はどれか。"),
        P("〔プログラム〕"),
        CODE(CODE21),
    ]
    finish(q, items, lambda x: {"text": x})
    q["explanation"] = (
        "呼出しごとに「引数 → 行・列 → 更新値」を書く。"
        "add(3, 2, 4)：3行2列の t[3, 2] を 5 → 9。列2の要素なので、集計に影響する。"
        "add(1, 3, 6)：1行3列の t[1, 3] を 4 → 10。列3の要素なので、列2の集計には影響しない。"
        "colSum(2) は列番号2を固定し、行を1〜3と動かす：t[1, 2] ＋ t[2, 2] ＋ t[3, 2] ＝ 7 ＋ 3 ＋ 9 ＝ 19。"
        f"〔検算〕疑似言語を Python で再現し、2回の更新と列2の合計を確認。誤答は、2行目を合計した場合（{row2}）・更新を反映しなかった場合（{noup}）・両方の更新を列2に加えた場合（{both}）を再現して求めた。"
    )
    q["explain"] = [TABLE(["呼出し", "r（行）", "c（列）", "更新する要素", "更新前", "更新後", "列2の集計に"],
                          [[f"add({r}, {c}, {v})", str(r), str(c), f"t[{r}, {c}]", str(b), str(a), "影響する" if c == 2 else "影響しない"] for r, c, v, b, a in tr]
                          + [["colSum(2)", "1〜3（動かす）", "2（固定）", "t[1, 2] ＋ t[2, 2] ＋ t[3, 2]", "—", f"{t[0][1]} ＋ {t[1][1]} ＋ {t[2][1]} ＝ {ok}", "—"]],
                          "引数・行・列・更新値")]
    return q


QUE21, P21, K21 = [5, 2, 7], 3, 4
CODE21B = (
    "大域: 整数型: p ← 3\n"
    "大域: 整数型: done ← 0\n"
    "\n"
    "○printJobs(整数型: k)\n"
    "  整数型: i, x, n\n"
    "  for (i を 1 から k まで 1 ずつ増やす)\n"
    "    x ← que.dequeue()\n"
    "    n ← x と p のうち小さい方の値\n"
    "    done ← done ＋ n\n"
    "    if (x − n ＞ 0)\n"
    "      que.enqueue(x − n)\n"
    "    endif\n"
    "  endfor"
)
HAND21 = [  # 回, 取り出した x, 印刷した n, 処理, 処理後の que, 処理後の done
    (1, 5, 3, "2 を戻す", [2, 7, 2], 3),
    (2, 2, 2, "戻さない", [7, 2], 5),
    (3, 7, 3, "4 を戻す", [2, 4], 8),
    (4, 2, 2, "戻さない", [4], 10),
]


def sim21(k, always_back=False, add_p=False):
    q, done, tr = deque(QUE21), 0, []
    for i in range(1, k + 1):
        x = q.popleft()
        n = min(x, P21)
        done += P21 if add_p else n
        back = (x - n > 0) or always_back
        if back:
            q.append(x - n)
        tr.append((i, x, n, f"{x - n} を戻す" if x - n > 0 else ("0 を戻す" if back else "戻さない"), list(q), done))
    return tr, list(q), done


def q_b2():
    tr, que, done = sim21(K21)
    log("D1221B02: 追跡", tr)
    assert tr == HAND21, "手で追った状態とシミュレーションが一致しない"
    assert any(r[3].endswith("を戻す") for r in tr) and any(r[3] == "戻さない" for r in tr)   # 戻す回・戻さない回の両方を含む
    ok = (braces(que), str(done))
    _, q3, d3 = sim21(K21 - 1)
    _, qa, da = sim21(K21, always_back=True)
    _, qp, dp = sim21(K21, add_p=True)
    v3, va, vp = (braces(q3), str(d3)), (braces(qa), str(da)), (braces(qp), str(dp))
    log("D1221B02: 4回目の後", ok, "／3回目の後（1回手前）", v3, "／残り0も戻した", va, "／done に常に p を加えた", vp)
    assert ok == ("{4}", "10") and len({ok, v3, va, vp}) == 4
    items = place([
        (ok, "正解"),
        (v3, "3回目の繰返しの後で止めた（1回手前の状態）"),
        (va, "残りが0になったジョブも、0として que の末尾に戻した（戻すのは x − n ＞ 0 のときだけ）"),
        (vp, "done に毎回 p（3）を加えた（加えるのは実際に印刷した n）"),
    ], 2)
    q = common(D21, "D1221B02", "B", "アルゴリズムとプログラミング", "キュー（停止回）", "印刷ジョブの待ち行列で、先頭から外す・条件で末尾に戻す処理を指定回まで行い、処理後の並びと累計を求める",
               "追跡", "キュー：先頭から外す → 印刷量を決める → 残りがあれば末尾へ。指定回の処理を終えた直後で止める（D1218B01 の初見の題材・最大4回）", 210, "D1218B01")
    q["body"] = [
        P("プリンタの待ち行列 que には、印刷ジョブごとの残りページ数が入っている。手続 printJobs は、que の先頭のジョブを取り出し、残りページ数 x と1回に印刷できるページ数 p のうち小さい方の n ページを印刷し、印刷したページ数の累計 done に n を加える。"),
        P("印刷後に残りページがあれば（x − n が0より大きければ）、残り x − n を que の末尾に戻す。残りが0なら、そのジョブは終了で、que には戻さない。p と done は大域変数である。"),
        P("que.enqueue(x) は x を末尾に追加し、que.dequeue() は先頭の値を取り除いてその値を返す。キューの中身は { } の中に先頭から末尾の順に書く。"),
        P(f"que が {braces(QUE21)} のときに printJobs({K21}) を呼び出した。{K21}回目の繰返しの処理を終えた直後の que の中身と done の値の組合せとして、正しいものはどれか。"),
        P("〔プログラム〕"),
        CODE(CODE21B),
    ]
    q["choice_header"] = ["que", "done"]
    finish(q, items, lambda x: {"cols": [x[0], x[1]]})
    q["explanation"] = (
        "1回ごとに「回／取り出した x／印刷した n／処理／処理後の que／done」を書く。"
        "1回目：5 を外し、3ページ印刷。残り 2 を末尾へ。que ＝ {2, 7, 2}、done ＝ 3。"
        "2回目：2 を外し、2ページ印刷。残り0なので戻さない。que ＝ {7, 2}、done ＝ 5。"
        "3回目：7 を外し、3ページ印刷。残り 4 を末尾へ。que ＝ {2, 4}、done ＝ 8。"
        "4回目：2 を外し、2ページ印刷。残り0なので戻さない。que ＝ {4}、done ＝ 10。ここで止める。"
        "〔検算〕疑似言語を Python で再現して各回を記録し、手で追った状態と一致することを確認。誤答は、3回目で止めた場合・残り0も戻した場合・done に毎回 p を加えた場合を、それぞれ再現したコードから求めた。"
    )
    q["explain"] = [TABLE(["回", "取り出した x", "印刷した n", "処理", "処理後の que", "done"],
                          [[str(i), str(x), str(n), a, braces(qq), str(d)] for i, x, n, a, qq, d in tr],
                          "追跡表（始めは que ＝ {5, 2, 7}、p ＝ 3、done ＝ 0）")]
    return q


def build():
    lib.LOG.clear()
    qa, qb = [q_a1(), q_a2()], [q_b1(), q_b2()]
    for q in qa + qb:
        check_question(q)
    assert len({q["correct"] for q in qa + qb}) == 4
    sa, sb = sum(q["expected_seconds"] for q in qa), sum(q["expected_seconds"] for q in qb)
    assert sa <= 180 and sb <= 600
    log("正解の位置:", " ".join(f"{q['id']}={q['correct']}" for q in qa + qb), "／A想定合計", sa, "秒・B想定合計", sb, "秒")
    return {
        "format": "fe-daily-plan-v1", "date": D21, "planId": "plan-20261221-v1", "examDate": EXAM,
        "author": "GPTの作問指示（20261221_001）に沿ってClaudeが作問・検算",
        "goal": "試験前の初見演習。科目Bは時間を測って2問に回答し、5分で切り替えられたかを確かめる。",
        "note": "科目Aと科目Bは別々のセットなので、別々の空き時間に受験できます。セットの日付と実際に解く日は別で構いません。解説・復習の時間は受験時間に含みません。",
        "sets": [
            {"setId": "daily-20261221-A01", "subject": "A", "title": "科目A 2問", "goal": "設問で求める値を確かめてから解く。",
             "advice": "設問で求める値を先に確認し、途中で求めた値と答えを分けてメモする。",
             "detail": "基数変換1問、IP アドレスの範囲1問。", "limitSec": 180, "limitNote": "科目A本番の平均 90分÷60問＝1問90秒 × 2問", "questions": qa},
            {"setId": "daily-20261221-B01", "subject": "B", "title": "科目B 2問", "goal": "求めるものを先に確認し、時間内に2問とも回答する。",
             "advice": B_ADVICE2, "detail": "二次元配列の1問、キューの1問。", "limitSec": 600,
             "limitNote": "科目B本番の平均 100分÷20問＝1問300秒 × 2問", "questions": qb},
        ],
    }


def main():
    plan = build()
    path = os.path.join(ROOT, "src", "daily", "data", D21 + ".json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            assert json.load(f).get("planId") == plan["planId"], f"{path} に別の計画が登録済み（上書きしない）"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=1)
        f.write("\n")
    lib.DATE = D21
    lib.write_manuscript(plan)
    with open(os.path.join(OUT_DIR, "20261221_check.log"), "w", encoding="utf-8") as f:
        f.write("\n".join(lib.LOG) + "\n")
    print("\n".join(lib.LOG))


if __name__ == "__main__":
    main()
