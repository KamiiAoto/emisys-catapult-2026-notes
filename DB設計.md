---
author: claudecode
created: 2026-12-05
tags: [開発/catapult, DB]
---
# DB 設計（仮置き管理アプリ）

> [!info] 状態：**未確定**。MTG で §3 を詰め、12/8 のメンターMTGまでに `docs/db.md` の PR にする（Issue #5 C1）。確定するまで GitHub には上げない。

> **一言で**：手書きの 5 テーブルに、決定（お客様はログインしない・質問は AI が作る）と PR #54（取込みの記録）の要望を足した **10 テーブルの案 v2**（§2）。12/08 に PR #55（グラフの 4 表）と PR #56（AI の呼び出し記録 `ai_requests`）への回答を反映した。§3 の論点は 2・3・4・8・9 が案のまま（12/07 MTG で合意）、ほかは決定済み。

## 1. 手書き（GoodNotes「エミシス」1ページ目、2026-12-07 に確認）
https://share.goodnotes.com/s/eZk89zUKjsz6evaKidkqkn （Chrome で開いて 10 秒待つ）

| テーブル | 列（Ⓟ 主キー、Ⓕ 外部キー） |
|---|---|
| User Info | ユーザID Ⓟ、名前、メアド、パスワード |
| Project | プロジェクトID Ⓟ、プロジェクト名、ユーザID Ⓕ |
| 仮置 | 仮置ID Ⓟ、status、仮置詳細、プロジェクトID Ⓕ、作成日 |
| 質問 | 質問ID Ⓟ、仮置ID Ⓕ、status、作成日、質問内容、作成者 |
| 回答 | 回答ID Ⓟ、質問ID Ⓕ、回答日、回答内容、回答者 |

つながり：User Info ⟷ Project は多対多。Project → 仮置 → 質問 → 回答 は 1対多。

## 2. 案 v2（claudecode、2026-12-07）

手書きをもとに、Laravel の作法・その後の決定・PR #54 の要望を反映した版。**12/07 チームMTGでこの形に決定**。担当Dの追加案は 12/8 に反映した（下の表の最後の 4 行）。

### 2.1 手書きから変えたところ
| 変更                                                                                             | きっかけ                                          |
| ---------------------------------------------------------------------------------------------- | --------------------------------------------- |
| User Info → Laravel 標準の `users`。多対多は中間テーブル `project_user`（Project の `ユーザID` は外して `created_by`） | ログイン機能がそのまま使える。1 列の外部キーでは 1対多 にしかならない         |
| 仮置に目印の番号 `code`（`Q-001`）を持たせ、`(project_id, code)` を一意にする                                       | コード中の `KARI(Q-001)` と結び付ける                    |
| `users` は**開発者だけ**。`project_user` は役割を持たない（作成者は `projects.created_by` だけで表す） | 決定ログ 12/06「お客様はログインしない」。作成者を 2 か所に持たない |
| 回答者 `answered_by → users` をやめ、`answers.respondent_name`（任意の名前・文字列）にする                          | 同上＋手書きの「回答者」                                  |
| 回答 URL のために `questions.answer_token_hash`・`answer_token_expires_at` を足す                        | Issue #25 B6                                  |
| 質問に **AI の案 `ai_body`** と **送った文 `body`** を分けて持つ。選択肢 `question_options` を足し、回答は選んだ選択肢＋自由記述     | 決定ログ 12/07「質問は AI が生成し、人が確認して送る」、Issue #5・#24 |
| **取込みの記録 `imports`** を足す。`kari_locations` は**取込みごとの記録**にし、抜粋・ハッシュ・説明を持つ                        | PR #54 §6 の要望、Issue #30 K2・#31 K3             |
| **状態の履歴 `kari_status_histories`** を最初から入れる（優先度 B → A）                                          | Issue #22 B3 が「いつ・誰が変えたか」を必須にしている             |
| 仮置に **説明 `description`（目印のコメント）**・**理由 `reason`**・**ほかの候補 `alternatives`** を分けて持つ              | PR #54「理由と候補は画面で入力」、Issue #5                  |
| 「目印だけ消えた」は**取込み中に判定して** `kari_locations.marker_present = false` で残す。ほかの警告（消えた・中身が変わった・回答済み・未修正）は保存せず、記録から計算して API で返す | 展開したフォルダは取込み後に消えるので、ファイルの中身が要る判定はあとからできない。それ以外は同じ事実を 2 か所に持たない |
| `projects.imported_at` をやめる（`imports` の最新で分かる）                                                 | 同上                                            |
| **グラフの 4 表**（`graph_runs`・`graph_nodes`・`graph_edges`・`graph_kari_links`）を名前とつながりだけ入れる。列の細部は G1 で決める。`graph_runs` は `project_id`・`revision` を持たず `imports` からたどる | PR #55 §4.1。12/08 にコメントで回答 |
| `imports.manifest_sha256`（取り込んだファイル一覧の指紋）を足す | PR #55。zip の版を見分ける |
| **AI の呼び出し記録 `ai_requests`** を足す。`input_hash`（AI に渡した入力の指紋）で「AI の案が古い」を判定し、数えて費用の上限にも使う | PR #56、未決事項 S8。12/08 にコメントで提案 |
| `questions.sent_by`（送信者＝承認した人）を足す | PR #56 のレビュー状態を「送信＝承認」で表すため |

