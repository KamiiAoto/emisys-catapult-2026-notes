---
author: claudecode
created: 2026-12-05
tags: [開発/catapult, DB]
---
# DB 設計（仮置き管理アプリ）

> [!info] 状態：**未確定**（2026-12-06 のチームミーティングで共有して確定させる。確定するまで GitHub には上げない）

> **一言で**：ユーザーとプロジェクトは**多対多**、そこから先は「プロジェクト → 仮置 → 質問 → 回答」を 1対多 でつなぐ 5 テーブル。§1 が手書きの書き起こし、§2 が claudecode の追加案（未決定）。

元の手書き：GoodNotes「エミシス」1ページ目（2026-12-05 更新版を反映）
**手書きの設計メモ（随時更新）**：https://share.goodnotes.com/s/eZk89zUKjsz6evaKidkqkn — 手書きの方がやりやすい設計はここに足していく。claudecode は Chrome で開いて読み、このノートに書き起こす
関連：課題とGUI紙芝居_読み取り、リーダーの役割と進め方

## 1. 手書きの書き起こし（2026-12-05 更新版）

凡例：Ⓟ = Primary Key、Ⓕ = Foreign Key

| テーブル | 列 |
|---|---|
| User Info | ユーザID Ⓟ、名前、メアド |
| Project | プロジェクトID Ⓟ、プロジェクト名、ユーザID Ⓕ |
| 仮置 | 仮置ID Ⓟ、status、仮置詳細、プロジェクトID Ⓕ、作成日 |
| 質問 | 質問ID Ⓟ、仮置ID Ⓕ、status、作成日、質問内容（枠の外に書き足し） |
| 回答 | 回答ID Ⓟ、質問ID Ⓕ、回答日、回答内容 |

つながり：User Info ⟷ Project は**多対多**（両端が「鳥の足」）。そこから先は Project → 仮置 → 質問 → 回答 がすべて 1対多。

```mermaid
erDiagram
    USER_INFO }o--o{ PROJECT : "参加する（多対多）"
    PROJECT ||--o{ KARI : "持つ"
    KARI ||--o{ QUESTION : "持つ"
    QUESTION ||--o{ ANSWER : "持つ"

    USER_INFO {
        int user_id PK "ユーザID"
        string name "名前"
        string email "メアド"
    }
    PROJECT {
        int project_id PK "プロジェクトID"
        string name "プロジェクト名"
        int user_id FK "ユーザID"
    }
    KARI {
        int kari_id PK "仮置ID"
        string status "status"
        text detail "仮置詳細"
        int project_id FK "プロジェクトID"
        datetime created_at "作成日"
    }
    QUESTION {
        int question_id PK "質問ID"
        int kari_id FK "仮置ID"
        string status "status"
        datetime created_at "作成日"
        text body "質問内容"
    }
    ANSWER {
        int answer_id PK "回答ID"
        int question_id FK "質問ID"
        datetime answered_at "回答日"
        text body "回答内容"
    }
```

### 更新で変わったこと（2026-12-05）
- 仮置・質問・回答の列が埋まった。仮置と質問の両方に `status` がある。
- User Info ⟷ Project の線が、はっきり多対多の記号になった。
- 最初の版にあった右上の「＠」のような記号はなくなった。

## 2. claudecode からの追加案（チームで決める）

課題の必須条件（課題とGUI紙芝居_読み取り › 作るものと必須条件）から逆算した案。**未決定**。

### 2.1 論点
1. **多対多をどう持つか**（多対多は確定済み）：関係 DB では、多対多を 2 つの表だけでは持てない。Project に `ユーザID Ⓕ` を 1 列置くと、1 つのプロジェクトにユーザーを 1 人しか結び付けられない（＝1対多 になる）。→ 中間テーブル `project_members`（ユーザーID Ⓕ・プロジェクトID Ⓕ・役割〔開発者／管理者／お客様〕・参加日時）を足すのが定石。
   - Project の `ユーザID Ⓕ` は、残すなら「作成者」の意味に変える（`created_by`）。不要なら消す。
   - Laravel では `belongsToMany` ＋ 中間テーブル（`project_user` という名前が既定）で書ける。
