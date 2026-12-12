# -*- coding: utf-8 -*-
"""2026-12-12 の「今日の学習」セット（科目A 2問・科目B 2問）を生成し、検算する。

依頼：project-management mailbox/FE/GPT_to_Claude/20261212_003_daily_20261212_authoring.md（v1.0。20261212_002 を置換）
基点：fe-quiz main d55573bcc6e9baa783069d3b4343a6440664371a

  A1 稼働率（MTBF・MTTR と並列構成）の短い数値計算   D1212A01（新規）
  A2 セキュリティの事例（CSRF と対策）               D1212A02（新規）
  B1 二分探索の間隔反復（途中から終了まで）          D1212B01（類題：D1210B01）
  B2 キューの複合トレース（指定回・更新値の参照）     D1212B02（新規）

検算：分数による計算・誤答の再現・攻撃と対策の対応表・手で追った状態との照合。
実行: python3 -I tools/daily/build_20261212.py （リポジトリのルートで）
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
DATE = "2026-12-12"
B_ADVICE = "解く前に「どこから始め、どこで止め、何を答えるか」をメモする。1問に5分かけても答えが決まらないときは、仮に選ぶか保留して次の問題へ進む。見直しは残り時間の範囲で行い、最後に未回答の問題を残さない。"


def common(qid, subject, field, cat, topic, skill, measures, sec, review_of):
    return {
        "id": qid, "version": 1, "subject": subject, "field": field, "cat": cat, "topic": topic,
        "skill": skill, "measures": measures, "difficulty": "標準", "expected_seconds": sec,
        "kind": "similar" if review_of else "new", "review_of": review_of, "related_to": None,
        "source_style": f"IPA本番形式準拠・オリジナル（{DATE} 新作）",
    }


def dec(v):
    return f"{float(v):.3f}".rstrip("0").rstrip(".")


# ------------------------------------------------------------------ A1 稼働率（MTBF・MTTR と並列）
def q_a1():
    mtbf1, mttr1, mtbf2, mttr2 = 900, 100, 380, 20
    a1 = Fraction(mtbf1, mtbf1 + mttr1)
    a2 = Fraction(mtbf2, mtbf2 + mttr2)
    par = 1 - (1 - a1) * (1 - a2)
    log("A01: 稼働率 サーバ1", a1, "サーバ2", a2, "／並列", par, "=", float(par))
    assert (a1, a2, par) == (Fraction(9, 10), Fraction(19, 20), Fraction(199, 200))
    vals = [
        (par, "正解"),
        (a1 * a2, "直列の式（a1 × a2）で求めた。「どちらか一方が稼働していればよい」は並列"),
        ((1 - a1) * (1 - a2), "2台とも停止している確率（1 − 稼働率）で止め、1 から引いていない"),
        (max(a1, a2), "並列にしても、稼働率の高い1台の値と変わらないとした"),
    ]
    log("A01: 選択肢の値", [dec(v) for v, _ in vals])
    assert len({v for v, _ in vals}) == 4 and len({dec(v) for v, _ in vals}) == 4
    items = place([(dec(v), why) for v, why in vals], 1)
    q = common("D1212A01", "A", "マネジメント・テクノロジ", "システムの信頼性（稼働率）", "MTBF と MTTR から2台のサーバの稼働率を求め、どちらか一方が稼働すればよい構成の稼働率を求める",
               "計算", "稼働率：MTBF ÷ (MTBF ＋ MTTR) を自分で選び、条件「どちらか一方が稼働していればよい」から並列の式を選ぶ", 80, None)
    q["body"] = [
        P("2台のサーバで Web サービスを提供している。サーバ1の MTBF は900時間、MTTR は100時間、サーバ2の MTBF は380時間、MTTR は20時間である。"),
        P("このサービスは、2台のうちどちらか一方のサーバが稼働していれば提供できる。サービスの稼働率はいくらか。ここで、2台の故障は互いに影響しないものとする。"),
    ]
    finish(q, items, lambda v: {"text": v})
    b, c, d = lab(q, "直列の式"), lab(q, "2台とも停止"), lab(q, "並列にしても")
    q["explanation"] = (
        "各サーバの稼働率＝MTBF ÷ (MTBF ＋ MTTR)。サーバ1は 900 ÷ 1,000＝0.9、サーバ2は 380 ÷ 400＝0.95。"
        "「どちらか一方が稼働していればよい」ので並列。サービスが止まるのは2台とも停止しているときで、その確率は (1 − 0.9) × (1 − 0.95)＝0.1 × 0.05＝0.005。"
        "稼働率＝1 − 0.005＝0.995。"
        f"{b}は直列（2台とも稼働しているときだけ提供できる）の式。{c}は2台とも停止する確率で、1 から引いていない。{d}は並列にしても1台の稼働率と変わらないとしていて、冗長化の効果を入れていない。"
        "〔検算〕分数（Fraction）で、各サーバの稼働率 9/10・19/20 と、並列の稼働率 199/200＝0.995 を確認。誤答の3つは、直列の式・停止確率で止める・高い方の1台、の各計算を再現した値と一致することを確認。"
    )
    q["explain"] = [TABLE(["段階", "式", "値"], [
        ["サーバ1の稼働率", "900 ÷ (900 ＋ 100)", "0.9"],
        ["サーバ2の稼働率", "380 ÷ (380 ＋ 20)", "0.95"],
        ["2台とも停止する確率", "(1 − 0.9) × (1 − 0.95)", "0.005"],
        ["並列の稼働率", "1 − 0.005", "0.995"]], "稼働率 → 並列の稼働率")]
    return q


# ------------------------------------------------------------------ A2 セキュリティ（CSRF と対策）
A2_CHOICES = [  # (選択肢, 対策が防ぐ攻撃, 誤りの説明)
    ("重要な処理を行う画面のフォームに、セッションごとに生成した推測困難な値を埋め込み、送信された値をサーバ側で照合する。", "CSRF", "正解"),
    ("利用者が入力した値を Web ページに出力するときに、HTML の特殊文字をエスケープする。", "XSS", "XSS（クロスサイトスクリプティング）の対策で、他サイトから送らせた正規の形式のリクエストは防げない"),
    ("データベースへの問合せで、SQL 文を組み立てるときにプレースホルダを使う。", "SQLインジェクション", "SQL インジェクションの対策で、この事例の攻撃は SQL 文を改ざんしていない"),
    ("パスワードの最小文字数を増やし、一定回数ログインに失敗したらアカウントをロックする。", "パスワードの総当たり", "パスワードの総当たり攻撃の対策で、この事例では利用者は正規にログインしている"),
]


def q_a2():
    # 事例の特徴（ログイン済み利用者のブラウザから、他サイトの仕掛けで正規形式のリクエストが送られる）に対応する攻撃を判定
    case = {"ログイン済みの利用者": True, "他サイトの仕掛け": True, "正規の形式のリクエスト": True, "入力値の出力": False, "SQLの改ざん": False}
    attack = "CSRF" if case["ログイン済みの利用者"] and case["他サイトの仕掛け"] and case["正規の形式のリクエスト"] else None
    hits = [c for c, a, _ in A2_CHOICES if a == attack]
    log("A02: 事例の攻撃", attack, "／対策が一致する選択肢の数", len(hits))
    assert attack == "CSRF" and len(hits) == 1 and len({a for _, a, _ in A2_CHOICES}) == 4
    items = place([(c, why) for c, _, why in A2_CHOICES], 3)
    q = common("D1212A02", "A", "テクノロジ", "情報セキュリティ（Web アプリケーション）", "会員サイトで、利用者の知らないうちに登録情報が変更された事例から攻撃を見分け、有効な対策を選ぶ",
               "事例判断", "CSRF の事例：ログイン済みのブラウザから他サイトの仕掛けで正規の形式のリクエストが送られることを読み取り、対策を選ぶ", 70, None)
    q["body"] = [
        P("ある会員制の通販サイトでは、利用者がログインした状態で「登録メールアドレスの変更」画面からフォームを送信すると、そのままメールアドレスが変更される。"),
        P("ある利用者が、このサイトにログインしたまま、別のサイトに掲載されたリンクを開いた。その後、この利用者の登録メールアドレスが、利用者の知らない第三者のアドレスに変更されていた。調査の結果、リンク先のページに仕掛けがあり、利用者のブラウザから通販サイトのメールアドレス変更の処理に、正規の形式のリクエストが送信されていたことが分かった。"),
        P("この攻撃への対策として、通販サイトで行うものとして最も有効なものはどれか。"),
    ]
    finish(q, items, lambda v: {"text": v})
    x, s, p = lab(q, "XSS"), lab(q, "SQL"), lab(q, "パスワード")
    q["explanation"] = (
        "利用者がログインした状態のまま、別のサイトの仕掛けによって、利用者のブラウザから正規の形式のリクエストが送られている。これは CSRF（クロスサイトリクエストフォージェリ）。"
        "サーバは、ログイン中の利用者からの正しいリクエストと区別できないので、フォームにセッションごとの推測困難な値（トークン）を埋め込み、送信時に照合する。別のサイトの仕掛けはこの値を知ることができないので、不正なリクエストを拒否できる。"
        f"{x}は XSS の対策。{s}は SQL インジェクションの対策。{p}はパスワードの総当たり攻撃の対策で、どれもこの事例の攻撃は防げない。"
        "〔検算〕事例の特徴（ログイン済み・他サイトの仕掛け・正規の形式のリクエスト）から攻撃を CSRF と判定し、4つの選択肢が防ぐ攻撃がすべて異なり、CSRF を防ぐ選択肢が1つだけであることを確認。"
    )
    q["explain"] = [TABLE(["選択肢の対策", "防ぐ攻撃", "この事例に有効か"],
                          [[c[:24] + "…", a, "有効" if a == "CSRF" else "有効でない"] for c, a, _ in A2_CHOICES], "対策と攻撃の対応")]
    return q


# ------------------------------------------------------------------ B1 二分探索の間隔反復
B1_DATA = [4, 8, 8, 8, 13, 17, 22, 26, 31, 35]
B1_X = 8
B1_START = (1, 6)
HAND_B1 = [  # 回, 比較前 left, right, mid, a[mid], a[mid] < x, 比較後 left, right
    (1, 1, 11, 6, 17, False, 1, 6),
    (2, 1, 6, 3, 8, False, 1, 3),
    (3, 1, 3, 2, 8, False, 1, 2),
    (4, 1, 2, 1, 4, True, 2, 2),
]


def q_b1():
    tr, ans = lower_bound_trace(B1_DATA, B1_X)
    log("B01: 追跡（呼出しから）", tr, "／戻り値", ans)
    assert tr == HAND_B1, "手で追った状態とシミュレーションが一致しない"
    assert ans == next(i for i, v in enumerate(B1_DATA, 1) if v >= B1_X) == 2
    k0 = [t for t in tr if (t[6], t[7]) == B1_START]
    assert len(k0) == 1, "提示する途中の状態を実際に通らない"
    ok = from_state(B1_DATA, B1_X, *B1_START)
    assert ok == (len(tr) - k0[0][0], ans) == (3, 2)
    le = from_state(B1_DATA, B1_X, *B1_START, mode="le")
    minus = from_state(B1_DATA, B1_X, *B1_START, mode="minus")
    count_all = (len(tr), ans)
    log("B01: (1, 6) から終了まで (回数, 戻り値)", ok, "／等しいときも left を進めた", le, "／right ← mid − 1", minus, "／呼出しから数えた", count_all)
    assert len({ok, le, minus, count_all}) == 4
    items = place([
        (ok, "正解"),
        (le, "a[mid] が x と等しいときも left ← mid ＋ 1 とした（x と等しい要素を飛び越した）"),
        (minus, "right ← mid − 1 とし、x 以上である a[mid] の位置を返り値の候補から外した"),
        (count_all, "提示した状態からでなく、呼出しからの繰返しの回数を数えた"),
    ], 0)
    q = common("D1212B01", "B", "アルゴリズムとプログラミング", "探索（二分探索）", "同じ値が3つ並ぶ配列で、指定値以上の最初の位置を探す二分探索を、提示した途中の状態から終了まで進める",
               "追跡", "二分探索の間隔反復：提示した途中の状態からの回数と戻り値（3回）、終了条件、同じ値が並ぶときの最初の位置", 200, "D1210B01")
    q["body"] = [
        P("関数 lowerBound は、昇順に整列された整数型の配列 a から、値が x 以上である最初の要素の要素番号を返す。そのような要素がないときは、a の要素数 ＋ 1 を返す。ここで、配列の要素番号は1から始まる。"),
        P("まだ比較の対象となる要素番号の範囲は、left 以上 right 未満である。関数が最終的に返す位置は、left 以上 right 以下にある。÷ は整数の除算で、商の小数点以下を切り捨てる。while 文は、left ＜ right が成り立たなくなったときに終了する。"),
        P(f"a が {braces(B1_DATA)}、x が {B1_X} のときに lowerBound(a, x) を呼び出したところ、ある回の繰返しを終えた時点で left ＝ {B1_START[0]}、right ＝ {B1_START[1]} だった。この状態から関数が終了するまでに行われる while 文の繰返しの回数と、関数の戻り値の組合せとして、正しいものはどれか。"),
        P("〔プログラム〕"),
        CODE(LB_CODE),
    ]
    q["choice_header"] = ["繰返しの回数", "戻り値"]
    finish(q, items, lambda v: {"cols": [f"{v[0]}回", str(v[1])]})
    q["explanation"] = (
        "提示された状態の後から、1回ごとに比較前の left・right → mid → a[mid] → 比較 → 比較後の left・right を書き、left ＜ right が成り立たなくなったら終了する。"
        "1回目：left ＝ 1、right ＝ 6。mid ＝ 3、a[3] ＝ 8。8 ＜ 8 は成り立たないので right ← 3。"
        "2回目：left ＝ 1、right ＝ 3。mid ＝ 2、a[2] ＝ 8。8 ＜ 8 は成り立たないので right ← 2。"
        "3回目：left ＝ 1、right ＝ 2。mid ＝ 1、a[1] ＝ 4。4 ＜ 8 なので left ← 2。"
        "left ＝ right ＝ 2 となり終了する。繰返しは3回、戻り値は2。8 が3つ並ぶうち、最初の位置の2が返る。"
        "〔検算〕疑似言語を Python で再現して呼出しからの各回を記録し、手で追った状態と一致することを確認。提示した left ＝ 1、right ＝ 6 が実際に通る状態であること、戻り値が「x 以上の最初の位置」と一致することを確認。誤答は、等しいときも left を進めた場合・right ← mid − 1 とした場合・呼出しから数えた場合を、それぞれ再現した計算から求めた。"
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


# ------------------------------------------------------------------ B2 キューの複合トレース
B2_QUE = [5, 3, 7]
B2_K = 3
B2_CODE = (
    "○process(整数型: k)\n"
    "  整数型: i, x\n"
    "  for (i を 1 から k まで 1 ずつ増やす)\n"
    "    x ← que.dequeue() − d\n"
    "    if (x ＞ 0)\n"
    "      que.enqueue(x)\n"
    "      d ← d ＋ 1\n"
    "    endif\n"
    "  endfor"
)
HAND_B2 = [  # 回, 取り出した値, 使った d, 残り x, 処理, 処理後の que, 処理後の d
    (1, 5, 1, 4, "戻す", [3, 7, 4], 2),
    (2, 3, 2, 1, "戻す", [7, 4, 1], 3),
    (3, 7, 3, 4, "戻す", [4, 1, 4], 4),
    (4, 4, 4, 0, "完了", [1, 4], 4),
]


def sim_b2(que, k, no_update=False):
    q, d, tr = deque(que), 1, []
    for i in range(1, k + 1):
        v = q.popleft()
        used = d
        x = v - d
        if x > 0:
            q.append(x)
            if not no_update:
                d += 1
            act = "戻す"
        else:
            act = "完了"
        tr.append((i, v, used, x, act, list(q), d))
    return tr


def q_b2():
    tr = sim_b2(B2_QUE, 4)
    log("B02: 追跡", tr)
    assert tr == HAND_B2, "手で追った状態とシミュレーションが一致しない"
    log("B02: 手で追った1〜4回目の状態とシミュレーションが一致")
    st = lambda t: (t[5], t[6])
    ok, less, more = st(tr[B2_K - 1]), st(tr[B2_K - 2]), st(tr[B2_K])
    noupd = st(sim_b2(B2_QUE, B2_K, no_update=True)[-1])
    log("B02: 3回目の直後 (que, d)", ok, "／2回目", less, "／4回目", more, "／d を更新しなかった", noupd)
    assert len({json.dumps(v) for v in [ok, less, more, noupd]}) == 4
    items = place([
        (ok, "正解"),
        (noupd, "d ← d ＋ 1 を行わず、毎回 d ＝ 1 のまま引いた（更新した値を次の回に使っていない）"),
        (less, "2回目の繰返しを終えた直後の状態を答えた（早く止めた）"),
        (more, "4回目の繰返しを終えた直後の状態を答えた（1回先まで進めた）"),
    ], 2)
    q = common("D1212B02", "B", "アルゴリズムとプログラミング", "キュー", "取り出した値から加工量を引き、残りがあれば末尾に戻して加工量を増やす処理の、3回目を終えた直後のキューと加工量を求める",
               "追跡", "初見のキューの複合トレース：取出し・条件付きの戻し・前の回で更新した d の参照・指定回（3回目）", 200, None)
    q["body"] = [
        P("ある加工機は、待ち行列 que の先頭の部品を取り出し、残りの加工量から1回の加工量 d を引く。残りが0より大きければ部品を que の末尾に戻し、次の回の加工量 d を1増やす。残りが0以下なら、その部品の加工は完了で、que には戻さない。d は大域変数で、初期値は1である。"),
        P("待ち行列は Queue型 で表す。que.enqueue(x) は x を末尾に追加し、que.dequeue() は先頭の値を取り除いてその値を返す。キューの中身は { } の中に先頭から末尾の順に書く。"),
        P(f"que が {braces(B2_QUE)} のときに process({B2_K}) を呼び出した。{B2_K}回目の繰返しの処理を終えた直後の que の中身と d の値の組合せとして、正しいものはどれか。"),
        P("〔プログラム〕"),
        CODE("大域: 整数型: d ← 1\n\n" + B2_CODE),
    ]
    q["choice_header"] = ["que", "d"]
    finish(q, items, lambda v: {"cols": [braces(v[0]), str(v[1])]})
    q["explanation"] = (
        "1回ごとに、取り出した値・使った d・残り x・処理・処理後の que・処理後の d を1行ずつ書き、3回目の行で止める。d は、前の回で増やした後の値を使う。"
        "1回目：5 − 1 ＝ 4 ＞ 0 なので4を末尾に戻し、d ＝ 2。que ＝ {3, 7, 4}。"
        "2回目：3 − 2 ＝ 1 ＞ 0 なので1を末尾に戻し、d ＝ 3。que ＝ {7, 4, 1}。"
        "3回目：7 − 3 ＝ 4 ＞ 0 なので4を末尾に戻し、d ＝ 4。que ＝ {4, 1, 4}、d ＝ 4。ここが答え。"
        "4回目以降は指定より先の処理で、答えには使わない。"
        "〔検算〕疑似言語を Python で再現して各回の状態を記録し、手で追った1〜4回目の状態と一致することを確認。誤答は、2回目・4回目の直後の状態と、d を更新しなかった場合の3回目の直後の状態を、それぞれ再現したコードから求めた。"
    )
    q["explain"] = [TABLE(["回", "取り出した値", "使った d", "残り x", "処理", "処理後の que（先頭→末尾）", "処理後の d", "指定の回"],
                          [[str(i), str(v), str(u), str(x), "末尾に戻す" if a == "戻す" else "完了（戻さない）", braces(qq), str(dd),
                            "◀ 3回目の直後（答え）" if i == B2_K else ("指定より先" if i > B2_K else "")] for i, v, u, x, a, qq, dd in tr],
                          "追跡表（各行はその回の繰返しを終えた直後の状態。始めは d ＝ 1）")]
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
        "author": "GPTの作問依頼 v1.0（20261212_003）に沿ってClaudeが作問・検算",
        "goal": "これまでの弱点を別の題材で確かめ、本番の形式に近づける。科目Aは稼働率とセキュリティの事例、科目Bは二分探索の復習とキューの初見問題。",
        "note": "科目Aと科目Bは別々のセットなので、別々の空き時間に受験できます。解説・復習の時間は受験時間に含みません。",
        "sets": [
            {"setId": f"daily-{ymd}-A01", "subject": "A", "title": "科目A 2問",
             "goal": "条件から使う式を自分で選ぶ。事例の特徴から攻撃を見分ける。",
             "advice": "稼働率は「どちらか一方」か「両方」かを先に確かめる。事例問題は、何が起きたかを1行にまとめてから選ぶ。",
             "detail": "稼働率の計算1問、セキュリティの事例1問。",
             "limitSec": 180, "limitNote": "科目A本番の平均 90分÷60問＝1問90秒 × 2問", "questions": qa},
            {"setId": f"daily-{ymd}-B01", "subject": "B", "title": "科目B 2問",
             "goal": "どこから始め、どこで止め、何を答えるかをメモしてから追う。",
             "advice": B_ADVICE,
             "detail": "二分探索を途中から終了まで追う1問、キューの複合トレース1問。",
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