### 2.2 ER 図（案 v2）
```mermaid
erDiagram
    users ||--o{ project_user : ""
    projects ||--o{ project_user : ""
    projects ||--o{ imports : "取り込む"
    projects ||--o{ karis : "持つ"
    imports |o--o{ karis : "初めて見つけた"
    imports ||--o{ kari_locations : "その回に見つけた目印"
    karis ||--o{ kari_locations : "場所の記録"
    karis ||--o{ kari_status_histories : "状態の履歴"
    karis ||--o{ questions : "持つ"
    questions ||--o{ question_options : "選択肢"
    questions ||--o{ answers : "受け取る"
    question_options |o--o{ answers : "選ばれる"
    karis ||--o{ ai_requests : "AI を呼んだ記録"
    questions |o--o{ ai_requests : "作った案"
    imports ||--o| graph_runs : "その回の地図"
    graph_runs ||--o{ graph_nodes : "点"
    graph_runs ||--o{ graph_edges : "辺"
    graph_nodes ||--o{ graph_edges : "両端"
    kari_locations ||--o{ graph_kari_links : "目印の場所"
    graph_nodes |o--o{ graph_kari_links : "結び付いた点"

    users {
        bigint id PK
        string name "名前"
        string email UK "メアド"
        string password "パスワード（Laravel標準）"
    }
    project_user {
        bigint project_id PK,FK
        bigint user_id PK,FK
    }
    projects {
        bigint id PK
        string name "プロジェクト名"
        string repository_url "取込み元のURL（空でもよい）"
        bigint created_by FK "users"
    }
    imports {
        bigint id PK
        bigint project_id FK
        bigint imported_by FK "users"
        string source_type "zip／git"
        string source "ファイル名かURL"
        string commit_sha "gitのとき（X2用・空でもよい）"
        char manifest_sha256 "取り込んだファイル一覧の指紋"
        string status "processing／succeeded／failed"
        json warnings "読み取りの warnings をそのまま"
        datetime created_at "取り込んだ日時"
    }
    karis {
        bigint id PK
        bigint project_id FK
        string code "Q-001（project_idと組で一意）"
        string description "目印の説明（取込みで最新に上書き）"
        text reason "そう決めた理由（画面で入力）"
        text alternatives "ほかの候補（画面で入力）"
        string status "unasked／asked／answered／fixed"
        bigint first_import_id FK "初めて見つけた取込み"
    }
    kari_locations {
        bigint id PK
        bigint import_id FK
        bigint kari_id FK
        string file_path "プロジェクトの一番上からの相対パス（/区切り）"
        int line "抜粋の行番号"
        text snippet "すぐ下の1行"
        char snippet_hash "SHA-256（64文字）"
        string description "その回の目印の説明"
        boolean marker_present "目印があったか（falseは目印だけ消えた）"
    }
    kari_status_histories {
        bigint id PK
        bigint kari_id FK
        string from_status "前（最初は空）"
        string to_status "後"
        string cause "manual／import／question_sent／answered"
        bigint changed_by FK "users（自動・お客様のときは空）"
        string note "メモ"
        datetime created_at "変えた日時"
    }
    questions {
        bigint id PK
        bigint kari_id FK
        text ai_body "AIが作った案（そのまま残す）"
        text body "人が確認・編集した、お客様に送る文"
        text dev_note "開発者向けメモ（お客様に見せない）"
        string status "draft／sent／closed"
        bigint created_by FK "users（手書きの作成者）"
        bigint sent_by FK "users（送信＝承認した人）"
        datetime sent_at "送信日時"
        string answer_token_hash UK "回答URLのトークンのハッシュ"
        datetime answer_token_expires_at "回答URLの期限"
    }
    question_options {
        bigint id PK
        bigint question_id FK
        string label "A／B／C"
        text body "選択肢の文"
        int sort_order "並び順"
    }
    answers {
        bigint id PK
        bigint question_id FK
        bigint question_option_id FK "選んだ選択肢（空でもよい）"
        text body "自由記述（空でもよい）"
        string respondent_name "回答者の名前（任意）"
        datetime created_at "回答日"
    }
    ai_requests {
        bigint id PK
        bigint kari_id FK
        bigint question_id FK "作った質問（失敗したときは空）"
        bigint requested_by FK "users"
        string status "succeeded／invalid_output／timeout など（PR #56）"
        string model "使ったモデル"
        string prompt_version "プロンプトの版"
        char input_hash "AI に渡した入力の指紋"
        int input_tokens "入力トークン数"
        int output_tokens "出力トークン数"
        json response "AI の返事全体"
        datetime created_at "呼んだ日時"
    }
    graph_runs {
        bigint id PK
        bigint import_id FK
        string status "作成中／完了／失敗"
    }
    graph_nodes {
        bigint id PK
        bigint graph_run_id FK
        string node_key "n-cls-rules など（graph_run_idと組で一意）"
        string kind "FILE／CLASS／FUNCTION／METHOD"
    }
    graph_edges {
        bigint id PK
        bigint graph_run_id FK
        bigint from_node_id FK "(graph_run_id, id) で参照"
        bigint to_node_id FK "(graph_run_id, id) で参照"
        string kind "CONTAINS／CALLS"
    }
    graph_kari_links {
        bigint id PK
        bigint kari_location_id FK
        bigint node_id FK "候補が複数なら候補ごとに1行"
        string status "linked／ambiguous／out_of_scope／unmatched／stale"
    }
```
- `created_at`・`updated_at` はどのテーブルにも Laravel が付ける（図では意味のあるものだけ書いた）。
- 仮置は**消さない**（目印が消えても行は残す）。必須条件1「履歴保持」のため。
- `kari_locations` は取込み中に作る：目印が見つかった仮置は `marker_present = true`。前回あった目印が見つからないときは、**前回と同じファイルの前回の行番号の前後（±10 行）**で前回の `snippet_hash` と同じ行を探し、ちょうど 1 か所なら `marker_present = false` で記録する（目印だけ消えた）。2 か所以上なら記録せず「要確認」、なければ行を作らない（＝目印が消えた）。PR #54 のコメント（12/08）。
- **同じ番号が 2 か所**（`duplicate_code`）：全部の場所を記録し、その番号は消えた・変わったの判定をせず「要確認」。**目印の下にコードがない**（`no_snippet`、K1 の `markers` に入らない）番号も「消えた」にせず「要確認」（取込みの `warnings` を見て判定）。
- 取込みは何度もする前提（ボタンで再取込み。あとで push での自動取込み）。自動取込みを足すときに `imports` に「きっかけ（手動／push）」の列を足す（PR #54 のコメント 8）。
- グラフの表は C1 では名前とつながりだけ。辺の両端が同じ `graph_run` の点であることは、点の表の `unique(graph_run_id, id)` と、辺からの組での外部キーで守る。同じ取込みの目印とだけ結ぶことは G2 で確かめる。
- `answers.question_option_id` がその質問の選択肢であることは外部キーでは守れない → 回答 API（B5）の入力チェックで確かめる。

