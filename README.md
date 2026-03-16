# PDF計量票 日付抽出プロジェクト

スキャン画像形式のPDF（計量票など）から、OCRを用いて「計量日時」を抽出し、CSV形式で出力するスクリプトです。

## 1. 概要
本プロジェクトは、テキストレイヤーを持たない画像PDFから、Mac OS標準のVisionフレームワークを活用して文字認識（OCR）を行い、特定の正規表現パターンを用いて日付情報を抽出します。

## 2. 技術選定の経緯（重要）
当初、汎用的なOCRエンジンである **Tesseract** および **EasyOCR** の導入を検討しましたが、以下の環境制約により断念しました。
- **管理者権限の欠如**: `brew install` によるTesseract本体のインストールが不可。
- **Pythonバージョンの依存関係**: Python 3.13環境において、EasyOCRの依存ライブラリ（PyTorch等）のインストールに失敗。

**解決策**:
Mac OSに標準搭載されている「テキスト認識（Vision.framework）」をPythonから呼び出す **`ocrmac`** ライブラリを採用しました。これにより、管理者権限不要かつ軽量な動作環境で、高精度な日本語OCRを実現しています。

## 3. セットアップ

### 動作環境
- macOS (Visionフレームワークが動作するバージョン)
- Python 3.13+

### インストール
```bash
# 仮想環境の作成と有効化
python -m venv venv
source venv/bin/activate

# 依存ライブラリのインストール
pip install -r requirements.txt