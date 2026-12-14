# -*- coding: utf-8 -*-
"""2026-12-13 の「今日の学習」セット（科目A 2問・科目B 2問）を生成し、検算する。

依頼：project-management mailbox/FE/GPT_to_Claude/20261214_001_daily_20261213_14_authoring.md
基点：fe-quiz 8effd0539ec6efe518fb9573f9594f63c84da430（12/12 分の作業コミット。main は d55573b）

  A1 2進小数から16進への変換                    D1213A01（新規）
  A2 指標アドレス指定で参照先の値を求める          D1213A02（新規）
  B1 指定値以上の最初の位置（初期状態から、重複値あり）D1213B01（類題：D1212B01）
  B2 キュー：未完了タスクを末尾に戻し、指定時刻の状態  D1213B02（類題：D1113B02）

模試（MA01・MA11）と同じ技能だが、数値・問い方は新規。
実行: python3 -I tools/daily/build_20261213.py （リポジトリのルートで）
"""
import os, sys, json
from fractions import Fraction
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_20261114 as lib  # noqa: E402
from build_20261114 import P, CODE, TABLE, check_question  # noqa: E402
from build_20261203 import place, finish, lab  # noqa: E402
from build_20261206 import sim_b2 as lower_bound_trace, B2_CODE as LB_CODE  # noqa: E402
from build_20261209 import from_state, braces  # noqa: E402

ROOT = lib.ROOT
OUT_DIR = lib.OUT_DIR
log = lib.log
DATE = "2026-12-13"
B_ADVICE = "解く前に「何を答えるか」を1行メモする。選択に詰まったら、5分を目安に保留するか仮に選んで、次の問題へ進む。"


def common(qid, subject, field, cat, topic, skill, measures, sec, review_of):
    return {
        "id": qid, "version": 1, "subject": subject, "field": field, "cat": cat, "topic": topic,
        "skill": skill, "measures": measures, "difficulty": "標準", "expected_seconds": sec,
        "kind": "similar" if review_of else "new", "review_of": review_of, "related_to": None,
        "source_style": f"IPA本番形式準拠・オリジナル（{DATE} 新作）",
    }


# ------------------------------------------------------------------ A1 2進小数 → 16進
def bin_to_frac(s):
    ip, fp = s.split(".")
    v = Fraction(int(ip, 2))
    for k, ch in enumerate(fp, 1):
        v += Fraction(int(ch), 2 ** k)
    return v


def frac_to_hex(v, digits=4):
    ip = int(v)
    f = v - ip
    out = []
    for _ in range(digits):
        f *= 16
        out.append("0123456789ABCDEF"[int(f)])
        f -= int(f)
        if f == 0:
            break
    return f"{ip:X}." + "".join(out)


def q_a1():
    b = "1101.101"
    v = bin_to_frac(b)
    ok = frac_to_hex(v)
    # 誤答：小数部を左に0を補って4桁にした（.0101）／小数点を無視して右から4桁ずつ区切った／整数部を10進のまま書いた
    ip, fp = b.split(".")
    left_pad = f"{int(ip, 2):X}." + f"{int(fp.zfill(4), 2):X}"
    no_point = f"{int(ip + fp, 2):X}"
    dec_int = f"{int(ip, 2)}." + ok.split(".")[1]
    log("A01:", b, "＝", v, "（10進）→", ok, "／小数部を左に補った", left_pad, "／小数点を無視", no_point, "／整数部を10進", dec_int)
    assert v == Fraction(109, 8) and ok == "D.A"
    assert bin_to_frac(b) == int("DA", 16) / Fraction(16)   # D.A（16進）＝ 0xDA ÷ 16 で値が一致
    assert len({ok, left_pad, no_point, dec_int}) == 4
    items = place([
        (ok, "正解"),
        (left_pad, "小数部 101 を、左に0を補って 0101 とした（小数部は右に0を補う）"),
        (no_point, "小数点を無視し、全体を右から4桁ずつ区切った"),
        (dec_int, "整数部 1101 を10進数の13のまま書いた"),
    ], 2)
    q = common("D1213A01", "A", "テクノロジ", "基礎理論（基数変換）", "2進数の小数を、小数点を基準に4桁ずつ区切って16進数に直す",
               "計算", "基数変換：小数点を基準に整数部は左へ、小数部は右へ4桁ずつ区切る。小数部の0の補い方", 70, None)
    q["body"] = [P(f"2進数 {b} を16進数で表したものはどれか。")]
    finish(q, items, lambda v: {"text": v})
    l, n, d = lab(q, "小数部 101"), lab(q, "小数点を無視"), lab(q, "整数部 1101")
    q["explanation"] = (
        "16進数の1桁は2進数の4桁に当たる。小数点を基準に、整数部は小数点から左へ、小数部は小数点から右へ4桁ずつ区切る。"
        "整数部 1101 は D（13）。小数部 101 は右に0を補って 1010 とし、A（10）。よって D.A。"
        f"{l}は小数部の左に0を補っていて、値が変わってしまう。{n}は小数点を無視している。{d}は整数部を10進数のまま書いている。"
        "〔検算〕2進数 1101.101 を分数で 109/8（13.625）と求め、16進数 D.A（13 ＋ 10/16）と同じ値であることを確認。誤答の3つは、各誤りの型を再現した変換の結果と一致。"
    )
    q["explain"] = [TABLE(["部分", "2進数（4桁ずつ）", "16進数"], [
        ["整数部", "1101", "D"], ["小数部", "101 → 1010（右に0を補う）", "A"]], "小数点を基準に4桁ずつ区切る")]
    return q