### 2.3 この形で答えられること
| 知りたいこと | 取り方 |
|---|---|
| 今の目印の場所（必須2 直す場所） | そのプロジェクトの**最新の成功した取込み**の `kari_locations`（`marker_present = true`） |
| 目印が消えた仮置 | **最新の成功した取込みに `marker_present = true` の行がない**仮置 |
| 目印だけ消えた（リスク①） | 最新の成功した取込みに `marker_present = false` の行がある仮置（判定は取込み中に K3 が行う） |
| 中身が変わった | 同じ `kari_id` で、前回と最新の `snippet_hash` が違う |
| 回答のあとにコードが変わったか（§3 の 2） | 回答日時より前の最後の取込みと、最新の取込みの `snippet_hash` を比べる |
| 回答済みなのに未修正（困りごと②） | `karis.status = answered` |
| 誰がいつ状態を変えたか（必須1） | `kari_status_histories` |
| 質問詳細（いつ送信・いつ返信） | `questions.sent_at` と `answers.created_at` |
| AI の案から人がどれだけ直したか（発表のネタ） | `questions.ai_body` と `body` の差 |
| AI の案が古くなったか（PR #56 の stale） | その質問を作った `ai_requests.input_hash` と、今の仮置の情報から計算した指紋が違う |
| AI の費用・呼び出し回数（費用の上限） | `ai_requests` のトークン数を数える |

