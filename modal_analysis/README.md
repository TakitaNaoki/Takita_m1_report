# モード解析特論

- `slide/`：授業スライド
- `report/1/assignment01(2026).pdf`：課題(1)の問題文
- `report/1/solution/`：課題(1)の計算プログラム、提出用レポート、詳細解説

他のレポートと同じく、Makefile・メインTeX・`contents/` に分け、upLaTeX＋dvipdfmxでPDFを生成する。
学籍番号は偶数のため、通常のビルド対象は `report_even.pdf` と `explanation_even.pdf`。

```sh
make                 # 課題(1)の提出用レポート＋解説
make report          # 提出用のみ
make explanation     # 解説のみ
make calculate       # 数値計算を再実行
make clean           # LaTeX中間ファイルのみ整理
```

Python環境の準備、ディレクトリ構成、保存データの詳細は [課題(1)のREADME](report/1/solution/README.md) を参照。
既存の計算プログラム原本は `report/1/solution/archive/solve_original.py` に保持している。
