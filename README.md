# 週間天気予報

気象庁の地域一覧から地域を選び、週間予報と気温予報を表示するFletアプリです。
予報区域と気温の観測地点は異なるため、別々に表示します。

## 実行方法

Python 3.9以上とインターネット接続が必要です。

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

## データ

- 地域一覧: https://www.jma.go.jp/bosai/common/const/area.json
- 週間予報: https://www.jma.go.jp/bosai/forecast/data/forecast/地域コード.json
- 欠測値は「--」で表示します。未対応の天気コードはコードのまま表示します。