### 2.4 状態の流れ（案）
```mermaid
stateDiagram-v2
    [*] --> unasked: 取込みで新しい番号を見つけた
    unasked --> asked: 質問を送信（B4）
    asked --> answered: お客様が回答（B5）
    answered --> fixed: 直したと判定（§3 の 2）
    fixed --> [*]
```
- 日本語の表示名：`unasked` 未質問／`asked` 回答待ち／`answered` 回答済み・未修正／`fixed` 修正済み。
- 状態を変えるたびに `kari_status_histories` に 1 行足す（変える処理を 1 か所にまとめれば書き忘れない）。
- 質問は**1往復で完了**（12/07 決定）：回答が入ったら質問を `closed` にし、回答 URL も使えなくする。アプリは 1 つの質問に回答を 1 件だけ受け付ける。表は 質問 1 : 回答 多 の形のままにしておき、再質問・答え直しが必要になったら、表を変えずに受け付ける処理を足す。
- 質問の `status` はやりとりだけを表す：`draft` 下書き（AI の案を確認中）→ `sent` 送信済み → `closed` 終わり（解決・取り下げ）。「回答あり」は `answers` に行があるかで分かるので持たない。

## 3. MTG で詰める論点

> **12/07 チームMTGの結果**：残りの論点（1〜4・6〜9・12）は claudecode の案のまま決定。担当Dの追加案を 12/8 に反映する（[決定ログ](%E6%B1%BA%E5%AE%9A%E3%83%AD%E3%82%B0.md)）。

