# slides-to-moving-presentation

PDF や PowerPoint の提案資料を、シーンからシーンへカメラが飛んでいくような「ムービングプレゼン」の HTML 1ファイルに作り替えるための Claude スキルです。

A Claude skill that turns a PDF or PowerPoint deck into a single-file "Moving Presentation" HTML: camera-fly transitions between scenes, staggered reveal animations, count-up numbers, typed prompts, drawn SVG lines, a 3D word fly-through intro/outro, autoplay, and keyboard / wheel / touch navigation.

## できること / What it does

- 元の資料を 1920×1080 のシーンとして作り直し、アニメーション付きの HTML にまとめます（外部ファイル不要）。
- ←/→/Space で移動、P で自動再生、F で全画面、ホイールやスワイプにも対応しています。
- 16 シーン分のサンプル（架空の会社「ACME」）を同梱しているので、表紙・数字・沿革・構成図・Before/After・CTA などの型をそのまま流用できます。

## 使い方 / Usage

Claude のスキルとしてフォルダごと追加し、「この資料をムービングプレゼンにして」と資料を添えて頼むだけです。手順の詳細は [SKILL.md](SKILL.md) にあります。

Add this folder as a Claude skill, then upload a deck and ask Claude to turn it into a moving presentation. See [SKILL.md](SKILL.md) for the full workflow.

### サンプルを手元でビルドする / Build the sample

```bash
pip install pillow pymupdf
python3 scripts/build_presentation.py --deck references/reference-deck.json \
  --scenes references/reference-scenes.html --css references/reference-scene.css \
  --out sample-moving-presentation.html
python3 scripts/check_presentation.py sample-moving-presentation.html
```

できた `sample-moving-presentation.html` をブラウザで開くと動きを確認できます。

## 必要なもの / Requirements

- Python 3 + Pillow, PyMuPDF（`python-pptx` があればスピーカーノートも取り出せます）
- PPTX などを PDF に変換する場合は LibreOffice
- JS の構文チェックに Node.js

## フォルダ構成 / Layout

```
SKILL.md                      スキル本体の説明と手順
assets/template.html          アニメーションのエンジン（共通部分）
assets/sample-images/         サンプル用の架空ロゴ
references/                   サンプルの16シーン、CSS、deck.json、シーンの使い分け表
scripts/                      抽出・ビルド・チェック・切り抜きのスクリプト
```

サンプルに登場する会社名・ロゴ・数値はすべて説明用の架空のものです。
All company names, logos and figures in the sample are fictional.

## ライセンス / License

[MIT License](LICENSE)
