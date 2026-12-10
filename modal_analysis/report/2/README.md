# モード解析特論 課題2

提出用PDF: `output/pdf/課題2_243160_滝田直輝.pdf`

課題1と同じM243160の比例粘性減衰条件 C=1e-4 K で，4条件を比較したレポート。
本文は `solution/report.tex`，再計算プログラムは `solution/solve.py`。
数値結果と検算は `solution/data/`，比較図は `solution/figures/` に保存。

再ビルド: `make -C solution`（PythonのNumPy・Matplotlib，upLaTeX，dvipdfmxが必要）。
強制再計算: `make -C solution calculate`。
プログラムと数値CSVは再現・確認用であり，提出物はレポートPDFのみ。