2. **質問と回答は 1対多 でよいか**：「再質問 → 再回答」の往復を残すなら 1対多 のまま、1問1答なら 1対1。履歴保持（必須条件1）を考えると 1対多 が安全。
3. **仮置と質問は 1対多 でよいか**：課題スライドでは「1件あたり約10か所」の目印がある → むしろ「1つの質問（Q-001）に、コード中の目印が多数」。目印の場所を別テーブルにする案（下の `kari_locations`）。

### 2.2 列の案
| テーブル | 足したい列 | 理由（必須条件・困りごと） |
|---|---|---|
| 仮置 | ~~状態~~・~~作成日時~~（手書きにある）、識別子（`Q-001` などコード中の目印と同じ）、**理由**（「仮置詳細」に含めるか別の列か）、作成者 | 必須1 履歴保持、困りごと① |
| 仮置の場所（新） | 仮置ID Ⓕ、ファイルパス、行番号、コードの抜粋、最後に見つかった日時 | 必須2 修正特定、困りごと③。取込みのたびに更新して「目印が消えた」を検出 |
| 質問 | ~~仮置ID・質問文~~（手書きにある）、送信者、**送信日時**（「作成日」と別か） | 困りごと④⑤、紙芝居の「質問詳細（いつ送信したか）」 |
| 回答 | ~~質問ID・回答文・回答日~~（手書きにある）、回答者 | 誰が答えたか（お客様が複数いる場合） |
| プロジェクト | リポジトリ URL、最後に取り込んだ日時 | 仮置きプログラム（プロジェクト取込み） |
| プロジェクトメンバー（新・中間） | ユーザーID Ⓕ、プロジェクトID Ⓕ、役割、参加日時 | ユーザーとプロジェクトの多対多。3者連携の「誰がどの立場か」 |

仮置の **状態** の案：`未質問` → `回答待ち` → `回答済み・未修正` → `修正済み`
質問の **状態** の案：`下書き` → `送信済み（回答待ち）` → `回答あり` → `解決`
- 仮置と質問の両方に status があるので、**それぞれ何を表すか**を決めておくと実装で迷わない（例：仮置＝コードの直し具合、質問＝お客様とのやりとり）。
→ 「回答済み・未修正」の一覧が、困りごと②（直し忘れ）にそのまま答える画面になる。

## 3. 改善案（claudecode、2026-12-05）

手書きの 5 テーブルをもとに、課題の必須条件と Laravel の作法から直した案。**優先度 A は最初の版から入れたい、B は動くものができてから**。

### 3.1 改善点
| 優先 | 改善 | 理由 |
|---|---|---|
| A | **User Info → Laravel 標準の `users` を使う** | ログイン画面にはパスワードが要るが、手書きにはない。Laravel の `users` には name・email・password・作成日時が最初からあり、ログイン機能もそのまま使える |
| A | **多対多は中間テーブル `project_user`（役割つき）で持つ**。Project の `ユーザID` は外す（または `created_by` にする） | 1 列の外部キーでは 1対多 にしかならない。役割（開発者／管理者／お客様）で 3者連携と画面の出し分けができる |
| A | **仮置に「目印の番号（`Q-001`）」と「理由」を持たせる** | 番号でコード中の `KARI(Q-001)` と結び付く（困りごと①）。理由は必須条件1「仮決めの内容と理由が残る」 |
| A | **仮置の場所 `kari_locations`（ファイル・行・抜粋）を足す** | 必須条件2「直す場所が分かる」に直接答える。取込みのたびに更新し、目印が消えたら `消えた日時` を入れる → 先行研究のリスク（目印の付け忘れ・消えたのに未修正）を検出できる |
| A | **status の役割を分ける**：仮置＝コードの状態、質問＝やりとりの状態。質問の「回答済み」は回答の行があるかで分かるので、status には持たせすぎない | 同じ事実を 2 か所に持つと食い違う（DB の講義の正規化と同じ考え方）。「回答があるのに status が回答待ち」を防ぐ |
| A | **誰が・いつ を持たせる**：仮置の作成者、質問の送信者と送信日時、回答者 | 紙芝居の質問詳細（いつ送信・いつ返信）と、困りごと④（状況を追う） |
| B | 質問に **開発者向けメモ** と、**答えの選択肢** を分けて持つ | 必須条件3「お客様が開発の知識なしで答えられる」。お客様には平易な質問文と「A：14日先まで／B：30日先まで」のような選択肢だけ見せる |
| B | **変更履歴 `kari_histories`**（何が・誰によって・いつ・どう変わったか） | 必須条件1 の「履歴保持」を厳密にやるなら。最初は status の変更だけ記録でもよい |

