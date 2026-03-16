import re
import csv
import pdfplumber
import os
import tempfile
from ocrmac import ocrmac

def extract_dates_from_pdf(pdf_path, output_csv):
    # 日付と時刻を抽出するための正規表現パターン
    # 「YYYY年MM月DD日 HH:MM」や「YY年M月D日 H時M分」、「令和X年X月X日」などに幅広くマッチします
    date_pattern = re.compile(r'''
        (                               # 全体のキャプチャ開始
            (?:令和|平成|昭和|令)?          # 1. 元号（あってもなくても良い）
            \s* [:：]?
            \s* \d{1,4} \s* 年          # 2. 年（2〜4桁）
            \s* \d{1,2} \s* 月          # 3. 月（1〜2桁）
            \s* \d{1,2}          # 4. 日（1〜2桁）
            \s* [日80B]?

            (?:                         # 5. 時刻ブロック（ここから）
                \s* \d{1,2}           #    時間
                \s* [:時]               #    区切り文字（: または 時）
                \s* \d{1,2}             #    分
                \s* 分?                 #    「分」という文字（任意）
            )?                          # 時刻ブロック（ここまで。あってもなくても良い）
        )                               # 全体のキャプチャ終了
    ''', re.VERBOSE)

    results = []

    print(f"[{pdf_path}]の読み込みを開始します...")

    # pdfplumberでPDFを開く
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            page_num = i + 1
            # 1. ページを画像として抽出
            img = page.to_image(resolution=300).original

            # 2. MacのAIに渡すために、一時的に画像ファイル（png）として保存
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as temp_img:
                temp_img_path = temp_img.name
                img.save(temp_img_path)
            
            try:
                # 3. Mac純正OCRで文字を読み取る！（日本語モードを指定）
                annotations = ocrmac.OCR(temp_img_path, language_preference=['ja-JP']).recognize()
                
                # annotationsには (テキスト, 確信度, 座標) が入っているので、テキストだけ取り出してスペースで繋げる
                text_list = [anno[0] for anno in annotations]
                text = " ".join(text_list)
                
            finally:
                # 4. 読み取りが終わったら、一時ファイルをゴミ箱に捨てて綺麗にする
                if os.path.exists(temp_img_path):
                    os.remove(temp_img_path)

            print(f"--- {page_num}ページのテキスト ---")
            print(text)

            extracted_date = ""
            if text:
                # PDFの改行をスペースに変換し、正規表現で検索しやすくする
                clean_text = text.replace('\n',' ')

                #正規表現で日付のパターンを検索
                matches = date_pattern.findall(clean_text)

                if matches:
                    #最初に見つかった日付を採用し、余分な空白を綺麗に整形
                    extracted_date = matches[0].strip()
                    extracted_date = re.sub(r'\s+', ' ', extracted_date)

                    # 1. 190や168など「3桁になってしまった日付」の末尾の0や8を「日」に直す
                    extracted_date = re.sub(r'([月]\s*\d{2})[80B](?=\s*$|\s*\d{1,2}[:時]?)', r'\1日 ', extracted_date)
                    
                    # 2. 88など「あり得ない2桁の日付」を直す（例：88 → 8日）
                    extracted_date = re.sub(r'([月]\s*[4-9])[80B](?=\s*$|\s*\d{1,2}[:時]?)', r'\1日 ', extracted_date)
                    
                    # 3. おまけ：「令：5年」や「令5年」を綺麗な「令和5年」に整える
                    extracted_date = re.sub(r'令[:：]?\s*(\d)', r'令和\1', extracted_date)
            #結果をリストに追加
            results.append([page_num, extracted_date])
            print(f"ページ {page_num}: {extracted_date}")

    #CSVファイルへの書き込み処理 (Excelで文字化けしないよう utf-8-sig を指定)
    with open(output_csv, mode='w', encoding='utf-8-sig',newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['ページ番号', '日付'])
        writer.writerows(results)

    print(f"\n抽出が完了しました。結果を[{output_csv}] に保存しました。")

if __name__ == "__main__":
    #入力ファイルと出力ファイルの名前を指定
    INPUT_PDF = "計量票サンプル-20p.pdf"
    OUTPUT_CSV = "extracted_dates.csv"

    extract_dates_from_pdf(INPUT_PDF, OUTPUT_CSV)