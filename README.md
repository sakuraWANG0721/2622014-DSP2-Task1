# 科学計算電卓

データサイエンスプログラミングⅡ 個別課題1

Flet公式の電卓サンプルを参考に、科学計算の機能を追加した。
参考コードを `classroom_reference.py` に保存した。このファイルは古いFletのAPIを使用しているため、実行用ではない。

参考: https://github.com/flet-dev/examples/blob/0b0c25be1947637751ce85ca0f134a974b9beed5/python/apps/studio-gallery/calculator.py

参考コードのMITライセンスは `LICENSE` に記載。

## 起動方法（Python 3.12）

```bash
cd 2622014-DSP2-Task1
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python calculator.py
```

FletのAPIの違いを避けるため、バージョンを0.28.3に固定しています。
新しいFastAPIはFlet 0.28.3のWeb版と合わないため、`fastapi==0.115.12` に固定しています。

## 使い方

- 通常モードでは四則演算、符号変更、百分率を使えます。
- 「科学計算モード」をオンにすると、9個のボタンが表示されます。
- 数値を入力してから、関数ボタンを押してください。例：`30 → sin` は `0.5`。
- `sin`、`cos`、`tan` は度数法（DEG）です。
- `log` は常用対数、`ln` は自然対数、`√` は平方根、`x²` は2乗、`10ˣ` は10の累乗です。`π` は円周率を入力します。
- `AC` で全消去します。`Error` の後は、数字を押すと入力し直せます。
- 0で割る、0以下の対数、負数の平方根、90度などのtan、計算範囲を超える値は `Error` と表示します。
- 四則演算は普通の電卓と同じく入力順に計算します。例：`2 + 3 * 4 =` は `20`。数式の優先順位や括弧には対応していません。
- 表示は有効数字12桁で丸め、その値で次の計算をします。そのため `1 / 3 * 3 =` は `0.999999999999` になります。

## 確認

```bash
.venv/bin/python -m unittest -v
```

四則演算、9個の科学計算ボタン、関数と四則演算の組合せ、エラーと入力し直しを確認します。

## 参考コードから変更した部分

- `UserControl` の古いAPIを `Container` に変更しました。
- 科学計算モードの切替と9個のボタン、`math`を使う計算処理を追加しました。
- 小数点の重複入力やエラー後の入力を直しました。
- GitHub Flowに合わせ、作業ブランチからPull Requestを作成してmainへマージします。