# ------------------------------------------------------------------ A2 指標アドレス指定
MEM = {200: 500, 230: 260, 260: 900, 500: 40}


def q_a2():
    addr, ix = 200, 30
    ea = addr + ix
    ok = MEM[ea]
    direct = MEM[addr]
    indirect = MEM[MEM[ea]]               # 指標で得た番地230の内容260を、さらに番地として参照した値
    std_indirect = MEM[MEM[addr]]         # 標準の間接アドレス指定（番地200の内容500を番地とする）＝ 選択肢にない
    log("A02: 有効アドレス", ea, "→ 取り出す値", ok, "／有効アドレスそのもの", ea, "／直接", direct, "／指標の結果をさらに参照", indirect, "／（参考）標準の間接アドレス指定", std_indirect)
    assert (ea, ok) == (230, 260) and len({ok, ea, direct, indirect}) == 4
    assert std_indirect == 40 and std_indirect not in {ok, ea, direct, indirect}
    items = place([
        (str(ok), "正解"),
        (str(ea), "有効アドレス（230）そのものを答え、その番地の内容を取り出していない"),
        (str(direct), "指標レジスタの値を加えず、アドレス部の番地200の内容を取り出した（直接アドレス指定）"),
        (str(indirect), "指標を加えて得た番地230の内容260を、さらに番地として参照し、番地260の内容を取り出した（参照を1回多く行った）"),
    ], 0)
    q = common("D1213A02", "A", "テクノロジ", "コンピュータ構成（アドレス指定）", "命令のアドレス部と指標レジスタの値から有効アドレスを求め、主記憶から取り出される値を選ぶ",
               "計算", "指標アドレス指定：有効アドレス＝アドレス部＋指標レジスタ、その番地の内容を取り出す（模試 MA11 と同じ技能・数値は新規）", 80, None)
    q["body"] = [
        P("主記憶の一部に、次の値が格納されている。"),
        TABLE(["番地", "格納されている値"], [[str(k), str(v)] for k, v in sorted(MEM.items())], "主記憶"),
        P(f"命令のアドレス部の値が {addr}、指標レジスタの値が {ix} のとき、指標アドレス指定方式によって主記憶から取り出される値はどれか。"),
    ]
    finish(q, items, lambda v: {"text": v})
    e, dr, ind = lab(q, "有効アドレス（230）"), lab(q, "指標レジスタの値を加えず"), lab(q, "指標を加えて得た")
    q["explanation"] = (
        f"指標アドレス指定では、アドレス部の値に指標レジスタの値を加えた {addr} ＋ {ix} ＝ {ea} が有効アドレス。番地{ea}の内容 {ok} が取り出される。"
        f"{e}は有効アドレスの数値そのもの。{dr}は番地{addr}の内容で、直接アドレス指定の結果。{ind}は、指標を加えて得た番地{ea}の内容 {ok} をさらに番地として参照し、番地{MEM[ea]}の内容を取り出していて、参照が1回多い。"
        f"なお、標準の間接アドレス指定は、アドレス部の番地{addr}の内容 {direct} を番地として、番地{direct}の内容 {MEM[direct]} を取り出す方式で、この問題の選択肢にはない。"
        "〔検算〕主記憶の表から、有効アドレス230の内容が260であることを確認。誤答の3つは、有効アドレスそのもの（230）・番地200の内容（500）・番地230の内容を番地とした参照先の内容（900）として表から求めた値と一致し、4つの値は互いに異なる。標準の間接アドレス指定の値（40）は選択肢にないことも確認。"
    )
    q["explain"] = [TABLE(["方式", "参照する番地", "取り出す値"], [
        ["指標アドレス指定", f"{addr} ＋ {ix} ＝ {ea}", str(ok)],
        ["（参考）直接アドレス指定", str(addr), str(direct)],
        ["（誤り）番地230の内容 260 をさらに番地として参照", str(MEM[ea]), str(indirect)],
        ["（参考）標準の間接アドレス指定", f"番地{addr}の内容 {direct}", str(MEM[direct])]], "有効アドレスと取り出す値")]
    return q