### 3.2 改善後の ER 図（案）
```mermaid
erDiagram
    users ||--o{ project_user : ""
    projects ||--o{ project_user : ""
    projects ||--o{ karis : "持つ"
    karis ||--o{ kari_locations : "コード中の場所"
    karis ||--o{ questions : "持つ"
    questions ||--o{ answers : "持つ"
    users ||--o{ karis : "作成"
    users ||--o{ questions : "送信"
    users ||--o{ answers : "回答"

    users {
        bigint id PK
        string name "名前"
        string email "メアド"
        string password "パスワード（Laravel標準）"
    }
    project_user {
        bigint user_id FK
        bigint project_id FK
        string role "開発者／管理者／お客様"
    }
    projects {
        bigint id PK
        string name "プロジェクト名"
        string repository_url "取込み元（B）"
        datetime imported_at "最後に取り込んだ日時（B）"
    }
    karis {
        bigint id PK
        bigint project_id FK
        string code "Q-001（プロジェクト内で一意）"
        string title "一言の要約"
        text detail "仮に決めた内容（仮置詳細）"
        text reason "そう決めた理由"
        string status "未質問／回答待ち／回答済み・未修正／修正済み"
        bigint created_by FK
    }
    kari_locations {
        bigint id PK
        bigint kari_id FK
        string file_path "ファイル"
        int line "行"
        text snippet "コードの抜粋"
        datetime last_seen_at "最後に見つかった日時"
        datetime removed_at "目印が消えた日時"
    }
    questions {
        bigint id PK
        bigint kari_id FK
        text body "質問内容（お客様向けの言葉）"
        text dev_note "開発者向けメモ（B）"
        string status "下書き／送信済み"
        bigint sent_by FK
        datetime sent_at "送信日時"
    }
    answers {
        bigint id PK
        bigint question_id FK
        text body "回答内容"
        bigint answered_by FK
    }
```
- どのテーブルにも Laravel が `created_at`・`updated_at` を自動で付ける（手書きの「作成日」「回答日」はこれで足りる）。
- テーブル名は Laravel の流儀（英語・複数形・スネークケース）。「仮置」の英語名は `karis` のままでも、`provisional_specs` などでもよい → チームで決める。
- `karis` の `(project_id, code)` には一意制約を付ける（同じプロジェクトに Q-001 が 2 つできないように）。

### 3.3 この設計で答えられる画面の例
| 画面・機能 | どう取るか |
|---|---|
| 「回答済みなのにコードが仮のまま」一覧（困りごと②） | `karis.status = 回答済み・未修正` |
| 回答が来た仮置の直す場所（必須2） | その仮置の `kari_locations`（`removed_at` が空のもの） |
| 「未回答なのに目印が消えた」警告（先行研究リスク3） | status が回答待ちで、`kari_locations` がすべて `removed_at` あり |
| 質問詳細（いつ送信・いつ返信） | `questions.sent_at` と `answers.created_at` |
