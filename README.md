# REPS

筋トレ・散歩・睡眠を記録して振り返るアプリです。

- **今日**: スクワット・ダンベル・散歩・睡眠をタップで記録します(押すとすぐ保存されます)
- **振り返り**: 週・月・年の棒グラフと、今月の運動した日のカレンダー
- **分析**: 散歩時間と睡眠時間の散布図と相関係数
- **設定**: 1タップの回数、音のオン・オフ

## 構成

- `app/index.html`: アプリ本体(1ファイルのWebページ)。Claudeのアーティファクトとして動き、利用者のSupabase接続を通して記録を読み書きします
- データ: Supabase のテーブル `public.events`

## テーブル

```sql
create table public.events (
  id bigint generated always as identity primary key,
  at timestamptz not null default now(),   -- 記録した日時(散歩・睡眠は終了時刻)
  kind text not null,                       -- スクワット / ダンベル / 散歩 / 睡眠
  value numeric not null,                   -- 回数、または分
  unit text,                                -- 回 / 分
  source text,                              -- アプリ / ウィジェット
  note text,                                -- 開始時刻、取り消し など
  created_at timestamptz not null default now()
);
create index events_kind_at_idx on public.events (kind, at);
alter table public.events enable row level security;
```
