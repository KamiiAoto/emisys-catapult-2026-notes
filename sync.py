#!/usr/bin/env python3
"""リーダーの Obsidian vault から、チーム共有のノートをこのリポジトリへコピーする（一方向）。
[[リンク]] を GitHub で開ける Markdown のリンクに直す。共有しないノートへのリンクは文字だけにする。
使い方：python3 sync.py → git add -A && git commit && git push
"""
import re, shutil, pathlib, urllib.parse, json
V = pathlib.Path.home() / 'workspace'
OUT = pathlib.Path(__file__).parent
TEAM = V / '40_開発/カタパルト_チーム開発'
NOTES = {  # 共有するノート → 置き場所
    '決定ログ': TEAM, 'タスク分解': TEAM, 'タスク一覧_図': TEAM, '分担_Issue一覧': TEAM,
    '決めること_一覧': TEAM, 'DB設計': TEAM, 'アイデアメモ_整理': TEAM,
    'リポジトリ初期設定_報告メモ': TEAM,  # 課題とGUI紙芝居_読み取り はエミシスの資料なので公開しない
    'Webアプリ開発の技術マップ': V / '30_Notes', 'API仕様とは': V / '30_Notes',
}
DEST = {n: ('学習/' if src == V / '30_Notes' else '') + n + '.md' for n, src in NOTES.items()}
IMAGES = []  # エミシスの資料（課題・紙芝居の画像）は公開しない
# 公開リポジトリなので、メンバーの名前は担当の枠に置き換える
# 対応表はリポジトリに入れない（names.local.json、.gitignore 済み）。例：{"名前": "担当A"}
NF = OUT / 'names.local.json'
NAMES = json.loads(NF.read_text()) if NF.exists() else {}
if not NAMES:
    raise SystemExit('names.local.json がない：名前を置き換えられないので中止')

def rel(frm, to):
    return urllib.parse.quote(str(pathlib.PurePosixPath(*(['..'] * frm.count('/')), to)))

def convert(text, here):
    def img(m):
        return f'![{m.group(1)}]({rel(here, "画像/" + m.group(1))})'
    text = re.sub(r'!\[\[([^\]|]+?)(?:\|[^\]]*)?\]\]', img, text)
    def link(m):
        name, head, alias = m.group(1), m.group(2), m.group(3)
        label = alias[1:] if alias else name + (f' › {head[1:]}' if head else '')
        if name not in DEST:
            return label
        anchor = ''
        if head:
            a = head[1:].strip().lower()
            a = re.sub(r'[^\w\- ]', '', a).replace(' ', '-')
            anchor = '#' + urllib.parse.quote(a)
        return f'[{label}]({rel(here, DEST[name])}{anchor})'
    return re.sub(r'\[\[([^\]|#]+)(#[^\]|]+)?(\|[^\]]+)?\]\]', link, text)

for n, src in NOTES.items():
    d = OUT / DEST[n]
    d.parent.mkdir(parents=True, exist_ok=True)
    t = convert((src / f'{n}.md').read_text(), DEST[n])
    for name, slot in NAMES.items():
        t = t.replace(name + 'さん', slot).replace(name, slot)
    t = re.sub(r'([A-D])＝担当\1', r'担当\1', t)
    t = re.sub(r'担当([A-D])（担当\1）', r'担当\1', t)
    d.write_text(t)
if IMAGES: (OUT / '画像').mkdir(exist_ok=True)
for i in IMAGES:
    shutil.copy2(TEAM / 'src' / i, OUT / '画像' / i)
print('synced', len(NOTES), 'notes,', len(IMAGES), 'images')