# ------------------------------------------------------------------ B1 二分探索（初期状態から）
B1_DATA = [1, 3, 3, 3, 3, 6, 9]
B1_X = 3
HAND_B1 = [
    (1, 1, 8, 4, 3, False, 1, 4),
    (2, 1, 4, 2, 3, False, 1, 2),
    (3, 1, 2, 1, 1, True, 2, 2),
]


def plain_search(a, x):
    """一致したら終了する通常の二分探索（混同の再現用）：(回数, 見つかった位置)"""
    A = [None] + list(a)
    lo, hi, n = 1, len(a), 0
    while lo <= hi:
        n += 1
        mid = (lo + hi) // 2
        if A[mid] == x:
            return n, mid
        if A[mid] < x:
            lo = mid + 1
        else:
            hi = mid - 1
    return n, None


def q_b1():
    tr, ans = lower_bound_trace(B1_DATA, B1_X)
    log("B01: 追跡", tr, "／戻り値", ans)
    assert tr == HAND_B1, "手で追った状態とシミュレーションが一致しない"
    assert ans == next(i for i, v in enumerate(B1_DATA, 1) if v >= B1_X) == 2
    n0 = len(B1_DATA) + 1
    ok = from_state(B1_DATA, B1_X, 1, n0)
    assert ok == (3, 2)
    le = from_state(B1_DATA, B1_X, 1, n0, mode="le")
    minus = from_state(B1_DATA, B1_X, 1, n0, mode="minus")
    plain = plain_search(B1_DATA, B1_X)
    log("B01: 呼出しから終了まで (回数, 戻り値)", ok, "／等しいときも left を進めた", le, "／right ← mid − 1", minus, "／一致で終了する探索", plain)
    assert len({ok, le, minus, plain}) == 4
    items = place([
        (ok, "正解"),
        (plain, "一致したらそこで終わる通常の二分探索と取り違え、最初に一致した位置で止めた"),
        (le, "a[mid] が x と等しいときも left ← mid ＋ 1 とした（x と等しい要素を飛び越した）"),
        (minus, "right ← mid − 1 とし、x 以上である a[mid] の位置を候補から外した"),
    ], 1)
    q = common("D1213B01", "B", "アルゴリズムとプログラミング", "探索（二分探索）", "同じ値が4つ並ぶ配列で、指定値以上の最初の位置を、呼出しの初期状態から求める",
               "追跡", "二分探索：初期状態からの回数と戻り値、一致しても終わらずに最初の位置まで狭める（D1212B01 と別の配列・初期状態から）", 200, "D1212B01")
    q["body"] = [
        P("関数 lowerBound は、昇順に整列された整数型の配列 a から、値が x 以上である最初の要素の要素番号を返す。そのような要素がないときは、a の要素数 ＋ 1 を返す。ここで、配列の要素番号は1から始まる。"),
        P("まだ比較の対象となる要素番号の範囲は、left 以上 right 未満である。関数が最終的に返す位置は、left 以上 right 以下にある。÷ は整数の除算で、商の小数点以下を切り捨てる。"),
        P(f"a が {braces(B1_DATA)}、x が {B1_X} のときに lowerBound(a, x) を呼び出した。"),
        P("関数が終了するまでに行われる while 文の繰返しの回数と、関数の戻り値の組合せとして、正しいものはどれか。"),
        P("〔プログラム〕"),
        CODE(LB_CODE),
    ]
    q["choice_header"] = ["繰返しの回数", "戻り値"]
    finish(q, items, lambda v: {"cols": [f"{v[0]}回", "—" if v[1] is None else str(v[1])]})
    q["explanation"] = (
        "始めは left ＝ 1、right ＝ 8。1回ごとに mid・a[mid]・比較・比較後の left・right を書き、left ＜ right が成り立たなくなったら終了する。"
        "1回目：mid ＝ 4、a[4] ＝ 3。3 ＜ 3 は成り立たないので right ← 4。a[4] は x と等しいが、この関数はここで終わらず、より前に x 以上の要素がないかを調べ続ける。"
        "2回目：left ＝ 1、right ＝ 4。mid ＝ 2、a[2] ＝ 3。right ← 2。"
        "3回目：left ＝ 1、right ＝ 2。mid ＝ 1、a[1] ＝ 1。1 ＜ 3 なので left ← 2。"
        "left ＝ right ＝ 2 で終了する。繰返しは3回、戻り値は2（3が並ぶうちの最初の位置）。"
        "〔検算〕疑似言語を Python で再現して各回を記録し、手で追った状態と一致することを確認。戻り値が「x 以上の最初の位置」と一致することを確認。誤答は、一致で終わる通常の二分探索・等しいときも left を進めた場合・right ← mid − 1 とした場合を、それぞれ再現した計算から求めた。"
    )
    rows = [[str(n), f"{a0}, {b0}", str(m), str(v), f"{v} ＜ {B1_X} が成り立つ" if lt else f"{v} ＜ {B1_X} が成り立たない",
             f"left ← {m} ＋ 1" if lt else f"right ← {m}", f"{a1}, {b1}"] for n, a0, b0, m, v, lt, a1, b1 in tr]
    rows.append(["—", f"{tr[-1][6]}, {tr[-1][7]}", "—", "—", "left ＜ right が成り立たない", "終了", f"戻り値 {ans}"])
    q["explain"] = [TABLE(["回", "比較前の left, right", "mid", "a[mid]", "比較の結果", "更新", "比較後の left, right"], rows,
                          "追跡表（left, right は、まだ比較の対象となる範囲 left 以上 right 未満を表す）")]
    return q


