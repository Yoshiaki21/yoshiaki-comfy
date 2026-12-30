# yoshiaki-comfy

個人利用のためのComfyUIカスタムノード集です。配布は行っていません。

## 含まれるノード

| ノード | 概要 |
|---|---|
| **Yoshiaki Wildcard Processor** (`YoshiakiWildcardProcessor`) | ワイルドカード構文のテキストを解決して文字列を出力する |
| **Yoshiaki Wildcard Encode** (`YoshiakiWildcardEncode`) | ワイルドカード構文とLoRA構文を解決し、LoRA適用済みの `MODEL`/`CLIP` とCLIP条件付け(`CONDITIONING`)を出力する |
| **Yoshiaki-LLMCaptionGenerator** (`YoshiakiLLMCaptionGenerator`) | WD14 Tagger等が出力したタグを画像と一緒にローカルLLM（Lemonade Server / llama-server）へ渡し、タグの補正やキャプション文を生成する |
| **Yoshiaki-PromptTranslator** (`YoshiakiPromptTranslator`) | 日本語プロンプトをローカルLLM（Lemonade Server / llama-server）へ渡し、Anima等の画像生成モデル向け英語プロンプトに変換する |
| **Yoshiaki LoRA Caption Load** (`YoshiakiLoRACaptionLoad`) | 指定フォルダ内のPNG画像とファイル名一覧を読み込む（LoRA学習用データセット準備の入力側） |
| **Yoshiaki LoRA Caption Save** (`YoshiakiLoRACaptionSave`) | 画像ファイル名に対応するキャプション(`.txt`)を、共通プレフィックス付きで保存する |
| **Yoshiaki WD14 Tagger** (`YoshiakiWD14Tagger`) | 画像をWD14系ONNXモデルでタグ付けする（booruタグ形式）。タグの優先順位並べ替え・ワイルドカード対応の除外タグをサポート |
| **Yoshiaki Save Image JXL** (`YoshiakiSaveImageJXL`) | save-image-extended と同じ方式でファイル名・フォルダを決めて JPEG XL（.jxl）で保存し、再生成に必要なパラメータ（seed・プロンプト・サンプラー・モデル・全ノードの値）をXMPに書き込む |
| **Yoshiaki Load Image JXL** (`YoshiakiLoadImageJXL`) | inputフォルダの JPEG XL（.jxl）・PNG・JPG を読み込む。JXLは `Yoshiaki Save Image JXL` がXMPに書いたプロンプト・seed・サンプラー設定をノード上に表示し、出力ソケットからも取り出せる（PNG/JPGは画像のみ） |
| **Yoshiaki-ResolutionLatent** (`YoshiakiResolutionLatent`) | 標準の Resolution Selector と Empty Latent Image を1つにまとめたノード。モデル別プリセット（Anima / Krea2 / MOSS-Image など）のアスペクト比・メガピクセルから幅・高さを計算し、全ゼロの潜在画像を出力する |
| **Yoshiaki Inspyrenet Rembg** (`YoshiakiInspyrenetRembg`) | InSPyReNet で画像の背景を除去し、透過画像（RGBA）とマスクを出力する |

