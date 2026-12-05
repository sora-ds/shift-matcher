# ShiftMatcher（個別指導塾 シフト・振替マッチング管理アプリ）

個別指導塾での「講師の空き枠」と「生徒の通塾・振替希望枠」を一覧化し、条件に合うマッチング候補を素早く検索・出力できる Web アプリケーションです。

## 公開デモ（Render）
- **URL**: https://shift-matcher.onrender.com
- ※無料プランのため、アクセスが途切れていた初回起動時のみ読み込みに30〜50秒ほどかかります。

## 開発の背景・解決したい課題
- 講師ごとにシフトや担当可能科目が異なるため、振替授業の調整時に「どの曜日・コマに空きがあるか」を把握するのに時間がかかっていた
- 講師に空き枠を共有する際、生徒の個人名など不要な個人情報が露出しない配慮が必要だった
- 既存システムと直接 API 連携できない環境を想定し、CSV 経由で生徒データを取り込み・出力できる運用にしたかった

## 主な機能
- **空き枠・振替マッチング検索**: 曜日・コマ・科目・残席あり講師のみ・振替希望のみで絞り込み、科目と残席が一致するマッチング候補数を自動計算
- **権限による個人情報マスク**: 管理者ログイン時は生徒実名を表示、講師・ゲスト閲覧時は匿名ID（S-001 など）へ自動切り替え
- **講師ログイン＆シフト登録**: 講師アカウントでログインし、曜日×コマのグリッド画面から自分の出勤可能枠をチェックボックスで登録・更新
- **CSV インポート（管理コマンド）**: `python manage.py import_students` により、重複防止（`update_or_create`）かつトランザクション制御付きで生徒データを一括登録
- **検索結果の CSV エクスポート**: 絞り込み条件と権限（実名／匿名ID）を維持したまま CSV ダウンロード

## 使用技術
- **Backend**: Python / Django 6.1
- **Frontend**: HTML / Bootstrap 5
- **Database**: SQLite
- **Deploy**: Gunicorn / WhiteNoise（Render 対応）

## デモ用アカウント
- 講師アカウント: `tutor1` 〜 `tutor6` / パスワード: `pass1234`

## ローカル起動手順
```bash
git clone https://github.com/sora-ds/shift-matcher.git
cd shift-matcher
python -m venv .venv
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py import_students
python manage.py runserver
```
起動後、`http://127.0.0.1:8000/` へアクセスします。