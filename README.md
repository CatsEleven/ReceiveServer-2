# 車両データを活用した子ども向け交通安全マップの提案

1. .envファイルに次の事項を記載します。
2. ```pip install -r requirements.txt```で依存関係をインストールします。

| 項目                 | 詳細                                                                                               | 
| -------------------- | -------------------------------------------------------------------------------------------------- | 
| SUPABASE_URL         | supabaseのエンドポイントURLを記載します。<br>https://xxx.supabase.coの形式です。                   | 
| SUPABASE_KEY         | supabaseのシークレットキーを記載します。                                                           | 
| R2_ENDPOINT          | Cloudflare R2のエンドポイントURLを記載します。<br>https://xxx.r2.cloudflarestorage.comの形式です。 | 
| R2_ACCESS_KEY        | Cloudflare R2のアクセスキーを記載します。                                                          | 
| R2_ACCESS_KEY_SECRET | Cloudflare R2のシークレットアクセスキーを記載します。   