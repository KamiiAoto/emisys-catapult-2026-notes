---
author: claudecode
created: 2026-12-05
tags: [開発/catapult, DB]
---
# DB 設計（仮置き管理アプリ）

> [!info] 状態：**未確定**。MTG で §3 を詰め、12/8 のメンターMTGまでに `docs/db.md` の PR にする（Issue #5 C1）。確定するまで GitHub には上げない。

> **一言で**：手書きの 5 テーブルに、決定（お客様はログインしない・質問は AI が作る）と PR #54（取込みの記録）の要望を足した **10 テーブルの案 v2**（§2）。MTG で詰める論点は §3 の 12 個。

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

手書きをもとに、Laravel の作法・その後の決定・PR #54 の要望を反映した版。**未決定**（§3 の論点を MTG で決める）。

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
```
- `created_at`・`updated_at` はどのテーブルにも Laravel が付ける（図では意味のあるものだけ書いた）。
- 仮置は**消さない**（目印が消えても行は残す）。必須条件1「履歴保持」のため。
- `kari_locations` は取込み中に作る：目印が見つかった仮置は `marker_present = true`。前回あった目印が見つからず、前回の `snippet_hash` と同じ行がファイルにあれば、その場所を `marker_present = false` で記録する。どちらもなければ行を作らない（＝目印が消えた）。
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

### 2.4 状態の流れ（案）
```mermaid
stateDiagram-v2
    [*] --> unasked: 取込みで新しい番号を見つけた
    unasked --> asked: 質問を送信（B4）
    asked --> answered: お客様が回答（B5）
    answered --> asked: 再質問を送信
    answered --> fixed: 直したと判定（§3 の 2）
    fixed --> [*]
```
- 日本語の表示名：`unasked` 未質問／`asked` 回答待ち／`answered` 回答済み・未修正／`fixed` 修正済み。
- 状態を変えるたびに `kari_status_histories` に 1 行足す（変える処理を 1 か所にまとめれば書き忘れない）。
- 質問の `status` はやりとりだけを表す：`draft` 下書き（AI の案を確認中）→ `sent` 送信済み → `closed` 終わり（解決・取り下げ）。「回答あり」は `answers` に行があるかで分かるので持たない。

## 3. MTG で詰める論点

| # | 論点 | 誰と | claudecode の案 | ほかの案・決めないと困ること |
|---|---|---|---|---|
| 1 | **`kari_locations` を取込みごとに記録するか、仮置ごとに 1 行を上書きするか** | 担当B（K2・K3） | **取込みごとに記録**。前回と今回を並べるだけで「消えた・移った・中身が変わった」が分かり、`removed_at` を書く処理が要らない。行数は 1 回あたり目印の数だけ（番号は 1 か所だけなので、取込み 1 回につき仮置 1 件 1 行。重複は警告で、両方記録） | 上書き方式（PR #54 の `removed_at`）。行は少ないが、前回の値が消えるので、回答時点のコードとの比較ができない |
| 2 | **「修正済み」になる条件** | 担当B | MVP は **開発者がボタンで `fixed` にする**＋取込みで「目印が消えて、中身も変わった」ときに**候補として知らせる**。自動で変えるのは X2（git 差分）のとき | 自動にするなら、目印だけ消した・直していない、を見逃すリスク①とどう折り合うか |
| 3 | **理由・ほかの候補の持ち方** | 担当B・担当D（A1 の入力） | `karis.reason`・`alternatives` を**文章（text）**で持つ。AI はこれを読んで選択肢を作り、選択肢は `question_options` に入る | 候補を表（`kari_alternatives`）にすると、そのまま選択肢にできる。ただし画面と API が重くなる |
| 4 | **回答 URL：DB のトークンか、署名付き URL か** | 自分・担当C（F6） | **DB にトークンのハッシュ**。質問を閉じたら URL を無効にでき、期限の延長・再発行もできる。平文は持たないので、URL をもう一度見せるときは再発行する | 署名付き URL（`URL::temporarySignedRoute`）なら列は要らないが、閉じた質問の URL を止められない |
| 5 | **再質問の往復**（S3） | 担当C（F5）・担当B（B4） | **作り直し**：再質問は新しい `questions` の行。前の質問は `closed`。1 つの質問への回答は原則 1 件（直し・追記用に 1対多 は残す） | 1 つの質問の中でチャットのように往復させる → `messages` のような別の表が要る |
| 6 | **グラフ・AI 候補を C1 に入れるか** | 担当D（G0） | C1 では **入れない**。G0 が固まったら `code_nodes`・`code_edges`・`kari_candidates` を**追加のマイグレーション**で足す（既存の表は変えない） | 今日 G0 の見込みが立つなら `kari_candidates`（候補の状態：未確認／AI 確認済み／承認／却下）だけ先に入れる |
| 7 | **Q 番号は誰が振るか**（PR #54「要相談」。1つの番号は1か所だけ＝12/07 決定） | 担当B | 取込みで**知らない番号が見つかったら仮置を自動で作る**（`first_import_id`）。番号はプロジェクトの中で一意（`unique(project_id, code)`）。次の番号は画面に「次は Q-011」と出すだけ | アプリが番号を発行する形にするなら、取込み前に仮置の行ができる → `first_import_id` が空の仮置ができる |
| 8 | **名前の付け方** | 全員 | テーブルは `karis`、状態の値は英語（表示は日本語に変える）。理由：コードの `KARI(...)` と対応が分かりやすい | `provisional_specs` など。決めたら変えない（あとからの名前変更は全員の作業に響く） |
| 9 | **質問を取り下げたときの仮置の状態** | 担当B（B3・B4） | 取り下げ（質問を `closed`）で、ほかに送信中の質問がなければ仮置を `asked → unasked` に戻す（履歴に `cause = manual` で残す） | 取り下げを認めない（質問は答えてもらうまで残す） |
| 10 | **回答したあとも回答 URL を使えるか** | 自分（B6）・担当C（F6） | 質問が `closed` になるまでは使える（直し・追記のため。回答は 1対多 のまま）。閉じたら無効 | 1 回答えたら無効にする → 回答は実質 1対1 になり、直したいときは再質問 |
| 11 | **プロジェクトを消したときの扱い** | 自分 | プロジェクトは**消せない**ことにする（MVP に削除画面を作らない）。外部キーは `restrict` | 一緒に全部消す（`cascade`）→ 履歴保持（必須1）と食い違う |
| 12 | **zip の一番上のフォルダの扱い** | 担当B（K2） | 展開して一番上がフォルダ 1 つだけなら、その中を基準にする（GitHub の zip は `repo-main/` が付くため）。区切りは `/`、先頭の `./` は取る | 決めないと、取込みのたびに全部「場所が変わった」扱いになる |

**決めたことの記録**：MTG で決まったら [決定ログ](%E6%B1%BA%E5%AE%9A%E3%83%AD%E3%82%B0.md) に書き、§2 を直して `docs/db.md` の PR にする（Issue #5 C1、レビューは使う人＝担当B・担当D）。

### 3.1 MTG で聞くだけのこと（DB 以外も含む）
- 担当B：PR #54 の `imports`・`kari_locations` の要望は §2 の形で足りるか。`warnings` を JSON のまま残してよいか。
- 担当C：C2 は §2 の列名を前提に書き始めてよいか（12/8 確定 → C2 は 12/9 ごろ）。
- 担当D：A1（質問の生成）の入力は `description`・`reason`・`alternatives`・抜粋で足りるか。AI の呼び出し回数を数える表（S8）は要るか。