# ------------------------------------------------------------------ B2 キュー：未完了タスクを末尾に戻す
REM0 = [3, 5, 1]
B2_Q, B2_END = 2, 5
B2_CODE = (
    "大域: 整数型の配列: rem ← {3, 5, 1}\n"
    "\n"
    "○schedule(整数型: q, 整数型: tEnd)\n"
    "  整数型: t ← 0\n"
    "  整数型: id, run\n"
    "  while (t ＜ tEnd and que が空でない)\n"
    "    id ← que.dequeue()\n"
    "    run ← rem[id] と q のうち小さい方の値\n"
    "    rem[id] ← rem[id] − run\n"
    "    t ← t ＋ run\n"
    "    if (rem[id] ＞ 0)\n"
    "      que.enqueue(id)\n"
    "    endif\n"
    "  endwhile"
)
HAND_B2 = [  # 処理後の時刻, 実行したタスク, 実行後の残り, 処理後の並び（先頭→末尾）
    (2, 1, 1, [2, 3, 1]),
    (4, 2, 3, [3, 1, 2]),
    (5, 3, 0, [1, 2]),
    (6, 1, 0, [2]),
    (8, 2, 1, [2]),
    (9, 2, 0, []),
]


def sim_b2(q, t_end, front=False):
    rem = [None] + list(REM0)
    que, t, tr = deque([1, 2, 3]), 0, []
    while t < t_end and que:
        i = que.popleft()
        run = min(rem[i], q)
        rem[i] -= run
        t += run
        if rem[i] > 0:
            (que.appendleft if front else que.append)(i)
        tr.append((t, i, rem[i], list(que)))
    return tr, list(que), rem[1:]


def show(qu, rem):
    return braces(qu) + "（残り " + "、".join(f"{i}:{rem[i - 1]}" for i in qu) + "）" if qu else "{}（空）"


