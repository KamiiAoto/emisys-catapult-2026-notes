---
author: claudecode
created: 2026-12-06
tags: [開発/catapult, タスク, 分担]
---
# 分担（担当A〜D）と Issue

> **担当（2026-12-06 決定）**：担当A（リーダー）、担当B、担当C、担当D
>
> **一言で**：46件の Issue（#5〜#50）を、名前ではなく**担当A〜Dの4つの枠**に分けてラベルを付けた。誰がどの枠かが決まったら、claudecode に伝えれば Issue の担当者（Assignees）を設定する。名前は Public のリポジトリには書かない。

関連：[タスク分解](%E3%82%BF%E3%82%B9%E3%82%AF%E5%88%86%E8%A7%A3.md)、[タスク一覧_図](%E3%82%BF%E3%82%B9%E3%82%AF%E4%B8%80%E8%A6%A7_%E5%9B%B3.md)、MTG_2026-12-06_カンペ

## 0. 担当の表（まとめ）
| 枠       | 役割                                     | 12/8 までに持つ約束事        | 件数  | 比重（§3）       | 人（決まったら書く） |
| ------- | -------------------------------------- | -------------------- | --- | ------------ | ---------- |
| **担当A** | DB・API の土台・認証・公開・一通りの流れの確認（リーダー向け）     | C1 DB 設計、C6 チーム開発の準備 | 11  | 23%（＋リーダー業務） | **担当A**（リーダー） |
| **担当B** | 仮置きプログラム（読み取り・取込み・見張り）と、仮置き・質問・回答の API | C3 目印の書式、C4 サンプル     | 10  | 24%          | **担当B** |
| **担当C** | フロント（全画面）、API 仕様、画面と API のつなぎ込み        | C2 API 仕様            | 12  | 29%          | **担当C** |
| **担当D** | コード構造グラフと AI（言い換え・洗い出し）（グラフ化の発案者向け）    | G0 グラフの仕様、C5 AI の使い方 | 10  | 23%（不確かさ大）   | **担当D** |
| 全員      | スライド・リハーサル・最終発表                        | —                    | 3   | —            | 全員         |

GitHub ではラベル `担当A`〜`担当D`・`全員` で絞り込める。