| # | 論点 | 誰と | claudecode の案 | ほかの案・決めないと困ること |
|---|---|---|---|---|
| 1 | ~~`kari_locations` を取込みごとに記録するか、上書きか~~ → **決定 12/08**：取込みごとに記録する（`removed_at` は持たない）。グラフの仕様（PR #55）も同じ取込みどうしで結ぶ前提 | | | |
| 2 | **「修正済み」になる条件** | 担当B | MVP は **開発者がボタンで `fixed` にする**＋取込みで「目印が消えて、中身も変わった」ときに**候補として知らせる**。自動で変えるのは X2（git 差分）のとき | 自動にするなら、目印だけ消した・直していない、を見逃すリスク①とどう折り合うか |
| 3 | **理由・ほかの候補の持ち方** | 担当B・担当D（A1 の入力） | `karis.reason`・`alternatives` を**文章（text）**で持つ。AI はこれを読んで選択肢を作り、選択肢は `question_options` に入る | 候補を表（`kari_alternatives`）にすると、そのまま選択肢にできる。ただし画面と API が重くなる |
| 4 | **回答 URL：DB のトークンか、署名付き URL か** | 自分・担当C（F6） | **DB にトークンのハッシュ**。質問を閉じたら URL を無効にでき、期限の延長・再発行もできる。平文は持たないので、URL をもう一度見せるときは再発行する | 署名付き URL（`URL::temporarySignedRoute`）なら列は要らないが、閉じた質問の URL を止められない |
| 5 | ~~再質問の往復~~ → **決定 12/07**：まずは**1往復で完了**（質問 → 回答で終わり）。再質問は MVP では作らず、必要になったら足す | | | |
| 6 | ~~グラフ・AI 候補を C1 に入れるか~~ → **決定 12/07**（反映 12/08）：PR #55 のグラフの 4 表を、名前とつながりだけ C1 に入れる。列の細部は G1、AI 候補の表は G3 のときに決める | | | |
| 7 | ~~Q 番号は誰が振るか~~ → **決定 12/08**：アプリは発行しない。取込みで知らない番号が見つかったら仮置を自動で作る（`first_import_id`）。次の番号は画面に「次は Q-011」と出す | | | |
| 8 | **名前の付け方** | 全員 | テーブルは `karis`、状態の値は英語（表示は日本語に変える）。理由：コードの `KARI(...)` と対応が分かりやすい | `provisional_specs` など。決めたら変えない（あとからの名前変更は全員の作業に響く） |
| 9 | **質問を取り下げたときの仮置の状態** | 担当B（B3・B4） | 取り下げ（質問を `closed`）で、ほかに送信中の質問がなければ仮置を `asked → unasked` に戻す（履歴に `cause = manual` で残す） | 取り下げを認めない（質問は答えてもらうまで残す） |
| 10 | ~~回答したあとも回答 URL を使えるか~~ → **決定 12/07**：回答が入ったら質問は終わり（`closed`）、URL も使えない | | | |
| 11 | ~~プロジェクトを消したときの扱い~~ → **決定 12/07**：MVP ではプロジェクトを**消せない**（削除の画面・API を作らない）。外部キーは `restrict` | | | |
| 12 | ~~zip の一番上のフォルダの扱い~~ → **決定 12/08**：展開して一番上がフォルダ 1 つだけなら、その中を基準（相対パスの起点）にする | | | |

**決めたことの記録**：MTG で決まったら [決定ログ](%E6%B1%BA%E5%AE%9A%E3%83%AD%E3%82%B0.md) に書き、§2 を直して `docs/db.md` の PR にする（Issue #5 C1、レビューは使う人＝担当B・担当D）。

### 3.1 PR のコメントで確認中のこと（12/08 送信）
- 担当B（PR #54）：同じ番号が 2 か所・次の行がコメント・目印だけ消えたの判定・書式違反の範囲・取込みの方法（MVP は URL＋再取込みボタン、zip は予備）。
- 担当D（PR #55）：グラフの表の細部（`node_key`、ambiguous は候補ごとに 1 行、`manifest_sha256` は imports）。
- 担当D（PR #56）：AI を呼ぶのはボタンのときだけでよいか、`ai_requests`・`sent_by`・`input_hash`。
- 担当C：C2 は §2 の列名で直す（12/9 ごろ）。