def q_b2():
    full, _, _ = sim_b2(B2_Q, 99)
    log("B02: 追跡（最後まで）", full)
    assert full == HAND_B2, "手で追った状態とシミュレーションが一致しない"
    tr, que, rem = sim_b2(B2_Q, B2_END)
    ok = show(que, rem)
    _, q4, r4 = sim_b2(B2_Q, 4)
    _, q6, r6 = sim_b2(B2_Q, 6)
    _, qf, rf = sim_b2(B2_Q, B2_END, front=True)
    v4, v6, vf = show(q4, r4), show(q6, r6), show(qf, rf)
    log("B02: tEnd ＝ 5 の終了時", ok, "／時刻4で止めた", v4, "／時刻6まで進めた", v6, "／先頭に戻した", vf)
    assert (que, rem) == ([1, 2], [1, 3, 0]) and len({ok, v4, v6, vf}) == 4
    items = place([
        (ok, "正解"),
        (v4, "時刻4の時点で止めた（1回分早く止めた。t ＝ 4 では t ＜ 5 が成り立つので、まだ続ける）"),
        (v6, "時刻が5を過ぎて6になるまで処理を続けた（終了条件を1回分超えて進めた）"),
        (vf, "未完了のタスクを que の先頭に戻した（enqueue は末尾に追加する）"),
    ], 3)
    q = common("D1213B02", "B", "アルゴリズムとプログラミング", "キュー（ラウンドロビン）", "未完了のタスクを待ち行列の末尾に戻しながら順に実行する処理で、指定した時刻で止めたときの並びと残り時間を求める",
               "追跡", "キュー：1回の実行時間 q、未完了なら末尾に戻す、時刻 tEnd で止める（指定時点）。追跡は時刻・残り・並び", 210, "D1113B02")
    q["body"] = [
        P("3つのタスク1〜3を、1台の装置で順番に少しずつ実行する。タスクの番号は待ち行列 que に入っており、配列 rem にはタスクごとの残りの実行時間が入っている。ここで、配列の要素番号は1から始まる。"),
        P("手続 schedule は、que の先頭のタスクを取り出し、最大 q の時間だけ実行する。実行後に残り時間があれば、そのタスクを que の末尾に戻す。時刻 t が tEnd 以上になるか、que が空になったら終了する。que.enqueue(x) は x を末尾に追加し、que.dequeue() は先頭の値を取り除いてその値を返す。"),
        P("que が {1, 2, 3}、rem が {3, 5, 1} のときに schedule(2, 5) を呼び出した。"),
        P("終了した直後の que の中身と、que にあるタスクの残り時間の組合せとして、正しいものはどれか。キューの中身は { } の中に先頭から末尾の順に書く。"),
        P("〔プログラム〕"),
        CODE(B2_CODE),
    ]
    finish(q, items, lambda v: {"text": v})
    q["explanation"] = (
        "時刻・実行したタスク・残り・並びを1行ずつ書く。while 文は、t ＜ 5 が成り立つ間だけ繰り返す。"
        "t ＝ 0：タスク1を2だけ実行し、残り1。末尾に戻して並びは {2, 3, 1}、t ＝ 2。"
        "t ＝ 2：タスク2を2だけ実行し、残り3。並びは {3, 1, 2}、t ＝ 4。"
        "t ＝ 4：タスク3を1だけ実行し、残り0なので戻さない。並びは {1, 2}、t ＝ 5。"
        "t ＝ 5 で t ＜ 5 が成り立たなくなり、終了する。que ＝ {1, 2}、残り時間はタスク1が1、タスク2が3。"
        "〔検算〕疑似言語を Python で再現して最後まで記録し、手で追った状態と一致することを確認。誤答は、時刻4で止めた場合・時刻6まで進めた場合・未完了のタスクを先頭に戻した場合を、それぞれ再現したコードから求めた。"
    )
    rows = [[str(t), f"タスク{i}", str(r), braces(qq), "◀ ここで終了（答え）" if t == B2_END else ("指定より先" if t > B2_END else "")] for t, i, r, qq in full]
    q["explain"] = [TABLE(["処理後の時刻", "実行したタスク", "実行後の残り", "処理後の並び（先頭→末尾）", "指定"], rows,
                          "追跡表（始めは t ＝ 0、並び {1, 2, 3}、残り {3, 5, 1}）")]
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
        "goal": "模試の解き直しで優先とされた基礎理論・構成と、二分探索・キューを、新しい数値で確かめる。",
        "note": "科目Aと科目Bは別々のセットなので、別々の空き時間に受験できます。解説・復習の時間は受験時間に含みません。",
        "sets": [
            {"setId": f"daily-{ymd}-A01", "subject": "A", "title": "科目A 2問",
             "goal": "基数変換とアドレス指定を、手順どおりに確かめる。",
             "advice": "何を基準に区切るか、どの番地の内容を取り出すかを先に確かめる。",
             "detail": "2進小数の16進変換1問、指標アドレス指定1問。",
             "limitSec": 180, "limitNote": "科目A本番の平均 90分÷60問＝1問90秒 × 2問", "questions": qa},
            {"setId": f"daily-{ymd}-B01", "subject": "B", "title": "科目B 2問",
             "goal": "止める位置と答えるものを確かめてから追う。",
             "advice": B_ADVICE,
             "detail": "二分探索を初期状態から終了まで追う1問、キューを指定の時刻まで追う1問。",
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