## 1. 枠ごとの中身（区切りごと）
| 枠 | 役割 | ① 〜12/8 | ② 〜12/15 | ③ 〜12/22 | ④ 〜12/29 | ⑥ 〜1/15 | 件数 |
|---|---|---|---|---|---|---|---|
| **担当A** | DB・API の土台・認証・公開（リーダー向け） | [#5](https://github.com/KamiiAoto/emisys-catapult-2026/issues/5) C1 DB 設計を確定する<br>[#10](https://github.com/KamiiAoto/emisys-catapult-2026/issues/10) C6 チーム開発の準備をする | [#12](https://github.com/KamiiAoto/emisys-catapult-2026/issues/12) D1 マイグレーション・モデル・ダミーデータを作る<br>[#20](https://github.com/KamiiAoto/emisys-catapult-2026/issues/20) B1 認証と権限を作る<br>[#25](https://github.com/KamiiAoto/emisys-catapult-2026/issues/25) B6 お客様の回答 URL を発行する<br>[#26](https://github.com/KamiiAoto/emisys-catapult-2026/issues/26) O1 Laravel Cloud の初期設定をして初回公開する | [#36](https://github.com/KamiiAoto/emisys-catapult-2026/issues/36) O3 最低限の安全対策をする<br>[#34](https://github.com/KamiiAoto/emisys-catapult-2026/issues/34) I2 一通りの流れを通して確かめる<br>[#35](https://github.com/KamiiAoto/emisys-catapult-2026/issues/35) I3 12/22 に見せるデモの範囲を決める | [#43](https://github.com/KamiiAoto/emisys-catapult-2026/issues/43) P3 README とセットアップ手順を更新する | [#46](https://github.com/KamiiAoto/emisys-catapult-2026/issues/46) S1 発表の構成とデモ台本を作る | 11 |
| **担当B** | 仮置きプログラム（読み取り・取込み・見張り）と仮置き・質問・回答 API | [#7](https://github.com/KamiiAoto/emisys-catapult-2026/issues/7) C3 目印の書式と仮置きプログラムの入出力を決める<br>[#8](https://github.com/KamiiAoto/emisys-catapult-2026/issues/8) C4 サンプルの「お客様のプロジェクト」を作る | [#27](https://github.com/KamiiAoto/emisys-catapult-2026/issues/27) K1 仮置きプログラム（目印の読み取り）を単体で作る<br>[#22](https://github.com/KamiiAoto/emisys-catapult-2026/issues/22) B3 仮置き API を作る<br>[#23](https://github.com/KamiiAoto/emisys-catapult-2026/issues/23) B4 質問 API を作る<br>[#24](https://github.com/KamiiAoto/emisys-catapult-2026/issues/24) B5 回答 API を作る | [#30](https://github.com/KamiiAoto/emisys-catapult-2026/issues/30) K2 取込み結果を DB に反映する<br>[#31](https://github.com/KamiiAoto/emisys-catapult-2026/issues/31) K3 見張り（警告の判定）を作る | [#44](https://github.com/KamiiAoto/emisys-catapult-2026/issues/44) X2 （発展）git の差分で回答後に直ったかを判定する<br>[#41](https://github.com/KamiiAoto/emisys-catapult-2026/issues/41) P1 デモ用データとサンプルを仕上げる |  | 10 |
| **担当C** | フロント（全画面）と API 仕様・画面とのつなぎ込み | [#6](https://github.com/KamiiAoto/emisys-catapult-2026/issues/6) C2 API 仕様を作る | [#13](https://github.com/KamiiAoto/emisys-catapult-2026/issues/13) F0 フロントの土台を作る<br>[#14](https://github.com/KamiiAoto/emisys-catapult-2026/issues/14) F1 ログイン画面を作る<br>[#15](https://github.com/KamiiAoto/emisys-catapult-2026/issues/15) F2 プロジェクト一覧・作成・取込みの画面を作る<br>[#16](https://github.com/KamiiAoto/emisys-catapult-2026/issues/16) F3 仮置き一覧の画面を作る<br>[#17](https://github.com/KamiiAoto/emisys-catapult-2026/issues/17) F4 仮置き詳細と質問作成の画面を作る<br>[#18](https://github.com/KamiiAoto/emisys-catapult-2026/issues/18) F5 質問詳細の画面を作る<br>[#19](https://github.com/KamiiAoto/emisys-catapult-2026/issues/19) F6 お客様の回答フォームを作る<br>[#21](https://github.com/KamiiAoto/emisys-catapult-2026/issues/21) B2 プロジェクト API を作る | [#33](https://github.com/KamiiAoto/emisys-catapult-2026/issues/33) I1 画面をモックから本物の API に切り替える<br>[#32](https://github.com/KamiiAoto/emisys-catapult-2026/issues/32) A2 質問作成に AI 言い換えを組み込む | [#42](https://github.com/KamiiAoto/emisys-catapult-2026/issues/42) P2 バグを直し、見た目を整える |  | 12 |
| **担当D** | コード構造グラフと AI（言い換え・洗い出し） | [#11](https://github.com/KamiiAoto/emisys-catapult-2026/issues/11) G0 コード構造グラフの仕様を決める<br>[#9](https://github.com/KamiiAoto/emisys-catapult-2026/issues/9) C5 AI の使い方を決める | [#29](https://github.com/KamiiAoto/emisys-catapult-2026/issues/29) G1 コード構造グラフを生成する（単体）<br>[#28](https://github.com/KamiiAoto/emisys-catapult-2026/issues/28) A1 AI 言い換えを単体で作る | [#37](https://github.com/KamiiAoto/emisys-catapult-2026/issues/37) G2 仮置き（KARI）をグラフのノードに結びつける<br>[#38](https://github.com/KamiiAoto/emisys-catapult-2026/issues/38) G3 つながっていない部分を AI で洗い出す<br>[#39](https://github.com/KamiiAoto/emisys-catapult-2026/issues/39) G5 コード構造グラフを画面に表示する | [#40](https://github.com/KamiiAoto/emisys-catapult-2026/issues/40) G4 AI の候補をダブルチェックする（独立 AI ＋人の承認）<br>[#45](https://github.com/KamiiAoto/emisys-catapult-2026/issues/45) X3 （発展）作る前に未決を洗い出して先に質問する | [#49](https://github.com/KamiiAoto/emisys-catapult-2026/issues/49) S5 デモ動画を録画する（予備） | 10 |
| **全員** | 全員でやる |  |  |  |  | [#47](https://github.com/KamiiAoto/emisys-catapult-2026/issues/47) S2 発表スライドを作る<br>[#48](https://github.com/KamiiAoto/emisys-catapult-2026/issues/48) S3 発表のリハーサルをする<br>[#50](https://github.com/KamiiAoto/emisys-catapult-2026/issues/50) S4 最終発表をする | 3 |

## 2. この分け方にした理由
- **紙芝居の4つの担当（フロント／バックエンド／DB／仮置きプログラム）を土台に**、決定したグラフ化と AI を1つの枠にまとめた。
- **全員が ① の約束事を1つ以上持つ**（A：C1 DB 設計・C6 準備、B：C3 目印の書式・C4 サンプル、C：C2 API 仕様、D：G0 グラフの仕様・C5 AI の使い方）。12/8 に誰も手持ち無沙汰にならない。
- **C2 API 仕様は C（フロント）**：仕様は「紙芝居の画面ごとに必要なデータ」から作るので、画面を作る人が書くと漏れにくい。C1（A）と相談しながら進める。
- **B は仮置き・質問・回答の API も持つ**：見張り（K3）が仮置きの状態と回答の状態を使うので、同じ人が持つと境目が減る。
- **A はリーダー向け**：DB・認証・公開・一通りの流れの確認（I2）など、全体を見る位置。毎週のくり返し（メンターMTG準備・ボード整理・develop → main）もここ。
- **D はグラフ化の発案者向け**：グラフと、グラフが使う AI（A1 言い換え・G3 洗い出し）をまとめた。
- 件数は 10〜12 件でほぼ均等。③ 以降は担当に固執せず、空いた人がボードの「未着手」を取る。

## 3. 開発の比重（重さの見積もり）
重さは **小＝1・中＝2・大＝3** の点数（目安：小は半日〜1日、中は2〜3日、大は4日以上か、やり方がまだ決まっていないもの）。発展（X2・X3）は余裕があればなので別に数えた。毎週のくり返し（メンターMTG準備・ボード整理・develop → main）は点数に入れていないが、担当A に毎週かかる。

| 枠 | 必須の重さ | 比重 | 発展 | ① 〜12/8 | ② 〜12/15 | ③ 〜12/22 | ④ 〜12/29 | ⑥ 発表 | 重さの中身 |
|---|---|---|---|---|---|---|---|---|---|
| **担当A** | 20 | 23% ■■■■■■■■■ | — | 3 | 9 | 5 | 1 | 2 | 認証（B1）が一番重い。ほかは中くらいが多い。**＋リーダーの仕事（毎週）** |
| **担当B** | 21 | 24% ■■■■■■■■■■ | 3 | 4 | 9 | 6 | 2 | 0 | **大が3つ続く**（K1 → K2 → K3）。② から ③ が山で、遅れると MVP が遅れる |
| **担当C** | 25 | 29% ■■■■■■■■■■■■ | — | 3 | 15 | 5 | 2 | 0 | **一番重い**。土台（F0）・詳細画面（F4）・本物への切替（I1）が大。② に画面が集中 |
| **担当D** | 20 | 23% ■■■■■■■■■ | 2 | 3 | 5 | 8 | 3 | 1 | **見通しが一番立たない**（グラフの仕様が未確定）。大が4つ。③ 以降に重さが寄る |

**読み取り**
- 4枠の比重は **23〜29%**。C（フロント）だけ少し重い。ただし重さの**質**が違う：A は「リーダー業務の上乗せ」、B は「大が直列に続く（クリティカルパス）」、C は「量が多い」、D は「不確かさが大きい」。
- **② 〜12/15 は C（フロント）に画面が集中**する。A の D1 が終わったら、**A が F5 質問詳細（小）を持つ**と、A 21・C 24 でほぼ均等になる（メンターの「DB 待ちの間は画面を1つ持つ」と同じ）。
- **B の K1 → K2 → K3 は遅らせられない**。B の B3〜B5（API）は、詰まったら A に移せるように、ボードで早めに様子を見る。
- **D はG0（12/8）でグラフの最小版を小さく決める**のが一番の対策。決まらないと ③・④ の大が全部ふくらむ。
- 発展（X2・X3）は M3 の時点で、手が空いている枠が取る。

## 4. 担当が決まったら
- [x] 枠と人の対応を決める（担当A、担当B、担当C、担当D。2026-12-06）。**GitHub のユーザー名**も集める
- [x] GitHub ユーザー名：A＝`KamiiAoto`、B＝`takum1912`、C＝`soccershuya0925-cmyk`、D＝`ryo-tanaka-phys` → 全 Issue（#5〜#50）の Assignees を設定済み（2026-12-06）。PR #1〜#4・#51 にも §5.3 どおりレビューを依頼済み
- [ ] 入れ替えたい Issue があれば、ラベルを付け替える

## 5. レビューの担当案
main・develop は「ほかの人の承認1つ」がないとマージできない（リーダーも自分の PR は承認できない）。

### 5.1 ふだんの PR：A → B → C → D → A の順に回す
（担当Aの PR → 担当Bがレビュー、担当B → 担当C、担当C → 担当D、担当D → 担当A）
全員がちょうど1つの枠をレビューする。**相手の成果物を使う人がレビューする**ので、境目の食い違いがその場で見つかる。

| PR を出す枠 | レビューする枠 | 理由 |
|---|---|---|
| 担当A（DB・認証・公開） | **担当B** | B の取込み（K2）と API（B3〜B5）が A のテーブル・認証の上に乗る |
| 担当B（仮置きプログラム・仮置き/質問/回答 API） | **担当C** | C の画面がその API を使う。API 仕様（C2）どおりかを C が確かめられる |
| 担当C（フロント） | **担当D** | D もグラフの表示（G5）で画面を作るので、フロントの土台を知っておける。使う人の目で画面を見る |
| 担当D（グラフ・AI） | **担当A** | グラフの DB での持ち方と、AI の費用・安全対策（O3）が A の担当 |

### 5.2 例外
- **約束事の文書**（C1 DB 設計・C2 API 仕様・C3 目印の書式・C5 AI・G0 グラフの仕様）：**それを使う人**が承認する。全員が目を通す。
  - C1 DB 設計 → B と D（テーブルを使う）／C2 API 仕様 → A と B（API を作る）／C3 目印の書式 → D（グラフが同じ入力を使う）／C5・G0 → A（DB・費用）
- **develop → main の取り込み**（節目）：A が出し、誰でも1人が承認。
- **担当の人が24時間以内に見られないとき**：Discord で声をかけ、空いている人が代わりにレビューしてよい。
- レビューで見ること：PR テンプレートの「確かめ方」を自分でもやってみる、「レビューで見てほしいところ」に答える。分からないところは質問でよい（承認しなくてよい）。

### 5.3 今出ている PR（すべてリーダー＝A が作成）
| PR | 内容 | レビュー | 理由 |
|---|---|---|---|
| #1 | 静的解析（PHPStan・ESLint） | **担当B** | PHP のコードを一番書く枠。PHPStan のエラーに最初に当たる |
| #2 | develop ブランチの流れ | **担当D** | 文書だけで短い。D は最初の PR を出すまで間があるので、先に流れを知っておける |
| #3 | 公開の手順・PHP 8.5・MySQL 8.4 | **担当C** | 手元の Docker が変わる。**`docker compose up -d --build` で本当に動くか**を、A 以外の PC で確かめてもらう |
| #4 | Issue・PR の書き方（`/issue`・`/pr`） | **全員が目を通し、承認は誰か1人** | 全員が使うルールなので、全員が一度読む |

おすすめのマージ順：#2 → #1 → #4 → #3（#3 は Docker の作り直しが要るので最後。全員の手元をまとめて切り替える）。

### 5.4 担当が決まったら
- `.github/CODEOWNERS` に枠ごとのフォルダとレビュー担当を書くと、PR を出したとき**自動でレビューが依頼される**（GitHub ユーザー名が要る）。

