# 課題(1)：計算・レポート・詳細解説

学籍番号が偶数なので、通常の `make` では比例粘性減衰の `report_even.pdf` と、その詳細解説 `explanation_even.pdf` を生成する。
他のレポートディレクトリを参考に、upLaTeXを2回実行してdvipdfmxでPDFを作る構成に統一した。

## ファイル構成

```text
solution/
├── Makefile                     # all / report / explanation / calculate / clean
├── target.mk                    # メインTeXと出力対象の指定
├── report_even.tex              # 提出用レポートの設定・入口
├── explanation_even.tex         # 詳細解説の設定・入口
├── report_odd.tex               # 参考用の奇数条件（make oddのみ）
├── contents/
│   ├── contents.tex             # 提出用レポートの本文（編集対象）
│   ├── problem.tex              # 課題文の転記（冒頭ページ）
│   ├── explanation.tex          # 詳細解説の本文（編集対象）
│   ├── report_odd.tex           # 奇数条件の本文
│   └── tables/                  # 計算から自動生成する数値表
├── solve.py                     # 計算本体：行列・固有値・減衰・FRF・図・検算
├── make_detail_tables.py         # 詳細解説の数値表を生成
├── requirements.txt             # Python依存ライブラリ
├── figures/                     # モード形状・周波数応答の図
├── data/                        # 数値データと検算結果
└── archive/solve_original.py     # 初回の計算で使ったプログラムの原本
```

本文は `contents/` で編集する。現在の `solve.py` は本文や入口TeXを上書きせず、数値データ・図・数値表だけを再生成する。
原本 `archive/solve_original.py` は初回計算時の記録用であり、通常の再計算には `solve.py` を使う。

## ビルド

upLaTeX、dvipdfmx、およびPythonのNumPy・SciPy・Matplotlibが必要。
課題図は元の課題PDFから `pdfcrop` で切り出し、`pdftoppm` で600 dpiのPNGにして掲載する。図を再生成する場合はこの2ツールも必要。
Python環境は、この `solution/` で初回のみ以下のように作成する。

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
make
```

仮想環境を有効にした状態なら `modal_analysis/`、`report/1/`、`report/1/solution/` のどこからでも実行できる。
有効化しない場合は `make PYTHON=/absolute/path/to/python` として使用する環境を指定できる。

```sh
make                  # 偶数の提出用レポート＋詳細解説
make report           # 提出用のみ
make explanation      # 解説のみ
make calculate        # 全数値・図・数値表を再計算
make data             # 必要なデータと図を生成（PDFは作らない）
make odd              # 参考用の奇数条件PDF
make clean            # LaTeX中間ファイルのみ削除
```

`make` は依存するプログラム・本文・図・数値表が更新された場合に再ビルドする。
`make clean` はPDF、Pythonプログラム、本文、図、計算データを保持する。
数値条件を変えた場合は `solve.py` を編集して `make`、強制的に再計算する場合は `make calculate` の後に `make` を実行する。

## 保存データ

- `data/frequencies_damping.csv`：全30次の固有振動数・角振動数・偶数／奇数条件の減衰比。
- `data/modes.csv`：先頭列が質点番号、その後が質量正規化した1～30次のモード成分。
- `data/modal_data.npz`：質量行列、剛性行列、モード行列、固有角振動数・振動数。
- `data/frf_even.csv`：周波数[Hz]と10・20・30番観測点のgain [m/N]。
- `data/verification.txt`：質量正規化、固有値方程式、直接解との比較誤差。

設問(2)は「1次から6次」と括弧内の「i=1,…,5」が一致しないため、6次まで示している。