`YoshiakiWildcardProcessor` / `YoshiakiWildcardEncode` は [ComfyUI-Impact-Pack](https://github.com/ltdrdata/ComfyUI-Impact-Pack) の `ImpactWildcardProcessor` / `ImpactWildcardEncode` を、この2ノードだけ使う用途に切り出して単独パック化したものです。`YoshiakiLLMCaptionGenerator` はもともと別リポジトリ [ComfyUI-LLM-Tagger](https://github.com/Yoshiaki21/ComfyUI-LLM-Tagger) として作っていたノードをこちらに統合したものです（当時の開発履歴は [docs/yoshiaki/tasks_done.LLM.md](docs/yoshiaki/tasks_done.LLM.md)、詳細仕様は [docs/yoshiaki/LLM_Caption_Node_指示書.md](docs/yoshiaki/LLM_Caption_Node_指示書.md) 参照）。`YoshiakiLoRACaptionLoad` / `YoshiakiLoRACaptionSave` は自分のフォーク [Image-Captioning-in-ComfyUI](https://github.com/Yoshiaki21/Image-Captioning-in-ComfyUI)（本家: [LarryJane491/Image-Captioning-in-ComfyUI](https://github.com/LarryJane491/Image-Captioning-in-ComfyUI)）から統合したものです。いずれもノード名・Pythonパッケージ名を独自のものに変更しているため、元のリポジトリと同一環境に共存インストールしても衝突しません。

---

## Yoshiaki Wildcard Processor

`wildcard_text` に書いたワイルドカード構文を解決し、`processed text` (STRING) として出力します。LoRAやCLIPは扱わず、テキスト生成だけが必要な場合に使います。

**入力**

| 名前 | 型 | 説明 |
|---|---|---|
| `wildcard_text` | STRING | ワイルドカード構文を含むプロンプト |
| `populated_text` | STRING | 実際にワークフロー実行時に解決される欄。`mode`により挙動が変わる |
| `mode` | populate / fixed / reproduce | 下記参照 |
| `seed` | INT | ワイルドカード選択・ランダム選択に使う乱数シード |

**出力**

| 名前 | 型 |
|---|---|
| `processed text` | STRING |

---

## Yoshiaki Wildcard Encode

`wildcard_text` に書いたワイルドカード構文とLoRA構文（`<lora:...>`）を解決し、LoRAを適用した `model`/`clip` と、CLIPエンコード済みの `conditioning` をまとめて出力します。

**入力**

| 名前 | 型 | 説明 |
|---|---|---|
| `model` | MODEL | 入力モデル |
| `clip` | CLIP | 入力CLIP |
| `wildcard_text` | STRING | ワイルドカード構文・LoRA構文を含むプロンプト |
| `populated_text` | STRING | 実際にワークフロー実行時に解決される欄。`mode`により挙動が変わる |
| `mode` | populate / fixed / reproduce | 下記参照 |
| `seed` | INT | ワイルドカード選択・ランダム選択に使う乱数シード |

**出力**

| 名前 | 型 | 説明 |
|---|---|---|
| `model` | MODEL | LoRA適用後のモデル |
| `clip` | CLIP | LoRA適用後のCLIP |
| `conditioning` | CONDITIONING | 解決後テキストをCLIPエンコードした条件付け |
| `populated_text` | STRING | 実際に使用された解決後テキスト |

### LoRA構文

```
<lora:LoRA名>                          重み1.0で適用
<lora:LoRA名:0.8>                      model/clip共通で重み0.8
<lora:LoRA名:0.8:0.6>                  model重み0.8, clip重み0.6
```

- 拡張子は省略可（`.safetensors` を自動補完）
- 同じLoRAタグを複数書いても1回しか適用されない
- `BREAK` でテキストを区切ると、区切りごとに個別にCLIPエンコードして連結する（Automatic1111互換の`BREAK`と同じ考え方）
- LoRA Block Weight（`LBW=`構文, Inspire Pack連携）や `LOADER=nunchaku` 構文は**非対応**です（未使用のため意図的に省略。詳細は[docs/yoshiaki/tasks_done.md](docs/yoshiaki/tasks_done.md)参照）

### LoRA情報表示・追加ボタン

`Select to add LoRA`でLoRAを選んでも、**その時点ではプロンプトに追加されません**。情報を見るだけ、選ぶだけ、という使い方ができます。

`Select to add LoRA`にはファイル名だけ（フォルダ名なし）が表示され、クリックするとフォルダ絞り込み済みのポップアップメニューから選べます。内部的には、ComfyUIの「モデルファイル存在チェック」と一致させる必要があるフォルダ込みのフルパスを保持する本体のウィジェットを非表示にし、見た目上の`Select to add LoRA`はボタン＋独自ポップアップの別ウィジェットに差し替えることで、余計な行を増やさずに警告を回避しています。

- **LoRA Info**: 選択中のLoRAについて、以下を表示するダイアログを開きます
  - ファイル名 / SHA256ハッシュ
  - 種類・ベースモデル、Civitaiへのリンク（初回表示時に自動取得。失敗時は「Retry」で再取得）
  - トリガーワード（LoRAファイル自体に埋め込まれたメタデータ＋Civitai由来の両方をマージ）。クリックで選択でき、「Copy selected」（選択したものだけコピー）と「Copy all」（すべてコピー）が使える
  - Civitaiのサンプル画像（seed/steps/cfg/sampler/model、Positive/Negativeプロンプトとそれぞれの「Copy」ボタン付き）
- **LoRA Add**: 選択中のLoRAを、実際に`<lora:名前>`の形で`wildcard_text`へ追加します。情報を確認してから「これを使う」と決めたときに押してください

[rgthree-comfy](https://github.com/rgthree/rgthree-comfy)（MITライセンス）のPower Lora Loaderにある同種の機能を参考にしていますが、**そのコードを移植したものではなく独自に書き直した縮小版**です。編集可能なメモ欄・独自の動画再生コントロール・開発者向けメニュー・モデル一括管理APIは含んでいません。キャッシュ（`modules/yoshiaki_lora_info/cache/`、`.gitignore`対象）も完全に独立しており、実際のrgthree-comfyのキャッシュファイルとは一切共有しません。

---

## `mode` の挙動（両ノード共通）

| mode | 動作 |
|---|---|
| `populate` | ワークフロー実行前に `wildcard_text` を解決し、結果を `populated_text` へ自動反映する（`populated_text` は編集不可）。実行後、自動的に `reproduce` に切り替わる |
| `fixed` | `wildcard_text` は無視し、`populated_text` をそのまま使う。`populated_text` は自由に編集できる（ここに直接ワイルドカード構文を書いても実行時に解決される） |
| `reproduce` | 1回だけ`fixed`として動作（直前の解決結果を再現）し、次回から自動的に`populate`へ戻る。同じ結果を再現したいときに使う |

---

## ワイルドカード構文リファレンス

`wildcards/` フォルダ（または設定した `custom_wildcards` フォルダ）に置いた `.txt` / `.yaml` ファイルがワイルドカードとして使えます。

### 基本: `__name__`

`wildcards/example.txt` に1行1候補で書くと、`__example__` と書いた箇所がランダムに1行へ置き換わります。`#` から始まる行はコメントとして無視されます。

```
__example__
```

サブフォルダに入れた場合は `__folder/name__` のようにパス区切りで参照します。`*` を使ったあいまい一致（例: `__*/dragon__`）にも対応しています。

### 固定行選択: `__name#N__`

`__example#2__` のように末尾に `#N` を付けると、乱数を使わずファイルのN行目（1始まり、コメント・空行除く）を固定で選びます。`.txt` ファイル限定・グロブとの併用不可です。

### 中括弧によるインライン選択: `{a|b|c}`

ファイルを用意しなくても、その場で選択肢を書けます。

```
{赤|青|黄}い花
```

- 重み付け: `{2::赤|1::青}` のように `数値::選択肢` とすると出現比率を調整できます
- 複数選択: `{2$$赤|青|黄}` のように `個数$$` を先頭に付けると、指定個数をスペース区切りで選び出します。範囲指定 `{1-2$$赤|青|黄}` や、区切り文字を挟んだ `{1-2$$,$$赤|青|黄}`（この場合カンマ区切りで結合）も可能です

### 繰り返し: `N#__name__`

`3#__example__` と単体で書くと、`__example__` をそれぞれ独立に3回ランダム解決し、結果を `|` で連結したテキストになります（例: `red flower|blue flower|yellow flower`）。

`{}` で囲んで `{3#__example__}` と書くと、その3回分の抽選結果から1つだけをランダムに選びます。用途に応じて使い分けてください。

### YAMLファイル

`.yaml` / `.yml` ファイルでは、キー名で参照できるネスト構造（1階層まで）に対応しています。

```yaml
colors:
  warm:
    - red
    - orange
  cool:
    - blue
    - green
```

この場合、`__colors__`（warm/coolの全値）、`__colors/warm__`（redかorange）のように参照できます。

---

## ワイルドカードファイルの場所

デフォルトはこのリポジトリ内の [`wildcards/`](wildcards) フォルダです。別の場所にある既存のワイルドカード集を使いたい場合は、[`yoshiaki-wildcard.ini.example`](yoshiaki-wildcard.ini.example) をコピーして `yoshiaki-wildcard.ini` を作り、`custom_wildcards` にパスを書いてください（設定すると、そのフォルダ**のみ**が参照され、`wildcards/` は使われなくなります）。

```ini
[default]
custom_wildcards = D:\GitHub_data\ComfyUI-Impact-Pack\wildcards
```

反映にはComfyUIの再起動、または右クリックメニュー等から `Yoshiaki: Refresh Wildcard List` コマンドを実行してください。

内容はキャッシュせず、毎回ディスクから読み直します（ファイルを編集したら即座に反映されます）。

### 「Select to add Wildcard」/「Select to add LoRA」のフォルダ絞り込み

ワイルドカードファイルやLoRAファイルが増えて選択肢が探しにくくなってきた場合のために、「Select to add Wildcard」の直上に「Wildcard Folder」、（`YoshiakiWildcardEncode`では）「Select to add LoRA」の直上に「LoRA Folder」というコンボが用意されています。ここでサブフォルダを選ぶと、それぞれの選択肢にはそのフォルダ**直下**にあるものだけが表示されます（サブフォルダの中身は含みません。さらに深い階層を見たい場合はその階層自体をフォルダ一覧から選んでください）。先頭の「(no folder)」は、サブフォルダに入れていないファイルを絞り込むための選択肢です。選んだフォルダはノード・種類ごとにブラウザの`localStorage`に記憶され、ワークフローファイル自体には保存されません。

---

## Yoshiaki-LLMCaptionGenerator

画像とWD14 Taggerなどのタグ文字列を、手元のLAN上で動くローカルLLM推論サーバーに送り、タグの補正やキャプション文（自然言語の説明文）をLLMに生成させるノードです。接続先は **Lemonade Server**（AMD製、OpenAI互換API）と **llama-server**（llama.cpp。ルータモードで動作確認済み）のどちらでも構いません。

```
[LoadImage] → [WD14Tagger] → 文字列(STRING) ┐
       └──────────────────────────────────→ [Yoshiaki-LLMCaptionGenerator] → text(STRING)
```

**入力（抜粋）**

| 名前 | 型 | 説明 |
|---|---|---|
| `image` | IMAGE | キャプション対象の画像（バッチ/リストどちらも可） |
| `tags`（ノード上の表示は`文字列`） | STRING | WD14 Tagger等から受け取るタグ文字列（このノード自体はタグ生成ノードに依存しない。単なるテキスト入力）。接続専用ソケット（`forceInput`）で、表示名はWD14 Taggerの出力ラベルに合わせている |
| `image_names`（ノード上の表示は`Name list`、任意） | STRING | ログに出す画像ファイル名一覧。`Yoshiaki LoRA Caption Load`の`Name list`を繋ぐ。接続専用ソケット |
| `reference_tags`（任意） | STRING | 衣装LoRA用。`caption_training_costume.txt`を使うときに、可変にしたい要素の生成時に使ったプロンプトを入力する（空欄時はテキストエリア内に「system pronptのcaption_training_costumeを使用する際に使用し、可変したい要素の生成時に使ったプロントを入力」と薄く表示される）。`caption_training_both_2char_v2.txt`使用時は、2人目キャラクターの識別情報欄として転用する（詳細は下記「2人キャラクターのキャプション生成」参照）。`caption_training_both_1char_set_v2.txt`使用時は、衣装タグと除外するタグの欄として使う（詳細は下記「キャラ＋固定衣装のキャプション生成」参照） |
| `prefix_tags` / `suffix_tags`（任意） | STRING | タグ列の前／最後に付ける固定タグ（下記「固定文言の追加」参照） |
| `prefix_text` / `suffix_text`（任意） | STRING | 自然文の前／後ろに付ける固定文（下記「固定文言の追加」参照） |
| `trigger_word` | STRING | 学習用データセットのトリガーワード（任意。指定するとタグ列の先頭に必ず挿入される） |
| `system_prompt_file` | COMBO | [`system_prompts/`](modules/yoshiaki_llm/system_prompts) フォルダ内の `.txt` から選択 |
| `llama_server` | COMBO | 接続先を名前で選ぶ（[名前付きサーバー一覧](#名前付きサーバー一覧yoshiaki-llm-serverstxt)）。`(manual)`のときは下の`llama_host`/`llama_port`を使う。名前を選ぶと`llama_host`/`llama_port`に値が入りグレーアウトする |
| `llama_host` / `llama_port` / `llama_api_key` | STRING/INT/STRING | LLMサーバーのAPI接続先（llama-server。Lemonade Server にも接続できる）。2026-12-10に`lemonade_*`から改名 |
| `model` | COMBO | 接続先から取得したモデル一覧。**llama-server接続時は画像入力に対応したモデルのみ**が表示される |
| `temperature` | FLOAT | 既定値`0`。**0のときはリクエストに含めず、サーバー側の設定（llama-serverの`presets.ini`等）の値を使う**。0より大きい値を入れたときだけその値を送る（詳細は下記「temperature / top_p の扱い」） |
| `max_tokens` / `timeout_sec` / `max_retries` 等 | — | 生成パラメータ・リトライ回数の設定 |

**出力**: `text` (STRING、旧名`caption_text`) — `image`と同じ枚数・同じ順序のキャプション文字列リスト。ラベルは接続先の`Yoshiaki LoRA Caption Save`の`text`入力に合わせている

### 動作の仕組み

- `system_prompt_file` で選んだ `.txt` の1行目（`<!-- output_mode: tags_only|caption_only|both -->`）から出力モードを自動判定します。ウィジェットではなくファイル側の指定です
- 接続失敗・タイムアウト・応答フォーマット不正などを分類し、パラメータを調整しながら`max_retries`回まで自動リトライします
- 実行結果は `modules/yoshiaki_llm/logs/`（`.gitignore`対象）にログとして残ります。`log_prompt`をONにすると送信内容と生応答も記録されます

### 固定文言の追加

低画質の画像を学習させるときなどに、`low quality, lowres, 3d, screencap`のような決まった文言を全画像のキャプションへ付けられます。LLMには送らず、応答を整形した後にノードがつなぐため、必ず書いたとおりに入ります。空欄なら何も付きません。

`both`で4つとも使った場合の出力:

```
trigger, low quality, lowres, 1girl, solo, standing, 3d, screencap. This is a low-quality 3D screencap. She is standing in a classroom. The image is blurry.
```

| output_mode | `prefix_tags` / `suffix_tags` | `prefix_text` / `suffix_text` |
|---|---|---|
| `both` | 使う（`prefix_tags`はトリガーワードの直後） | 使う |
| `tags_only` | 使う | 無視（ログに1行出る） |
| `caption_only` | 無視（ログに1行出る） | 使う |

- LLMが固定タグと同じタグを出した場合は、LLM側のタグを消します（大文字小文字、`_`とスペースの違いは無視）。自然文の重複は消しません
- 固定文の文末に`.`・`!`・`?`が無ければ`.`を補います。欄の中の改行はスペースになります（タグ欄では区切り扱い）
- 生成に失敗した画像は空文字のままで、固定文言だけのキャプションにはなりません
- 固定文言を変えると、ComfyUIがノードを再実行するため全画像をLLMで生成し直します
- 全画像に同じ内容が付くので、低画質の画像だけを別フォルダに分けて実行してください

### temperature / top_p の扱い

サンプリング設定はサーバー側（llama-serverの`presets.ini`等でモデルごとに設定）に任せる前提です。`YoshiakiPromptTranslator`も同じ扱いです。

- **`top_p`は送りません**。ウィジェットもありません（以前は`1.0`固定で常に送っていたため、preset側の値が上書きされていました）
- **`temperature`は0（既定値）なら送りません**。presetと違う値を試したいときだけ、0より大きい値を入れてください
- `temperature`が0のときは、リトライ時に温度を+0.2ずつ上げる調整も行わず、`max_tokens`を減らすだけにします（サーバー側の実際の値が分からないため）
- ログには、送っていない値が`temp=server` / `top_p=server`と出ます
- `temperature=0`（greedy）を明示して送る方法はありません。必要なら`0.01`などを入れるか、preset側で設定してください
- 既定値が0になったのは新しく置いたノードだけです。以前保存したワークフローに`0.3`などが入っている場合は、その値が送られます

### 前提条件

- LAN上（またはlocalhost）で **Lemonade Server** または **llama-server**（llama.cpp）が起動している必要があります。既定の接続先は開発時の環境に合わせたLAN内IPになっているため、`llama_host` / `llama_port` ウィジェット、または `llama_server`（下記の名前付きサーバー一覧）で自分の環境に合わせて変更してください。サーバーの種別は `/v1/models` の応答から自動判別されるため、切り替え用の設定項目はありません
- `model` の候補は、ノードの `llama_server` / `llama_host` / `llama_port` を変更したとき・「Refresh Models」ボタンを押したとき・ワークフロー読み込み直後に再取得されます。再取得の結果はComfyUIのログに `[yoshiaki-comfy LLM] モデル一覧を更新しました (http://<host>:<port>, 画像対応モデルのみ): N件` のように出ます
- ComfyUI起動時・ブラウザF5時・キュー投入時のモデル一覧は、**最後に再取得へ成功した接続先**に対して取得されます。この接続先はリポジトリ直下の `yoshiaki-llm.ini`（自動生成・`.gitignore` 対象）に記録され、記録が無い場合のみ `modules/yoshiaki_llm/llm_common.py` の `DEFAULT_LLAMA_HOST` / `DEFAULT_LLAMA_PORT` が使われます。そのため、ノードの接続先を変えて一度モデル一覧が更新されれば、次回の起動・F5以降はその接続先が使われます（`api_key` はファイルに保存されません）

### 名前付きサーバー一覧（yoshiaki-llm-servers.txt）

リポジトリ直下に `yoshiaki-llm-servers.txt`（`.gitignore` 対象）を置くと、`llama_server` コンボから名前で接続先を選べます。[`yoshiaki-llm-servers.txt.example`](yoshiaki-llm-servers.txt.example) をコピーして作ってください。`YoshiakiPromptTranslator` と共通です。

```
# コメント行・空行は無視
192.168.85.54:8080 8060S
192.168.85.57:8080 main pc
```

- 1行1サーバーで、最初の空白までが `host:port`、残りがコンボに出る名前（名前の途中の空白も可）
- 書式が正しくない行・名前が重複した行（後のほう）は読み飛ばし、ComfyUIのログに出ます
- ファイルを書き換えたら「Refresh Models」ボタン（またはブラウザF5）でコンボの選択肢が更新されます
- 実行時は名前からファイルを読み直すため、アドレスを書き換えても名前を選び直す必要はありません。名前がファイルから消えていた場合は警告を出し、`llama_host` / `llama_port` に残っている値で実行します
- 同じ種類のノードを複数置いて別々のサーバーへ向けた場合、`yoshiaki-llm.ini` に残るのは最後に更新に成功した1つだけです。ただし `model` の値でキュー投入が弾かれることはありません（ノード側で `model` をコンボの厳密一致検証から外しているため）
- 本ノードは画像を必須入力とするため、モデルごとの対応modality情報を返すサーバー（llama-server）に接続した場合は、`model` コンボに画像入力対応モデルだけを表示します。Lemonade はこの情報を返さないため全モデルが表示されます
- ComfyUI-Impact-Pack等のような他のカスタムノードパックへのコード依存はありません（`tags`入力にWD14 Taggerを繋ぐのはワークフロー上の運用であり、コード上の依存ではありません）

### 同梱のシステムプロンプト

`system_prompt_file`で選びます。出力モード（1行目の`output_mode`）によって、ノードが出す`text`の形が変わります。

| ファイル | 出力モード | 用途 |
|---|---|---|
| `caption_tags_only.txt` | `tags_only` | WD14のタグを画像で確かめて直し、タグ列だけを出す |
| `caption_text_only.txt` | `caption_only` | 画像を自然文（1〜3文）で説明する |
| `caption_training_both.txt` | `both` | キャラLoRA（Anima）の学習用。タグ列＋自然文 |
| `caption_training_costume.txt` | `both` | 衣装LoRA（Anima）の学習用。トリガーワードが衣装を表す |
| `caption_training_krea2.txt` | `caption_only` | Krea 2向けLoRAの学習用。自然文だけ |
| `caption_training_both_2char_v2.txt` | `both` | 2人キャラの学習用（下記「2人キャラクターのキャプション生成」） |
| `caption_training_both_1char_set_v2.txt` | `both` | キャラ＋固定衣装の学習用（下記「キャラ＋固定衣装のキャプション生成」） |

**出力モードごとの`text`の形**

- `both`: `トリガーワード, タグ列. 自然文`。トリガーワードはLLMの応答に関係なく、ノードが必ずタグ列の先頭に入れる（LLMがタグ列にトリガーワードを書いていた場合は重複を取り除く）
- `tags_only` / `caption_only`: LLMの応答がそのまま`text`になる。**ノードはトリガーワードを付けない**。自然文中の`@トリガーワード`の`@`だけは取り除く（`caption_only`のみ）

#### `caption_tags_only.txt`（タグ補正のみ）

WD14のタグ候補を画像と見比べ、見えないタグを消し、見落としを足し、同じ物を指す重複タグをまとめます。髪色・髪型・瞳の色、品質タグ・年代タグは出しません。

- `trigger_word`は空欄でよい（入れてもタグ列には入らない）
- 出力例: `smile, school uniform, sitting, classroom, holding book`

#### `caption_text_only.txt`（自然文のみ）

画像の内容（ポーズ・表情・服・小物・動作・背景）を1〜3文の英語で説明します。WD14のタグは参考にするだけで、画像と食い違えば画像を優先します。髪色・髪型・瞳の色には触れません。

- `trigger_word`を入れると、それをキャラの名前として文中で使う。空欄なら`a girl`などの一般的な言い方になる
- 出力例: `charactername sits in a classroom wearing a school uniform, smiling toward the viewer.`

#### `caption_training_both.txt`（キャラLoRA・基本）

キャラLoRA（Anima）の学習用です。タグ列と自然文の両方を出します。髪色・髪型・瞳の色はトリガーワードに覚えさせるため書きません。服・小物（数を画像で確かめる）・ポーズ・表情・動作・背景は書きます。

- `trigger_word`: キャラのトリガーワード（必須）
- `reference_tags`: 空欄にする
- 出力例: `charactername, 1girl, smile, school uniform, sitting, classroom. charactername sits in a classroom wearing a school uniform, smiling toward the viewer.`
- 構図のタグ（`cowboy shot`など）はタグ列にだけ入り、自然文には入らない

#### `caption_training_costume.txt`（衣装LoRA）

衣装LoRA（Anima）の学習用です。**トリガーワードはキャラではなく衣装を表します**。衣装を構成する服・小物はキャプションから除き、着ている人の髪色・瞳の色・体型などは逆に書きます（衣装LoRAでは着る人を自由に変えられるようにするため）。

- `trigger_word`: 衣装のトリガーワード
- `reference_tags`: 衣装を生成したときに使ったタグ（Illustrious系の衣装LoRAのプロンプト）をカンマ区切りで入れる。WD14のタグのうち、これと同じ物を指すタグ（色の言い方・単数複数・分け方が違っても同じ物なら）が除かれる
- `reference_tags`に無い小物（髪のリボン・髪留めなど）は衣装の一部とみなさず、色も含めて書く
- 画像の衣装が欠けていたり違うアイテムに置き換わっていたりしても、衣装に関するタグは書かない（そういう画像を学習に使うかどうかは別に判断する）
- キャラ名・作品名のタグ（`name (series)`形式など）は、LLMがキャラを知っていても必ず除く。衣装が特定のキャラと結びつかないようにするため
- 出力例: `TRIGGERWORD, smile, sitting, classroom, blonde hair, blue eyes. Wearing TRIGGERWORD, she sits in a classroom, her blonde hair falling past her shoulders as she smiles toward the viewer.`

```
reference_tags の例:
black sailor dress, red neckerchief, white thighhighs, black loafers
```

#### `caption_training_krea2.txt`（Krea 2向け、自然文のみ）

Krea 2のLoRA学習用です。Krea 2はQwen3-VLベースのテキスト理解を使うため、タグ列ではなく自然文だけを出します。文の数は決めず、画像ごとに変わる要素（ポーズ・動作・表情・服と小物・背景・光・画角）を漏れなく書くことを優先します（書かなかった要素はキャラの一部として覚えられ、プロンプトで変えにくくなるため）。

- `trigger_word`: キャラのトリガーワード。文の主語として使われる
- `reference_tags`: 空欄にする
- 髪色・髪型・瞳の色は書かない
- Anima向けと違い、画角（`close-up`・`from above`など）も文中に書く
- `caption_only`なので、ノードはトリガーワードを先頭に付けない。トリガーワードはLLMが書いた文中にだけ出る
- 出力例: `suzune stands on a rooftop at dusk in a waist-up shot, smiling with one hand raised, wearing a white blouse and a red ribbon, with warm orange light from behind.`

### 2人キャラクターのキャプション生成（`caption_training_both_2char_v2.txt`）

2人のキャラクター（それぞれ別のトリガーワードを持つ）が一緒に写っている学習画像用のシステムプロンプトです。2人の**関係・やり取り**を覚えさせるデータセットを想定しています。**ノードのコード修正は不要**で、衣装LoRA用の`reference_tags`欄を2人目キャラの識別情報欄として使います。

- **どの画像にも2人が必ず写っている前提**です。1人だけの画像は別のバッチに分け、1人用のプロンプト（`caption_training_both.txt`等）で処理してください
- 2人の関わり（`holding hands`・`hug`などの接触、`looking at another`・`eye contact`などの視線、`side-by-side`・`face-to-face`などの位置関係、一緒にしている動作）を最優先で書きます。タグ候補に無くても、画像ではっきり見えれば追加します
- 体の特徴（髪色・基本の髪型・瞳の色・肌の色・ほくろ・体型・角や尻尾などの体の部位）は、どちらのキャラについてもキャプションに書きません（トリガーワードに覚えさせるため）。髪型（ポニーテール等）・胸の大きさ・髪飾りなどの小物・表情・一時的な状態（`blush`等）は書きます

**入力の割り当て**

| 欄 | 役割 |
|---|---|
| `trigger_word` | キャラAのトリガーワード。従来通りタグ列先頭に自動挿入される |
| `reference_tags` | キャラBの識別情報。以下の固定フォーマットで入力する（**必須**） |
| `system_prompt_file` | `caption_training_both_2char_v2.txt` |

```
IDENTITY_BLOCK
character_b_trigger_word: hikari_mz
character_b_features: black hair, red eyes
```

- 1行目`IDENTITY_BLOCK`は固定文字列。2〜3行目のトリガーワード・特徴を実際のキャラBに合わせて書き換える
- `character_b_features`は、画像中のどちらがキャラBかをLLMに見分けさせるためだけの情報で、タグ・自然文には出力されない。見分けには**変わらない特徴**（髪色・瞳の色・肌の色・ほくろ・角や尻尾など）だけが使われ、髪型・服・位置・ポーズは使われないため、ここには変わらない特徴を書く（`short hair`のような髪型は見分けに使われない）
- `reference_tags`はウィジェット直接入力だとバッチ内の全画像へ同じ内容がブロードキャストされる（`tags`と同じ`resolve_tags_per_image`の仕組み）。同じ2人組の画像だけをまとめてバッチ処理する運用を想定している。バッチ内で組み合わせが変わる場合は、外部からSTRINGリストを`reference_tags`へ接続すれば画像ごとに変えられる

**出力フォーマット**

タグ列は「キャラAのトリガーワード（コードが自動挿入）, キャラBのトリガーワード, `2girls`, 関わりのタグ, 構図・ポーズ・表情・服・小物・動作・背景」の順の1列です。人数タグは`2girls`だけを使います（`1girl`・`solo`・`multiple girls`は使わない）。自然文では2人の関わりを先に書き、服・ポーズ・動作がどちらのものかを文の構造で書き分けます。

```
suzune_sy, hikari_mz, 2girls, holding hands, looking at another, side-by-side, upper body, sitting, smile, blush, twintails, school uniform, classroom. suzune_sy and hikari_mz sit side by side in a classroom, holding hands and looking at each other. suzune_sy smiles while wearing a school uniform, and hikari_mz, in the same uniform with her hair in twintails, blushes.
```

> 以前の`caption_training_both_2char.txt`は`reference_tags`を空欄にすると1人用として動く作りでしたが、v2は2人が写っている前提です。`reference_tags`を空欄にすると、キャラBのトリガーワードが分からないまま2人用として処理されます。

### キャラ＋固定衣装のキャプション生成（`caption_training_both_1char_set_v2.txt`）

1人のキャラクターが**いつも同じ衣装**を着ている学習画像用（キャラ＋衣装LoRA、Anima向け）のシステムプロンプトです。キャプションでは2つの語を使い分けます。

- **トリガーワード**: キャラの体の特徴だけ（髪色・瞳の色・肌の色・獣耳や尻尾など）を表す
- **衣装タグ**（`outfit_tag`）: 固定衣装の全アイテムをひとまとめにして表す

体の特徴と固定衣装のアイテムは、それぞれトリガーワードと衣装タグに覚えさせるため、キャプションには書きません。表情・ポーズ・髪型（ポニーテール等）・胸の大きさ・衣装に含まれない小物・持ち物・衣装の状態（`open jacket`・`hat removed`など）・背景は書きます。

> v1（`caption_training_both_1char_set_v1.txt`）はトリガーワード1つでキャラと衣装の両方を表すもので、`reference_tags`も単純なタグ列でした。v2は衣装を別のタグに分けたため、`reference_tags`の書き方が下記の固定フォーマットに変わっています。

**入力の割り当て**

| 欄 | 役割 |
|---|---|
| `trigger_word` | キャラのトリガーワード。従来通りタグ列の先頭に自動で入る |
| `reference_tags` | 衣装タグと、キャプションから除くもの。以下の固定フォーマットで入力する（**必須**） |
| `system_prompt_file` | `caption_training_both_1char_set_v2.txt` |

```
OUTFIT_BLOCK
outfit_tag: racing outfit
body_features: horse ears, horse tail
outfit_items: racing jacket, white skirt, black gloves, knee boots
```

- 1行目`OUTFIT_BLOCK`は固定文字列。2〜4行目をキャラ・衣装に合わせて書き換える
- `outfit_tag`: 衣装タグ。タグ列（`1girl, solo`の直後）と自然文にそれぞれ1回、書いたとおりの文字列で出る。除外するタグではない
- `body_features`: キャラの体の特徴のうち、衣装に見えやすいもの（獣耳・尻尾・角・翼など）を書く。ここに書いた部位は「付け耳かどうか」を判定せずに必ず除く。ただし`tail wagging`・`ears down`のような状態・動きのタグは残る。空欄でもよい
- `outfit_items`: 画像生成時に使った衣装のタグ（服・靴・靴下・手袋・帽子、衣装に含まれる小物）。ここに書いたアイテムは除き、**書いていないアイテムは「衣装以外の追加アイテム」として残す**。空欄のときは服・靴・靴下・手袋・帽子をまとめて固定衣装とみなして除く（髪飾り・イヤリング等の頭まわりの小物と持ち物は残る）
- 照合は文字列の完全一致ではなく「同じ物かどうか」で行う。例えば`black sailor dress`を書けば、同じ服を指す`dress`・`sailor collar`・`serafuku`なども除かれる
- 髪色・瞳の色・肌の色・ほくろ・体型・基本の髪型（`hime cut`・`ahoge`など）は、`reference_tags`に書かなくても常に除かれる
- `reference_tags`はウィジェットに直接書くとバッチ内の全画像に同じ内容が使われる。同じキャラ・同じ衣装の画像だけをまとめて処理する前提

**出力フォーマット**

```
hikari_mz, 1girl, solo, racing outfit, cowboy shot, standing, smile, closed eyes, ponytail, hair ribbon, open jacket, hand on own hip, holding bag, outdoors, racetrack. hikari_mz in her racing outfit stands at a racetrack with her eyes closed and a smile, her jacket open, one hand on her hip and a bag in the other, a ribbon tied in her ponytail.
```

この例では`outfit_items`にジャケット・スカート・手袋・ブーツを書いているので、それらのタグは出ていません。`hair ribbon`は`outfit_items`に無いため追加アイテムとして残っています。

> 生成した画像でこのLoRAを使うときは、プロンプトにトリガーワードと衣装タグの両方を書きます（例: `hikari_mz, racing outfit`）。衣装タグを書かなければ、別の衣装を着せやすくなります。

---

## Yoshiaki-PromptTranslator

日本語で書いたプロンプトを、手元のLAN上で動くローカルLLM推論サーバー（`YoshiakiLLMCaptionGenerator`と共通。Lemonade Server / llama-server のどちらでも可）に送り、Anima等の画像生成モデル向けの英語プロンプトに変換するノードです。翻訳不要な固定タグ（品質タグ・score系・人数/構図タグ等）と、翻訳が必要な日本語本文を別々の入力に分けているため、日本語部分だけがLLMに渡されます。

```
[Yoshiaki-PromptTranslator] → combined_prompt(STRING) → (画像生成ワークフローのプロンプト欄へ)
                            → translated_prompt(STRING)（デバッグ・確認用）
```

**入力（抜粋）**

| 名前 | 型 | 説明 |
|---|---|---|
| `fixed_tags` | STRING | 翻訳不要の固定タグ（品質タグ・`score_1`〜`3`・`1girl`/`solo`等）。そのまま最終出力の先頭に使われる。空欄可 |
| `japanese_prompt` | STRING | 翻訳が必要な日本語本文 |
| `system_prompt_file` | COMBO | [`system_prompts_translate/`](modules/yoshiaki_llm/system_prompts_translate) フォルダ内の `.txt` から選択。`YoshiakiLLMCaptionGenerator`用の`system_prompts/`とは別フォルダで、互いのファイルは混在しない |
| `llama_server` | COMBO | 接続先を名前で選ぶ（[名前付きサーバー一覧](#名前付きサーバー一覧yoshiaki-llm-serverstxt)）。`(manual)`のときは下の`llama_host`/`llama_port`を使う。名前を選ぶと`llama_host`/`llama_port`に値が入りグレーアウトする |
| `llama_host` / `llama_port` / `llama_api_key` | STRING/INT/STRING | LLMサーバーのAPI接続先（llama-server。Lemonade Server にも接続できる）。2026-12-10に`lemonade_*`から改名 |
| `model` | COMBO | 接続先から取得したモデル一覧（本ノードは画像を扱わないため絞り込みはせず全件表示） |
| `temperature` | FLOAT | 既定値`0`。0のときは送らずサーバー側の設定値を使う（`YoshiakiLLMCaptionGenerator`の「temperature / top_p の扱い」と共通。`top_p`も送らない） |
| `max_tokens` / `timeout_sec` / `max_retries` 等 | — | 生成パラメータ・リトライ回数の設定 |

**出力**

| 名前 | 型 | 説明 |
|---|---|---|
| `combined_prompt` | STRING | `fixed_tags` + 翻訳結果を結合した最終プロンプト（そのまま画像生成ワークフローへ渡せる完成形）。両者の間は改行＋空行1つで区切る。`fixed_tags`は書いたまま（末尾の`,`も残る）使う |
| `translated_prompt` | STRING | 翻訳結果のみ（`fixed_tags`を含まない）。デバッグ・確認用 |

### 動作の仕組み

- `system_prompt_file` で選んだ `.txt` の1行目（`<!-- output_mode: prompt_translation -->`）から出力モードを判定します。**作風（アニメ調／実写）ごとに別ファイルを用意し、ここで切り替えます**（ノードのコード変更は不要。モデル固有の調整が必要になったらファイルを追加します）
- `japanese_prompt`が空欄のときはLLMを呼ばず、`fixed_tags`をそのまま`combined_prompt`として返します（翻訳対象が無い回のパススルーとして使えます）
- `system_prompt_file`が不正（メタデータ行が無い・`prompt_translation`以外）なときは、`fixed_tags`の内容に関わらず両出力とも空文字にします
- 接続失敗・タイムアウト・応答フォーマット不正などを分類し、パラメータを調整しながら`max_retries`回まで自動リトライします（`YoshiakiLLMCaptionGenerator`と共通のロジック）
- 実行結果は `modules/yoshiaki_llm/logs_translate/`（`.gitignore`対象。`YoshiakiLLMCaptionGenerator`の`logs/`とは別フォルダ）にログとして残ります。`log_prompt`をONにすると送信内容と生応答も記録されます

### 同梱のシステムプロンプト

どれもキャラクターの定義やタグは`fixed_tags`に別で書く前提です。

| ファイル | 何をするか | 入力（`japanese_prompt`） |
|---|---|---|
| `translate_anime.txt` | 構図・背景などの日本語を、アニメ調の画像生成モデル（Anima等）向けの英文に翻訳する | 日本語 |
| `translate_photo.txt` | 同上、実写の画像生成モデル向け | 日本語 |
| `scene_from_toriigate.txt` | ToriiGateが画像から書き出した説明文から、キャラ固有の要素を消して構図・背景などだけを残す（翻訳はしない） | ToriiGateの英文（min_structured_md形式） |

#### `translate_anime.txt` / `translate_photo.txt`（翻訳）

**構図・カメラ・背景・光・雰囲気などの日本語を、英語の自然文1段落（1〜4文）に翻訳する**ためのプロンプトです。タグの羅列にはしません。

| ファイル | 向いている用途 | 特徴 |
|---|---|---|
| `translate_anime.txt` | アニメ調の画像生成モデル（Anima等） | 構図の用語（`from a low angle`、`cowboy shot`、`depth of field`等）を使って訳す |
| `translate_photo.txt` | 実写の画像生成モデル | 上記に加えて撮影の用語（`shallow depth of field`、`bokeh`、`golden hour`、`natural light`等）を使って訳す。レンズ・カメラ・フィルムの名前（`35mm lens`等）は日本語に書かれているときだけ使う |

両方に共通の決まり:

- 日本語に書かれていることは、人物の描写（容姿・服装・表情）も含めて全部訳す。省きたいものは入力側で書かない
- 書かれていないもの（物・人物・色・光・品質タグ・画家名・`anime style`や`photorealistic`などの作風の言葉）は足さない。仕上がりの作風は生成モデルと`fixed_tags`で決まる
- 日本語から明らかに読み取れる見た目は書き足してよい（例:「夕焼け」→ `at sunset, with warm orange light`）
- 文の順番は「構図・カメラ → 人物とポーズ → 背景 → 光と雰囲気」
- 出力は英文だけ（前置き・説明・引用符・Markdown・改行なし）

出力例（入力: `下からのアングル、雨上がりの夜の街、ネオンが水たまりに反射`）:

| ファイル | 出力 |
|---|---|
| `translate_anime.txt` | Viewed from a low angle, a rain-washed city street at night, with neon lights reflecting in the puddles on the ground. |
| `translate_photo.txt` | From a low angle looking upward, a city street at night just after the rain, with neon lights reflecting in puddles on the wet road. |

入力に作風で訳し方が変わる言葉が無いと、2つの出力はほぼ同じになります。実写用で撮影の用語が出るのは、「逆光」「背景をぼかす」「被写界深度」などを日本語に書いたときです。

#### `scene_from_toriigate.txt`（キャラ要素の削除）

翻訳ではなく、ToriiGate-0.5が画像から書き出したmin_structured_md形式の英文から、**キャラ固有の要素を消して構図・背景などだけを残す**プロンプトです。同じような構図・背景で、別のキャラの似た画像を作るときに使います。

- `japanese_prompt`にToriiGateの文章を入れます（英文のままで構いません。別ノードの出力をつないでも使えます）
- `fixed_tags`には新しいキャラの定義を書きます。`combined_prompt`は「新しいキャラの定義 → 空行 → キャラ要素を消した説明文」になります
- `# 1. Thoughts about characters`は丸ごと削除し、キャラ名・作品名は`she`/`her`/`the girl`などに置き換えます。キャラ名の見出し（例: `## Karyl (princess connect!)`）は`## Character`になり、ほかの見出しはそのまま残ります
- **消すもの**: 髪・瞳・肌の色、髪の長さ・髪型、獣耳・角・尻尾・翼などの体の部位、体型・胸の大きさ、タトゥー・ほくろ・傷
- **残すもの**: 服装、髪飾りなどの小物、持ち物・武器、ポーズ、表情、構図、背景、光、エフェクト。服も変えたいときは`fixed_tags`側で上書きしてください
- 体の特徴と他の要素が混ざった文は、体の特徴の部分だけを消します（例: 「左目が紫に光る」→「片目が強く光る」、「長い黒髪がなびく」→「髪がなびく」）

`system_prompts_translate/`フォルダに1行目が`<!-- output_mode: prompt_translation -->`の`.txt`を置くと、自作のプロンプトもコンボボックスに自動で表示されます。

> `translate_anime.txt`は以前`translate_anima.txt`という名前でした。旧名を選んで保存したワークフローは`system_prompt_file`を選び直してください。選び直さないと、キューに入れたときにノードが弾かれ、出力が空になります。

### 前提条件

- `YoshiakiLLMCaptionGenerator`と同様、LAN上（またはlocalhost）で **Lemonade Server** または **llama-server** が起動している必要があります

---

## Yoshiaki LoRA Caption Load / Save

LoRA学習用データセットの準備（画像 + キャプションのペア作成）を補助する2ノードです。WD14 Taggerと組み合わせて使うことを想定しています。

```
[Yoshiaki LoRA Caption Load] → Image list ──────────→ [WD14Tagger] → tags
       ├─ Name list ─────────────────────────────────────────────────┐
       └─ path ──────────────────────────────────────────────────┐   │
                                                                   ▼   ▼
                                                        [Yoshiaki LoRA Caption Save]
```

- **Yoshiaki LoRA Caption Load**: `path`で指定したフォルダ内のPNG画像を全て読み込み、`Image list`（画像バッチ）と`Name list`（ファイル名一覧、改行区切り）、`path`（そのまま）を出力する。`Name list`と`Image list`は同じ1回のフォルダ走査結果を**ファイル名順にソート**したもので、必ず同じ件数・同じ順序になる（拡張子の大文字小文字は区別しない）
- **Yoshiaki LoRA Caption Save**: `Name list`・`path`・`text`（キャプション文字列）を受け取り、画像ファイルと同じ名前の`.txt`を保存する。`text`にリスト出力（WD14 Tagger / LLMCaptionGenerator）を繋ぐと全件をまとめて受け取り、**`Name list`のi番目とキャプションのi番目を常に1対1で対応付けて**書き出す。`prefix`（任意）を指定すると、トリガーワード等をキャプションの先頭に自動で付加できる
  - `output_path`（任意）: 保存先フォルダを`path`と別にしたい場合に指定する。空欄なら従来通り`path`にのみ`.txt`を保存する（画像コピーは発生しない）。指定すると、そのフォルダへ`.txt`と**元画像ファイルのコピー**の両方を書き出す（元画像は再エンコードせずそのままコピーするので画質劣化なし）
  - `overwrite`（任意、既定OFF）: 対応付け自体はON/OFFに関係なく常に位置ベースの1対1。OFFのときは保存先に既に`.txt`がある名前を**スキップ**する（既存ファイルには一切触れない）。ONにすると既存ファイルの有無を無視して`.txt`と画像コピーを上書きする。同じモデルの比較のため、出力先を変えずに何度も captioning をやり直したい場合などに使う
  - `Name list`の件数とキャプションの件数が食い違う場合は警告を出し、少ない方の件数分だけ書き出す（余ったキャプションが別のファイル名に回ることはない）

**既知の制約（本家・フォーク由来、今回の統合ではそのまま維持）**:
- 画像は**PNGのみ**対応

**yoshiaki-comfy側で修正済みの点（本家・フォークにあった潜在バグ）**:
- フォルダ内にPNG画像が1枚も無い場合、以前は分かりにくいエラーで落ちていたが、明確な`FileNotFoundError`（「No PNG images found in path ...」）で止まるようにした
- フォルダ内の画像が**ちょうど1枚**のときに出力の型が壊れる不具合を修正（1枚でも複数枚でも同じ処理になるよう統一）
- `Yoshiaki LoRA Caption Load`のノード上に、読み込んだ画像枚数を表示するようにした（他のノードには渡らない、このノード自身の表示のみ）
- 画像ファイル名とキャプション`.txt`の中身がずれる不具合を修正（2026-09-08）。原因は2つ: ①`Yoshiaki LoRA Caption Save`が`overwrite=ON`時にノードインスタンス内のカウンターで「今回は何番目か」を数えていたが、ComfyUIはキュー実行をまたいでノードインスタンスを再利用するため、途中キャンセルや画像枚数の違うフォルダへの切り替えでカウンターがずれ続けていた。②`Yoshiaki LoRA Caption Load`が`Name list`を`glob('*.png')`、`Image list`を`os.listdir`＋小文字比較という別々の走査で作っていたため、Linuxで`.PNG`などの大文字拡張子やドット始まりのファイルが片方にだけ入り件数が食い違っていた。Saveは`INPUT_IS_LIST`で全キャプションをまとめて受け取る位置ベースの1対1対応に、Loadは単一走査＋ソートに変更した

---

## Yoshiaki WD14 Tagger

画像をWD14系のONNXタグ分類モデルでbooruタグ形式にタグ付けするノードです。`YoshiakiLoRACaptionSave`や`YoshiakiLLMCaptionGenerator`の`tags`入力に繋いで使う想定です。

**入力（抜粋）**: `image` (IMAGE) / `model`（COMBO、選択したモデルが未取得ならHugging Faceから自動ダウンロード） / `threshold` / `character_threshold` / `replace_underscore` / `trailing_comma` / `exclude_tags`（`fnmatch`のワイルドカード対応。例: `"* hair"`で`"brown hair"`等をまとめて除外）

**出力**: `STRING`（画像枚数分のリスト）

**独自機能**:
- **タグの優先順位並べ替え**: [modules/yoshiaki_wd14tagger/priority.json](modules/yoshiaki_wd14tagger/priority.json) で定義したカテゴリ順（髪→目→表情→体→服→アクセサリ→ポーズ→背景→品質メタ、の順）にgeneralタグを並べ替える。キャラクター名タグは常に先頭固定
- **モデルの保存先**: `modules/yoshiaki_wd14tagger/models/`（このノード専用。`.gitignore`対象）。個別設定は[`config.user.json.example`](modules/yoshiaki_wd14tagger/config.user.json.example)をコピーして`config.user.json`を作ると上書きできる（`.gitignore`対象）
- **推論はCPU限定**（`config.json`の`ortProviders`が`CPUExecutionProvider`のみ）

**前提条件・注意点**:
- 元の [ComfyUI-WD14-Tagger](https://github.com/pythongosssss/ComfyUI-WD14-Tagger) にあった「ComfyUI上のどの画像でも右クリックしてその場でタグ付けする」機能（キャンバス全体に影響するコンテキストメニュー拡張）は、このリポジトリでは統合していません。ワークフロー上に`Yoshiaki WD14 Tagger`ノードを置いて使う通常の使い方には影響ありません
- 選択したモデルが未ダウンロードの場合、実行時にHugging Faceから自動でダウンロードします（数百MB程度になることがあります）

---

## Yoshiaki Save Image JXL

画像を JPEG XL（`.jxl`）で保存します。ファイル名・フォルダの決め方は [save-image-extended-comfyui](https://github.com/audioscavenger/save-image-extended-comfyui)（2.88）のロジックを移植したもので、同じキー指定なら同じフォルダ構成・ファイル名になります。画像を再生成するための情報をXMPに書き込みますが、**ワークフロー本体は埋め込みません**。仕様の詳細は [docs/yoshiaki/JXL_Save_Node_指示書.md](docs/yoshiaki/JXL_Save_Node_指示書.md) 参照。

**入力**

| 名前 | 型 | 既定値 | 説明 |
|---|---|---|---|
| `images` | IMAGE | — | 保存する画像（バッチ・リスト対応） |
| `filename_prefix` | STRING | `ComfyUI` | ファイル名の先頭に付く固定文字列（`%`を含めば日時書式として展開） |
| `filename_keys` | STRING | `sampler_name, cfg, steps, %F %H-%M-%S` | ファイル名に追加するキー（カンマ区切り、書いた順） |
| `foldername_prefix` | STRING | 空 | サブフォルダの先頭に付く固定文字列 |
| `foldername_keys` | STRING | `ckpt_name` | サブフォルダ名に使うキー（`filename_keys`と同じ規則） |
| `delimiter` | STRING | `-` | 区切り文字（先頭の1文字だけ使う） |
| `counter_digits` | INT 0〜8 | 4 | 連番の桁数。0で連番なし。既存の`.jxl`の最大番号の次から続く |
| `counter_position` | last / first | last | `name-0001.jxl` か `0001-name.jxl` か |
| `named_keys` | BOOLEAN | False | 値の前にキー名を付ける（`seed=123-cfg=5.0`） |
| `image_preview` | BOOLEAN | True | 保存した画像をノード上に表示する |
| `quality` | INT 1〜100 | 90 | JXLの品質（`lossless`時は無視） |
| `lossless` | BOOLEAN | False | ロスレス保存 |
| `effort` | INT 1〜9 | 7 | エンコードの労力（大きいほど小さく・遅い） |
| `write_xmp` | BOOLEAN | True | XMPを書き込むか |
| `primary_node` | STRING | 空 | 主サンプラーのノードID（例: `3`）。空欄なら自動判定 |
| `positive_text` / `negative_text` | STRING（接続専用・任意） | — | 実際に使われたプロンプト。未接続なら主サンプラーの`positive`/`negative`から自動取得 |
| `xmp_note` | STRING（任意） | 空 | XMPに書き込む自由記述メモ |

出力はありません（保存ノード）。

**キーの書き方**（本家と同じ）

- ウィジェット名（`sampler_name`）、またはノードID付き（`3.seed`）。ノードIDを付けない場合、同名ウィジェットが複数あると最後に見つかった値になる
- `resolution`（`1024x1536`）、日時書式（`%F` / `%Y` / `%H-%M-%S` など）
- `'固定'` / `"固定"` は引用符ごと固定文字列。見つからないキー名もそのまま固定文字列になる
- `ckpt_name` / `lora_name` / `control_net_name` はファイル名だけ、`ckpt_path` / `lora_path` / `control_net_path` はモデルのサブフォルダを返す
- `/` を含めるとサブフォルダになる（例: `ckpt_name, /, cfg` → `v1-5-pruned/8.0`）。`.custom_string` は区切り文字の代わりに`.`でつながる
- `../` も使えるが、**最終的な保存先がComfyUIのoutputフォルダの外になる場合はエラーで止まる**（本家にはないガード）

### つなぎ方

| 入力 | つなぐノード（出力） | 必須 |
|---|---|---|
| `images` | `VAE Decode` の `IMAGE`（アップスケール等をしている場合は最後の画像出力） | ○ |
| `positive_text` | 実際に使ったポジティブプロンプトを出す STRING 出力。下表参照 | 任意 |
| `negative_text` | 実際に使ったネガティブプロンプトを出す STRING 出力 | 任意 |

`positive_text` / `negative_text` につなげる主なノード:

| ノード | 出力 | つなぐ意味 |
|---|---|---|
| `Yoshiaki Wildcard Encode` | `populated_text`（4番目の出力） | ワイルドカード解決後の文。**未接続でも自動取得で同じ値が取れる**ので、つなぐのは確実に記録したいときだけでよい |
| `Yoshiaki Wildcard Processor` | `processed text` | 解決後の文。これを CLIPTextEncode の `text` につないでいる構成では自動取得が `unresolved`（空）になるので、**つないだ方がよい** |
| `Yoshiaki-PromptTranslator` | `combined_prompt` | 翻訳後の英語プロンプト。自動取得では取れない（`unresolved`）ので、**記録したいなら必ずつなぐ** |
| その他の STRING を出すノード（テキスト結合ノード等） | その STRING 出力 | 同上。CLIPTextEncode の `text` 欄がリンクになっている構成ではつなぐ |

```
[Checkpoint Loader] → [Yoshiaki Wildcard Encode] ─(conditioning)→ [KSampler] → [VAE Decode] ─(IMAGE)→ [Yoshiaki Save Image JXL]
                              └─(populated_text)────────────────────────────────────────────────→ positive_text（任意）
[CLIPTextEncode（ネガティブ）] ─(conditioning)→ [KSampler]                                          negative_text は未接続でも自動取得
```

**未接続のときの自動取得**: 保存ノードの `images` から上流へたどって主サンプラーを見つけ、その `positive` / `negative` 入力（サンプラー自身に無い SamplerCustomAdvanced 構成では、上流の CFGGuider 等の入力）から、さらに上流で最初に見つかったテキスト欄を使う。探す順は `populated_text` → `text` → `prompt`（YoshiakiWildcardEncode は `populated_text`、CLIPTextEncode は `text`）。

| 状況 | 記録される値 | `positive_source` / `negative_source` |
|---|---|---|
| 入力がつながっている | 入力の値（バッチ・リストなら画像と同じ番号の要素。足りなければ最後の要素） | `input` |
| 未接続で、テキスト欄に値が書かれている（CLIPTextEncode・YoshiakiWildcardEncode） | 自動取得した値 | `auto` |
| 未接続で、テキスト欄が別ノードの出力につながっている（PromptTranslator → CLIPTextEncode など） | 空文字 | `unresolved` |
| サンプラーが見つからない／テキスト欄が無い（Flux の BasicGuider など） | 空文字 | `none` |

どちらで取得したかは `exiftool -XMP-ycomfy:Parameters xxx.jxl` の `positive_source` / `negative_source` で確認できる。**つないだつもりでも `auto` になっている場合は、キューに入れた時点で接続されていない**（ComfyUIの `/history` で実行時のリンクを確認できる）。

### `named_keys`

`filename_keys` / `foldername_keys` で取り出した値の前にキー名を付ける（本家の機能）。ファイル名だけで値の意味が分かるようにするためのもので、XMPの内容には影響しない。

| `filename_keys` = `seed, cfg, steps` | ファイル名 |
|---|---|
| `named_keys = False`（既定） | `test-705907670157153-5.0-30-0001.jxl` |
| `named_keys = True` | `test-seed=705907670157153-cfg=5.0-steps=30-0001.jxl` |

キー名が付くのは、ワークフロー内から値が見つかったキーだけ。固定文字列（`'abc'`）、日時書式（`%F`）、`resolution` には付かない。

### `primary_node`

XMPに記録する「主seed」「主サンプラー」をノードIDで指定する（本ノードで追加した機能）。空欄なら自動判定。ここで決まるのは次の3つ。

- `ycomfy:Seed` / `seed.value`
- `sampler` 欄（`steps` / `cfg` / `sampler_name` / `scheduler` / `denoise`）
- プロンプトの自動取得元（上記）

**自動判定**: `images` から上流をたどって `seed` / `noise_seed` を持つノードを集め、class_type に Sampler / Noise を含むもののうち保存ノードに最も近いものを主seedにする（同じ距離ならノードIDの小さい方）。主サンプラーは、上流で最初に見つかる class_type に Sampler を含むノード。SamplerCustomAdvanced ＋ RandomNoise の構成でも、seed は RandomNoise、サンプラーは SamplerCustomAdvanced と正しく分かれる。

**指定が必要な例**:
- 2段階生成（Hires fix・アップスケール後の KSampler）: 保存ノードに近い2段目が選ばれる。1段目の seed とプロンプトを記録したいなら1段目のIDを指定する
- 並列のサンプラーが保存ノードから同じ距離にある: IDの小さい方が選ばれるので、意図した方を指定する

ノードIDはノード右上のバッジ（`#5` など）で確認する。バッジが出ていなければ、ComfyUIの設定でノードIDバッジの表示を有効にする。指定したノード自身が seed を持たない場合は、その上流（RandomNoise 等）から探す。存在しないIDを書いた場合はログに出して自動判定に戻る。KSampler が1つだけの普通の構成なら空欄のままでよい。

**XMPに書き込む内容**: `dc:description`（ポジティブプロンプト）、`xmp:CreatorTool`、`xmp:CreateDate`、`ycomfy:SchemaVersion` / `Seed` / `PositivePrompt` / `NegativePrompt` / `Note`、そして正となるデータの `ycomfy:Parameters`（JSON。seedとその候補、サンプラー設定、モデル一覧、全ノードのウィジェット値、バッチ内の位置など）。seedは2^53を超えても精度が落ちないよう10進数の文字列で入れています。XMPは非圧縮の `xml ` ボックスに入るので、exiftool等でそのまま読めます（`exiftool -XMP:all -G1 xxx.jxl`）。

**注意点**:
- `pillow-jxl-plugin` が必要（`requirements.txt`に記載）。未インストールの場合はこのノードだけが無効になり、ログにエラーが出る（他のノードは動く）
- プレビューは `.jxl` をそのままブラウザに表示させるため、JPEG XLに対応していないブラウザ（Chrome / Firefoxの既定設定など）では表示されない
- 本家にあった `output_ext`・`save_metadata`（EXIFへのprompt/workflow埋め込み）・`save_job_data`（jobs.json）などは削除している
- ワークフローを埋め込まないため、`.jxl` をComfyUIへドラッグ＆ドロップしてもワークフローは復元されない

---

## Yoshiaki Load Image JXL

標準の `Load Image` と同じ使い勝手で **.jxl / .png / .jpg / .jpeg** を読み込むノード。JXLの場合は、`Yoshiaki Save Image JXL` がXMPに書き込んだ再生成用の情報を、**実行しなくても**ファイルを選んだ時点でノード上に表示します。PNG/JPGは**画像として読み込むだけ**で、プロンプト等のメタデータは読みません。詳細仕様は [docs/yoshiaki/JXL_Load_Node_指示書.md](docs/yoshiaki/JXL_Load_Node_指示書.md)。

| 入力 | 内容 |
|---|---|
| `image` | ComfyUIの `input` フォルダ内の .jxl / .png / .jpg / .jpeg（拡張子の大文字小文字は区別しない。サブフォルダも含む。値は `chara_a/0001.jxl` のような相対パス） |

| 出力 | 内容 |
|---|---|
| `IMAGE` / `MASK` | 画像とマスク（標準 Load Image と同じ規則。EXIFの回転情報を反映し、透過PNG（パレット形式含む）は透過からMASKを作る。アルファなしのときMASKは64×64の全0） |
| `positive_text` / `negative_text` | プロンプト（無ければ空文字。PNG/JPGでは常に空文字） |
| `seed` / `steps` / `cfg` | 主seed・`sampler.steps`・`sampler.cfg`（無ければ 0 / 0 / 0.0。PNG/JPGでは常にこの値） |
| `note` | 保存時の `xmp_note` |
| `parameters_json` | `ycomfy:Parameters` の文字列そのまま（全ノードの値を含む）。`note` とともにPNG/JPGでは空文字 |

ノード上には「画像をアップロード」ボタン（.jxl / .png / .jpg / .jpeg を選べる）、プレビュー、ポジティブ／ネガティブ／概要（seed・サンプラー・サイズ・モデル・作成日時など）の読み取り専用欄が出ます。PNG/JPGを選んだときの概要欄は「PNG/JPG: メタデータ読み込み非対応（画像のみ）」になります。

### つなぎ方（再生成）

- `seed` → KSampler の `seed`（2^53を超えるseedもそのまま一致する）
- `positive_text` / `negative_text` → `CLIPTextEncode` の `text`（ウィジェットを入力に変換して接続）
- `sampler_name` / `scheduler` はKSamplerのコンボと型が合わないため出力ソケットにしていない。概要欄か `parameters_json` で確認する

**注意点**:
- プレビューはサーバー側でWebPに変換して返すため、ブラウザのJPEG XL対応は不要（PNG/JPGも同じ方式で表示する）
- PNGのワークフロー・プロンプト（tEXt）やJPGのEXIF等は読まない。PNG/JPGのテキスト・数値の出力は常に空文字／0
- ノード名は `Yoshiaki Load Image JXL` のまま（保存済みワークフローの互換のため）。`pillow-jxl-plugin` が無い環境ではPNG/JPGだけ使う場合もノード自体が無効になる
- 表示用の欄は `widgets_values` に保存されない（保存済みワークフローの `image` の位置はずれない）
- メタデータが無い・壊れている場合もエラーにはならず、「XMPメタデータなし」（`Parameters` が無いときは「簡易メタデータ（Parametersなし）」）と表示して既定値を出力する
- pillow-jxl-plugin 1.3.8 の制約: アニメーションJXLは1フレーム目だけ、16bitのRGBは8bitに丸められて読み込まれる（16bitグレースケールは16bitのまま読める）
- outputフォルダから直接は読めない。inputフォルダへコピーするか、アップロードボタンを使う

---

## Yoshiaki-ResolutionLatent

標準の「Resolution Selector」＋「Empty Latent Image」を1つにしたノード。モデルを選ぶとアスペクト比の選択肢・倍数・メガピクセルがそのモデル向けに切り替わり、ノード下部に計算結果（幅×高さ・MP・潜在画像の形状）がその場で表示されます。詳細仕様は [docs/yoshiaki/ResolutionLatent_Node_指示書.md](docs/yoshiaki/ResolutionLatent_Node_指示書.md)。

| 入力 | 内容 |
|---|---|
| VAE（任意） | 接続すると潜在画像のチャンネル数・縮小率をVAEから決める |
| モデル | プリセットファイルのモデル名 |
| アスペクト比 | 選択モデルのリスト＋「カスタム」 |
| カスタム比率 | 「カスタム」選択時のみ使用（`2.39:1` / `1.85` / `1152x896` など） |
| 向き | 横長／縦長（長辺を幅にするか高さにするか。固定解像度にも適用） |
| メガピクセル | 1.0MP = 1024×1024。固定解像度のときは無視 |
| 倍数 | 幅・高さの丸め単位。モデルに必要な倍数に満たなければ切り上げる |
| バッチサイズ | 潜在画像の枚数 |

| 出力 | 内容 |
|---|---|
| 潜在画像 | 全ゼロの LATENT（KSampler等へ） |
| 幅 / 高さ | ピクセル単位のINT |

### プリセットファイル

ルート直下の `yoshiaki-resolution-latent.toml`（git管理外）。同梱のひな型には 汎用・Anima・Krea2・MOSS-Image・Illustrious のプリセットが入っています（各モデルの推奨解像度の出典はひな型のコメント参照）。無ければ初回起動時に `yoshiaki-resolution-latent.toml.example` からコピーされます。テーブル1つが1モデルで、書いた順がモデル欄の順になります。編集後はComfyUIの再起動が必要です。

```toml
[Anima]
latent_channels = 16      # VAE未接続時のチャンネル数
downscale = 8             # VAE未接続時の縮小率
multiple = 16             # モデル選択時に「倍数」へ入れる値（必要な最小倍数も兼ねる）
default_mp = 1.0          # モデル選択時に「メガピクセル」へ入れる値
mp_range = [0.25, 2.25]   # 推奨範囲（外れたら警告のみ。任意）
aspect_ratios = ["1:1 Square", "4:3", "16:9 Widescreen", "1152x896"]
```

`aspect_ratios` には横長と正方形だけを書きます（縦長は「向き」欄で作る）。半角スペース以降は自由なラベルです。`generic = true` のモデルは汎用扱いで、標準 Empty Latent Image と同じ 4ch・1/8 の潜在画像を出し、チャンネル数などはComfyUI本体の自動補正に任せます。

**注意点**:
- プリセットから消したモデル名・アスペクト比で保存したワークフローも、警告付きで実行できる（モデルは「汎用」扱い）
- ワークフローを開き直しても、倍数・メガピクセル・アスペクト比は保存時のまま（モデルを手で切り替えたときだけ自動入力される）
- 比率を `16x9` と書くと固定解像度（16×9px）と解釈されてエラーになる。比率は `16:9` のように `:` で書く
- ライブ表示の潜在形状はプリセット値。VAEを接続した場合の実際の形状は実行後に表示される

---

## Yoshiaki Inspyrenet Rembg

InSPyReNet で背景を除去するノード。ComfyUI-Inspyrenet-Rembg の通常版とAdvancedを1つにまとめ、依存パッケージを `pymatting` だけに減らしたものです。詳細仕様は [docs/yoshiaki/InspyrenetRembg_Node_指示書.md](docs/yoshiaki/InspyrenetRembg_Node_指示書.md)。

| 入力 | 型 | 内容 |
|---|---|---|
| `image` | IMAGE | 対象の画像（バッチ可。RGBAのアルファは無視する） |
| `use_threshold` | BOOLEAN | 既定OFF。OFF＝なめらかな縁＋前景色の補正（元の通常版）、ON＝しきい値で白黒はっきり分ける（元のAdvanced） |
| `threshold` | FLOAT | 既定`0.5`。`use_threshold` がONのときだけ使う |

| 出力 | 内容 |
|---|---|
| IMAGE | RGBA（4チャンネル）の透過画像。`Yoshiaki Save Image JXL` 等につなぐ |
| MASK | アルファと同じ値（被写体が1） |

### 重みの置き場所

`ckpt_base.pth`（約367MB）を次の順に探します。どこにも無ければ、初回実行時に1の先頭のフォルダへ自動でダウンロードします。

1. `extra_model_paths.yaml` で `inspyrenet` に指定したフォルダ、次に `ComfyUI/models/inspyrenet/`
2. 元ノードが保存した `~/.transparent-background/`

コンテナで使う場合、作り直しても重みが残るように、`extra_model_paths.yaml` の `/models` を指している項目に次の1行を足してください（編集後はComfyUIの再起動が必要）。

```yaml
    inspyrenet: inspyrenet
```

**注意点**:
- 元ノードとは名前が違うため、既存ワークフローの `InspyrenetRembg` / `InspyrenetRembgAdvanced` は手で差し替える
- 元ノードの `torchscript_jit` は無い

---

## インストール

このリポジトリをComfyUIの `custom_nodes` フォルダ内にクローン（またはシンボリックリンク）し、以下を実行してください。

```bash
pip install -r requirements.txt
```

依存パッケージは `pyyaml`, `numpy`, `Pillow`, `onnxruntime`, `tqdm`, `pillow-jxl-plugin`, `pymatting` です。`pillow-jxl-plugin`（`Yoshiaki Save Image JXL` / `Yoshiaki Load Image JXL`が使用）はComfyUI本体には含まれないため、通常は追加インストールが必要です（Windows / Linux ともにビルド済みwheelあり）。`pyyaml`/`numpy`/`Pillow`はComfyUI本体が通常インストール済みですが、`onnxruntime`（`Yoshiaki WD14 Tagger`が使用）と`tqdm`（モデルダウンロードの進捗表示用）は追加インストールが必要な場合があります。`pymatting` は `Yoshiaki Inspyrenet Rembg` が使用します（無い場合はこのノードだけ登録されません）。`YoshiakiLLMCaptionGenerator` はLLMサーバー（Lemonade Server / llama-server）との通信に標準ライブラリの`urllib`/`http.client`のみを使っており、追加のSDK等は不要です。

---

## ライセンス

`YoshiakiWildcardProcessor` / `YoshiakiWildcardEncode` は [ComfyUI-Impact-Pack](https://github.com/ltdrdata/ComfyUI-Impact-Pack)（GPLv3）からのコードを含みます。`YoshiakiLLMCaptionGenerator` は自作の [ComfyUI-LLM-Tagger](https://github.com/Yoshiaki21/ComfyUI-LLM-Tagger) からの移植です。`YoshiakiLoRACaptionLoad` / `YoshiakiLoRACaptionSave` は [LarryJane491/Image-Captioning-in-ComfyUI](https://github.com/LarryJane491/Image-Captioning-in-ComfyUI) を自分がフォークしたものからの移植です（本家・フォークともにOSSライセンスの明記なし）。`YoshiakiInspyrenetRembg` は [plemeri/transparent-background](https://github.com/plemeri/transparent-background) と [john-mnz/ComfyUI-Inspyrenet-Rembg](https://github.com/john-mnz/ComfyUI-Inspyrenet-Rembg)（どちらもMITライセンス、`modules/yoshiaki_inspyrenet/` にLICENSEを同梱）からのコードを含みます。`YoshiakiWD14Tagger` は [pythongosssss/ComfyUI-WD14-Tagger](https://github.com/pythongosssss/ComfyUI-WD14-Tagger)（MITライセンス）を自分がフォークしたものからの移植です。`YoshiakiSaveImageJXL` のファイル名・フォルダ処理は [audioscavenger/save-image-extended-comfyui](https://github.com/audioscavenger/save-image-extended-comfyui)（GPL-3.0）からの移植です。個人利用のみで配布予定はありません。
