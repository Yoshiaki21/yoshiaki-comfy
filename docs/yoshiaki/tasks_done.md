# 完了タスク記録

## 記録フォーマット
完了タスクは以下の形式で追記すること。


```
---

## タスク[番号]: [タイトル]

- **完了日**: YYYY-MM-DD
- **動作確認**: ✅済み / ⬜未確認
- **新規ファイル**:
  - `パス/ファイル名` : 用途
- **修正ファイル**:
  - `パス/ファイル名` : 変更内容を一言で
- **変更内容**:
  - 箇条書きで何をしたか
- **備考**: ハマった点・注意事項（なければ省略）
```

<!-- 以下に完了タスクを追記 -->

---

## タスク: YoshiakiInspyrenetRembg（InSPyReNetによる背景除去）を追加する

- **完了日**: 2026-12-30
- **動作確認**: ✅済み（2026-12-30 ユーザーが実機確認）
- **新規ファイル**:
  - `modules/yoshiaki_inspyrenet/` : ノード本体と推論コード（指示書の参照コードを無変更で配置。LICENSE 2ファイルを含む）
  - `docs/yoshiaki/InspyrenetRembg_Node_指示書.md` : 指示書
- **修正ファイル**:
  - `__init__.py` : ノード登録を追加（失敗してもこのノードだけ無効になる）
  - `requirements.txt` : `pymatting`を追加
  - `CLAUDE.md` / `README.md` : 説明を追記
- **変更内容**:
  - ComfyUI-Inspyrenet-Rembg が`albumentations`系の衝突で読み込めなくなったため、推論コードだけを取り込んで1ノードに作り直した
- **備考**:
  - `comfyui-igpu`コンテナ（ComfyUI 0.50.0、Radeon 8060S、`--highvram`）で確認したこと: `verify.py`の差がsoft・hardとも0、バッチと単体の結果が一致、RGBA入力、重みの自動ダウンロード、再起動後の読み込みと既存ノードの欠けなし、SDXL生成→背景除去→JXL保存を3回連続で実行してエラーなし（重みの読み込みは1回だけ）、`/free`でモデルを退避した後の再実行、保存したJXLがRGBAで透過を保持
  - `extra_model_paths.yaml`は変更していないため、重みは`/app/models/inspyrenet/`に入っている
  - 比較用の`verify/`と`modules/inspyrenet_reference.zip`はリポジトリに入れない

---

## タスク: YoshiakiLLMCaptionGeneratorに固定文言（タグ・自然文の前後）の追加欄を付ける

- **完了日**: 2026-12-29
- **動作確認**: ✅済み（2026-12-29 ユーザーが実機確認）
- **修正ファイル**:
  - `modules/yoshiaki_llm/llm_caption_node.py` : `prefix_tags`/`suffix_tags`/`prefix_text`/`suffix_text`と`FixedParts`を追加
  - `CLAUDE.md` / `README.md` : 説明を追記
- **変更内容**:
  - 低画質画像の学習用に、`low quality, lowres, 3d, screencap`等を全画像のキャプションへ固定で付けられるようにした。LLMには送らず応答の整形後につなぐ
  - `both`ではトリガーワードを先頭に保つ（学習時の`keep_tokens`のため）。`suffix_tags`は全文の最後ではなくタグ列の最後に付ける
  - LLM側の重複タグは削除、失敗した画像は空文字のまま、モードに合わない欄は無視してログに出す
- **備考**: 4欄とも空なら変更前のコードと出力が一致することを3モードで確認

---

## タスク: LLMノードの接続先を`llama_*`に改名し、名前付きサーバー一覧から選べるようにする

- **完了日**: 2026-12-10
- **動作確認**: ✅済み（2026-12-10 ユーザーが実機確認）
- **新規ファイル**:
  - `yoshiaki-llm-servers.txt.example` : 名前付きサーバー一覧の雛形（`host:port 名前`の書式説明）
- **修正ファイル**:
  - `modules/yoshiaki_llm/llm_common.py` : 改名、`parse_named_servers`/`read_named_servers`/`server_choices`/`resolve_server`を追加
  - `modules/yoshiaki_llm/llm_caption_node.py` / `llm_prompt_translator_node.py` : 改名、`llama_server`コンボ追加、`VALIDATE_INPUTS`に`llama_server`追加、実行時の名前解決
  - `modules/yoshiaki_llm/server.py` : 改名、`GET /yoshiaki/llm/servers`ルート追加
  - `js/yoshiaki-llm.js` : 改名、`llama_server`選択時にhost/portを埋めてグレーアウト、「Refresh Models」でサーバー一覧も再読込
  - `.gitignore` : `/yoshiaki-llm-servers.txt`を追加
  - `CLAUDE.md` / `README.md` : 両ノードの説明を更新
- **変更内容**:
  - `lemonade_host`/`lemonade_port`/`lemonade_api_key` → `llama_host`/`llama_port`/`llama_api_key`。`DEFAULT_LEMONADE_*`→`DEFAULT_LLAMA_*`、`build_lemonade_base_url`→`build_base_url`、取得失敗時の表示を`(llama-server unavailable - check host/port)`に。Lemonade の自動判別コードは残した
  - `yoshiaki-llm-servers.txt`に`192.168.85.54:8080 8060S`のように書くと、`llama_server`コンボに名前が出る。`(manual)`なら従来どおり手入力の値を使う
  - 実行時はファイルを読み直して名前から接続先を引く。名前が無ければ警告して`llama_host`/`llama_port`の値で続行
- **備考**:
  - ウィジェットが1つ増え、名前も変わるため、保存済みワークフローは開き直して接続先を確認・保存し直すこと。API形式のワークフローは入力名の書き換えが必要

---

## タスク: YoshiakiWildcardEncode / Processor で、他ノードから接続した wildcard_text も展開する

- **完了日**: 2026-11-30
- **動作確認**: ✅済み（2026-11-30 ユーザーが実機確認）
- **新規ファイル**: なし
- **修正ファイル**:
  - `modules/yoshiaki_wildcard/server.py` : `wildcard_text`がリンクのときはonpromptフックでの展開をスキップ
  - `modules/yoshiaki_wildcard/nodes.py` : `mode == populate`のまま実行時に届いたら`wildcard_text`を展開元にする。hidden入力`unique_id`追加、DESCRIPTIONのTIP更新
  - `CLAUDE.md` : 本ノードの説明に実行時展開を追記
- **変更内容**:
  - 症状: `Yoshiaki-PromptTranslator`の`combined_prompt`を`wildcard_text`に接続すると、ワイルドカードが展開されず、`populated_text`に残っていた前回の値がそのまま使われていた
  - 原因: `populate`の展開はキュー投入前のonpromptフックでしか行われない。リンクされた`wildcard_text`はprompt JSON上`[node_id, slot]`で、`wildcards.process()`が例外を出し（`onprompt`が握りつぶしてログのみ）、`populated_text`が更新されなかった。そもそもキュー投入時点ではLLMは未実行なので、フックで展開するのは不可能
  - 対応: フックは展開に成功すると`mode`を`reproduce`に書き換えるため、実行時に`mode == populate`のまま届いた場合は「フックで展開できなかった」と判定し、実行時の`wildcard_text`を`process()`／`process_with_loras()`で展開する。結果は既存の`yoshiaki-node-feedback`で`populated_text`欄に表示（JS変更なし）
  - リンクの`wildcard_text`はフックで明示的にスキップし、例外ログが出ないようにした
- **備考**:
  - 手入力（非リンク）の`wildcard_text`の挙動は従来どおり（フックで展開→`reproduce`）
  - seedがリンクでフックが解決できなかった場合も実行時展開になる（従来は古い`populated_text`を使っていた）
  - `YoshiakiSaveImageJXL`のプロンプト自動取得はキュー投入時点のprompt JSONの`populated_text`を読むため、このフローでは古い値が記録される。WildcardEncodeの`populated_text`出力をSave JXLの`positive_text`へ接続すれば正しい値が入る

---

## タスク: YoshiakiLoadImageJXL で PNG/JPG も読み込めるようにする

- **完了日**: 2026-11-28
- **動作確認**: ⬜未確認（torch・pillow_jxlをスタブにした単体確認のみ。実機ComfyUIでの確認はユーザー側で実施予定）
- **新規ファイル**: なし
- **修正ファイル**:
  - `modules/yoshiaki_load_jxl/files.py` : `IMAGE_EXTS`・`is_supported()`・`is_jxl()`を追加、`list_jxl_files()`を`list_image_files()`に改名
  - `modules/yoshiaki_load_jxl/load_jxl.py` : 一覧・`VALIDATE_INPUTS`をPNG/JPG対応に、`prepare_frame()`（EXIF回転・パレット透過）を追加、`read_info()`はJXL以外でXMPを読まない
  - `modules/yoshiaki_load_jxl/server.py` : 拡張子チェック・一覧をPNG/JPG対応に、プレビューにも`prepare_frame()`を適用
  - `js/yoshiaki-load-jxl.js` : アップロードの`accept`・拡張子チェック・ボタン名（「画像をアップロード」）、PNG/JPG選択時の概要表示
  - `CLAUDE.md`、`docs/yoshiaki/JXL_Load_Node_指示書.md`、`README.md` : PNG/JPG対応を追記（READMEは`Yoshiaki Load Image JXL`の節と一覧表を変更後の仕様に書き換え）
- **変更内容**:
  - `.png`/`.jpg`/`.jpeg`を一覧に出し、画像（IMAGE/MASK）として読み込む。プロンプト等のメタデータは読まない（ユーザー要望）。テキスト・数値の出力は空文字／0
  - 標準`LoadImage`に合わせ、EXIFの回転情報を適用し、パレット＋`transparency`のPNGは透過をMASKにした（JXLにも同じ処理が通るが無害）
  - `class_type`・表示名・ウィジェット名・サーバールート名は変えていないので、保存済みワークフローはそのまま開ける
- **備考**:
  - スタブ環境で確認した内容: 一覧に`.png`/`.PNG`/`.jpg`が出て`.txt`は出ない、EXIF Orientation=6のJPG（30×10）が10×30→縦長に回転される、パレット透過PNG・RGBA PNGでMASKが作られる、PNGの`read_info`は`status: none`で警告なし
  - JXLの読み込み・XMP処理のコードは変更していない（`is_jxl()`の分岐を足しただけ）

---

## タスク: YoshiakiWildcardEncode のトリガーワード欄を1行にする

- **完了日**: 2026-11-23
- **動作確認**: ✅済み（2026-11-23 ユーザーが実機確認。欄が「LoRA Add」と同じ高さの1行で表示されることを確認）
- **新規ファイル**: なし
- **修正ファイル**:
  - `js/yoshiaki-lora-info.js` : トリガーワード欄を標準の複数行STRINGから、1行の読み取り専用`<input>`を置いた自前のDOMウィジェットに変更
  - `CLAUDE.md` : LoRA Info項のトリガーワード表示の記述を更新
- **変更内容**:
  - 標準の複数行STRINGウィジェットはフロントエンド側で最小の高さが決まっていて、ノードを縦に広げると一緒に伸びるため、`rows`を1にしても1行の高さにならなかった
  - `node.addDOMWidget("lora_trigger_words", ...)`に`getMinHeight`/`getMaxHeight`を同じ値で指定して1行の高さに固定。ノードを縦に広げた分は`wildcard_text`に回る
  - 最初は高さを24にしたが、実機では欄がほぼ潰れて表示された。フロントエンド（1.59.6）はDOMウィジェットを上下左右`margin`（既定10px）ずつ内側に縮めて置くため、24pxから中身が4pxしか残っていなかった。`margin: 4`にし、高さを「`LiteGraph.NODE_WIDGET_HEIGHT`＋margin×2」にして「LoRA Add」ボタンと同じ高さにした。左右はラッパーdivのpaddingでボタンの位置（ノード端から15px）に揃えた
  - はみ出す長いトリガーワードは、マウスを乗せると`title`で全文が出る。選択してコピーは従来どおり可能
  - `serialize = false`は従来どおりで、保存済みワークフローの位置ずれは起きない。使わなくなった`ComfyWidgets`のimportを削除

---

## タスク: Yoshiaki-ResolutionLatent に Illustrious 用プリセットを追加

- **完了日**: 2026-11-23
- **動作確認**: ✅済み（2026-11-23 ユーザーが実機確認。事前にプリセットが警告なしで読み込まれ、モデル欄の末尾に出ること、1.0MP・2.25MPでの各サイズの計算結果を確認済み）
- **新規ファイル**: なし
- **修正ファイル**:
  - `yoshiaki-resolution-latent.toml.example` : `[Illustrious]`を末尾に追加し、出典をコメントで追記
  - `CLAUDE.md` : 本ノードの項にIllustriousプリセットの根拠を追記
  - `README.md` : プリセットの説明に対象モデルを追記
- **変更内容**:
  - Illustrious XLはSDXL系のため、ComfyUIの`latent_formats.SDXL`（基底クラスと同じ4ch・1/8）を確認して`latent_channels = 4`・`downscale = 8`
  - `mp_range = [0.25, 2.25]`: 上限は公式モデルカード（OnomaAIResearch/Illustrious-XL-v1.0）のネイティブ解像度1536×1536。下限は公式記載が無いため、コミュニティガイドの「512x512〜1536x1536」に合わせた
  - `default_mp = 1.0`: v0.1系の派生モデル（WAI等）は1MP前後で使うのが基本のため
  - アスペクト比: 1:1・5:4・4:3・3:2・16:9・21:9に加え、SDXL標準バケットの固定解像度`1152x896`・`1216x832`・`1344x768`・`1536x640`（ラベル`SDXL`）
- **備考**:
  - 生成済みの`yoshiaki-resolution-latent.toml`はexampleと同一（未編集）だったため、exampleで上書きした
  - 公式のv2.0以降のモデルカードには解像度の記載が見つからなかった

---

## タスク: Yoshiaki-ResolutionLatent のプリセットを各モデルの公式推奨解像度に合わせて調整

- **完了日**: 2026-11-23
- **動作確認**: ✅済み（プリセットを警告なしで読み込めること、各モデル・各MPでの計算サイズ、MOSS-Imageの公式Gradio `fit_size`と画素数5種×比率8種の40通りで同じサイズになることを確認）
- **新規ファイル**: なし
- **修正ファイル**:
  - `yoshiaki-resolution-latent.toml.example` : MOSS-Imageの`mp_range`・アスペクト比を追加・変更し、出典をコメントで追記
  - `CLAUDE.md` : 本ノードの項に推奨解像度の根拠を追記
- **変更内容**:
  - Anima: 公式モデルカード「Works at resolutions between 512^2 and 1536^2 pixels」→ `mp_range = [0.25, 2.25]`（指示書の値が既に一致していたので変更なし）
  - Krea2: ComfyUI公式ドキュメント「1K to 2K」、公式モデルカード（Krea-2-Turbo）の例は1024x1024/2048x2048 → `mp_range = [1.0, 4.0]`（変更なし）
  - MOSS-Image: 公式USERGUIDE「1M, 1.5M, 2M total pixels推奨、0.25M〜4Mまで外挿可、16の倍数」→ `mp_range = [1.0, 2.0]`を追加。アスペクト比を公式Gradioプリセット（`gradio_presets.py`の`RATIOS`）の横長・正方形に合わせ、`2:1`・`3:1`・`4:1`・`8:1`を追加
  - Anima・Krea2には公式の解像度・アスペクト比リストが無いため、アスペクト比は指示書の初期値のまま
- **備考**:
  - 生成済みの`yoshiaki-resolution-latent.toml`は前タスクのテストで作られたばかりで未編集（exampleと同一）だったため、exampleで上書きした
  - Hugging Faceの`krea/Krea-2`・`OpenMOSS*/MOSS-Image`はゲート付きで読めず、Krea-2-TurboのカードとGitHubの`OpenMOSS/MOSS-Image`（README・USERGUIDE.md・gradio_presets.py）を参照した

---

## タスク: Yoshiaki-ResolutionLatent（解像度＋空潜在画像 一体化ノード）の新規作成

- **完了日**: 2026-11-23
- **動作確認**: ✅済み（2026-11-23 ユーザーが実機確認。ComfyUI 0.46.2 / frontend 1.59.6。事前に`calc.py`の単体テスト21件と、同じケースをJS版`compute()`でQuickJS実行して一致を確認済み。ComfyUIコンテナ内のPythonで`generate()`を直接呼び、各モデル・VAEあり/なし・未知モデル名・エラー入力の挙動と、`fix_empty_latent_channels`後の形状が標準Empty Latentと一致することを確認済み）
- **新規ファイル**:
  - `modules/yoshiaki_resolution_latent/__init__.py` : パッケージ
  - `modules/yoshiaki_resolution_latent/calc.py` : 比率解析・サイズ計算（ComfyUI非依存）
  - `modules/yoshiaki_resolution_latent/presets.py` : TOML読み込み・検証・exampleからの自動生成
  - `modules/yoshiaki_resolution_latent/nodes.py` : `YoshiakiResolutionLatent`ノード
  - `modules/yoshiaki_resolution_latent/server.py` : `GET /yoshiaki/resolution_latent/presets`
  - `modules/yoshiaki_resolution_latent/tests/test_calc.py` / `cases.json` / `pytest.ini` : 単体テスト（cases.jsonはJS版と共有）
  - `js/yoshiaki-resolution-latent.js` : アスペクト比リスト切替・倍数/MP自動入力・ライブ表示・実行結果表示
  - `js/yoshiaki-resolution-latent-calc.js` : `calc.py`のJS版（exportのみ、拡張登録なし）
  - `yoshiaki-resolution-latent.toml.example` : 配布用の初期プリセット
  - `docs/yoshiaki/ResolutionLatent_Node_指示書.md` : 仕様書（リポジトリ直下の「解像度＋空潜在画像 一体化ノード 実装指示書.md」を移動）
- **修正ファイル**:
  - `__init__.py` : 本ノードのMAPPINGSとserverを`try`付きで登録
  - `.gitignore` : `/yoshiaki-resolution-latent.toml`を追加
  - `CLAUDE.md` : 「含まれるカスタムノード」に本ノードの項を追加
  - `README.md` : ノード一覧と本ノードの節を追加
- **変更内容**:
  - 指示書7章の実装前確認5点をComfyUI 0.46.2のソースで確認: Anima・Krea2は`Wan21`（16ch・1/8）、MOSS-Imageは`Flux2`（128ch・1/16）で、指示書の仮の値がそのまま正しかった。`fix_empty_latent_channels`が次元追加まで行うので4次元出力で足りる。EmptyLatentImageの戻り値は`samples`＋`downscale_ratio_spacial`。VAEは`latent_channels`・`spacial_compression_encode()`・`latent_dim`。`VALIDATE_INPUTS`に宣言した入力はCOMBOチェックから外れる
  - 指示書に無かった判断: 汎用プリセットではVAEとの食い違い警告を出さない。`mp_range`の判定は、比率入力では入力したMP、固定解像度では実際のMPで行う（比率入力で実際のMPを使うと、16:9・1.00MP＝0.996MPがKrea2の下限1.0を割って誤警告になるため）
  - 単体テストは指示書の10件＋追加8件（ラベル付き・小数比率・`×`区切り・0比率・不正区切り・16MP・最大解像度超え・mp_range外）。期待値はすべて指示書どおり
- **備考**:
  - 開発機にnode/pytestが無いため、テストは`uvx pytest`、JS版は`uv run --with quickjs`で実行した
  - `.gitignore`と`CLAUDE.md`・`tasks_done.md`はCRLF。Pythonのテキストモードで書き戻すとLFに変わって全行差分になるので注意

---

## タスク: Yoshiaki-LLMCaptionGenerator / PromptTranslator で top_p と temperature=0 を送らないように変更

- **完了日**: 2026-11-22
- **動作確認**: ⬜未確認（`build_chat_payload()`の戻り値と`next_attempt_params()`のリトライ値をPythonで確認済み。実機での生成は未確認）
- **新規ファイル**: なし
- **修正ファイル**:
  - `modules/yoshiaki_llm/llm_common.py` : `FIXED_TOP_P`を削除し、`build_chat_payload()`から`top_p`を外した。`uses_server_temperature()`/`format_temperature()`を追加し、`temperature`が0以下なら送らない。`shrink_retry_params()`は0のとき温度を上げない
  - `modules/yoshiaki_llm/llm_caption_node.py` : `FIXED_TOP_P`のimportを削除、開始時のサマリ行を`top_p=server`に変更。`temperature`の既定値を0にしtooltip追加、ログの温度表記を`format_temperature()`経由に
  - `modules/yoshiaki_llm/llm_prompt_translator_node.py` : `temperature`の既定値を0にしtooltip追加
  - `CLAUDE.md` : 両ノードの項に追記
- **変更内容**:
  - ユーザーがllama-serverの`presets.ini`で`top_p`を設定しているため、ノード側から送らずサーバー側の値を使わせる。以前は`1.0`固定で常に送っており、presetの値を上書きしていた
  - `temperature`は0なら送らない（既定値0）。0より大きい値を入れたときだけ送るので、presetと違う値を試したいときに使える
  - リトライ（timeout / parse_format）の`temperature +0.2`は、0起点だと2回目以降に0.2/0.4が送られてしまうため、0のときは行わない（`max_tokens`の縮小のみ）
  - ウィジェットの追加・並べ替えは無いため、保存済みワークフローの位置ずれは無し
- **備考**:
  - Lemonade接続時は、送らない場合のLemonade／モデル側の既定値が使われる
  - `temperature=0`（greedy）を明示して送る手段は無くなった。必要なら0.01等で代用
  - 既定値の変更は新規配置ノードのみ。保存済みワークフローに0.3等が入っていれば、それが送られる

---

## タスク: YoshiakiWildcardEncode 選択中LoRAのトリガーワード表示

- **完了日**: 2026-11-21
- **動作確認**: ⬜未確認（Python側のトリガーワード抽出は疑似safetensorsで確認済み。ComfyUI上の表示は未確認）
- **新規ファイル**: なし
- **修正ファイル**:
  - `modules/yoshiaki_lora_info/lora_info.py` : `trigger_words_from_metadata()`と`/yoshiaki/lora_trigger`ルートを追加。`_build_info()`の結果に`triggerWords`/`triggerSource`を追加
  - `js/yoshiaki-lora-info.js` : 「LoRA Add」の下に読み取り専用のトリガーワード欄を追加。「LoRA Info」ダイアログにTrigger Words欄（Copy／Insert）を追加
  - `js/yoshiaki-wildcard.js` : LoRAピッカーで選んだときに`node._yoshiaki_on_lora_selected`を呼ぶ
  - `CLAUDE.md` : LoRA Infoの項に追記
- **変更内容**:
  - `LoRA_Trigger_Node_仕様書.md`は自動挿入の案だったが、ユーザーは「見たいときに見られればよい」ため、表示だけにした（自動挿入・「Add trigger words」トグルは入れない）
  - トリガーワードの取得順: `modelspec.trigger_phrase`（カンマ分割）→`ss_tag_frequency["trigger_words"]`のキー。重複は除き、最初に出た順を保つ。kohyaの通常の`ss_tag_frequency`は対象外
  - 選ぶたびに呼ぶため、ハッシュ計算をしない専用ルートにした（既存の`/yoshiaki/lora_info`はファイル全体のsha256を毎回計算する）
  - 素早く選び直したときに古い応答で上書きしないよう、要求ごとの番号で照合
  - 対象は`YoshiakiWildcardEncode`だけ（`YoshiakiWildcardProcessor`にはLoRAピッカーが無いため、ユーザーと相談して対象外）
- **備考**:
  - 欄は`serialize = false`なので`widgets_values`の位置ずれは無い。以前「LoRA Selected」欄を1行増えるという理由で廃止した経緯があるが、今回はユーザー了承済み

---

## タスク: Yoshiaki-PromptTranslator用 ToriiGateの説明文からキャラ要素を消すプロンプト追加

- **完了日**: 2026-11-14
- **動作確認**: ✅済み（2026-11-14、ComfyUI上の実機でユーザーが確認）
- **新規ファイル**:
  - `modules/yoshiaki_llm/system_prompts_translate/scene_from_toriigate.txt` : ToriiGate-0.5のmin_structured_md形式の英文から、キャラ固有の要素を消して構図・背景などだけを残すプロンプト
- **修正ファイル**:
  - `CLAUDE.md` : Yoshiaki-PromptTranslatorの同梱プロンプトに追記
  - `README.md` : 「同梱のシステムプロンプト」に使い方を追記
- **変更内容**:
  - 画像をToriiGateで読み取った説明文を使い、同じ構図・背景で別キャラの似た画像を作るため（ユーザー要望）
  - `# 1. Thoughts about characters`を削除、キャラ名・作品名は`she`/`the girl`等に置き換え、キャラ名の見出しは`## Character`に変える。ほかの見出し構造は残す
  - 消すのは体の特徴だけ（髪・瞳・肌の色、髪の長さ・髪型、獣耳・角・尻尾・翼、体型・胸の大きさ、タトゥー等）。服装・小物・持ち物・ポーズ・表情・構図・背景・エフェクトは残す（ユーザーと相談して決定）
  - ノードのコード変更なし。ノードは入力をそのままLLMに渡すため、`japanese_prompt`に英文を入れても動く
- **備考**: 応答が短すぎてリトライしたときだけ、ノードが「no markdown」の念押しを付け足すため、その回は見出しが消える可能性がある（普通の応答では起きないので今回はコードを変えていない）

---

## タスク: Yoshiaki-PromptTranslator の翻訳プロンプトを作風別（アニメ／実写）に分ける

- **完了日**: 2026-11-14
- **動作確認**: ✅済み（2026-11-14、実機で「下からのアングル、雨上がりの夜の街、ネオンが水たまりに反射」を両方で翻訳し、どちらも英語の1段落になり、実写版に入力に無いレンズ名・作風の言葉が足されないことをユーザーが確認。撮影用語を含む入力も実写版で正しく翻訳されることをユーザーが確認）
- **新規ファイル**:
  - `modules/yoshiaki_llm/system_prompts_translate/translate_photo.txt` : 実写向けの翻訳プロンプト
- **修正ファイル**:
  - `modules/yoshiaki_llm/system_prompts_translate/translate_anima.txt` → `translate_anime.txt` : 改名し、1行目の役割の説明を「アニメ調の画像生成モデル向け（例: Anima）」に変更
  - `CLAUDE.md` : Yoshiaki-PromptTranslatorの説明を作風別の方針に更新、改名の注意を追記
- **変更内容**:
  - `translate_anima.txt`にはAnima専用のルールが無く、中身は画像生成プロンプト全般向けだったため、モデル別ではなく作風別に分ける方針にした（ユーザーと相談のうえ。モデル固有の調整は問題が出たら行う）
  - アニメ版は役割の説明以外を変えていない（実機確認済みの動作を保つため）
  - 実写版はアニメ版と同じ骨組みで、撮影用語を使ってよいこと、レンズ・カメラ・フィルム名や`photorealistic`等の作風の言葉は入力に無ければ足さないことを加えた
- **備考**: 旧名`translate_anima.txt`を選んで保存したワークフローは選び直しが必要

---

## タスク: Yoshiaki-PromptTranslator の combined_prompt を空行区切りに変更

- **完了日**: 2026-11-14
- **動作確認**: ✅済み（2026-11-14、ComfyUI上の実機でユーザーが確認）
- **修正ファイル**:
  - `modules/yoshiaki_llm/llm_prompt_translator_node.py` : `combine_final_prompt()`の区切りを`", "`から`"\n\n"`に変更
  - `CLAUDE.md` : Yoshiaki-PromptTranslatorの出力の説明に区切りの仕様を追記
- **変更内容**:
  - `combined_prompt`で`fixed_tags`と翻訳結果の間を改行＋空行1つで区切るようにした（ユーザー要望。以前は`fixed_tags`の末尾に翻訳文が`, `でそのまま続いていた）
  - `fixed_tags`の末尾の`,`を取り除く処理をやめ、書かれたまま結合するようにした（ユーザー要望。この処理は区切りが`, `だった頃にカンマの重複を防ぐためのもので、空行区切りでは不要）。前後の空白・改行を落とす処理は残した
  - 翻訳結果の末尾の`,`を取り除く処理と、片方が空のときにもう片方だけを返す挙動は変えていない
  - 単体確認: `combine_final_prompt("masterpiece, best quality,\n\nsaten ruiko ... uniform,", "From a low angle.")` → `"masterpiece, best quality,\n\nsaten ruiko ... uniform,\n\nFrom a low angle."`

---

## タスク: Yoshiaki-PromptTranslator用 Anima向けシステムプロンプト追加

- **完了日**: 2026-11-14
- **動作確認**: ✅済み（2026-11-14、実機で「下からのアングル、雨上がりの夜の街、ネオンが水たまりに反射」が英語の自然文1段落に翻訳されることをユーザーが確認）
- **新規ファイル**:
  - `modules/yoshiaki_llm/system_prompts_translate/translate_anima.txt` : 構図・背景などの日本語をAnima向けの英語自然文プロンプトに翻訳するシステムプロンプト
- **修正ファイル**:
  - `CLAUDE.md` : Yoshiaki-PromptTranslatorの備考を同梱プロンプトの説明に更新
- **変更内容**:
  - これまで`system_prompts_translate/`には`.gitkeep`しか無く、ノードを実行しても`INVALID_PROMPT_FILE`で出力が空になっていた
  - キャラ定義・タグは`fixed_tags`側で別に書く前提で、構図・カメラ・背景・光・雰囲気の日本語を英語の自然文1段落（1〜4文）に翻訳する
  - 人物描写が入力に含まれていればそれも翻訳する（省くかは入力側で判断）。入力に無い物・品質タグ・画風語は足さない。前置き・引用符・Markdown・改行は出させない（ノードのパースはthinking除去とtrimのみのため）
  - ノードのコード変更なし
- **備考**: Krea2版・Qwen-Image-Edit版はAnima版の実機確認後に作成する

---

## タスク: ワイルドカードコンボの挿入もカーソル位置へ変更

- **完了日**: 2026-11-14
- **動作確認**: ✅済み（2026-11-14、ブラウザ上の実機でユーザーが確認）
- **新規ファイル**:
  - `js/yoshiaki-text-insert.js` : カーソル位置への挿入処理（`insert_at_cursor`/`track_caret`）。`registerExtension`はせずexportのみ
- **修正ファイル**:
  - `js/yoshiaki-wildcard.js` : 「Select to add Wildcard」の挿入を末尾追記から`insert_at_cursor(…, ", ")`へ変更。`YoshiakiWildcardProcessor`/`YoshiakiWildcardEncode`両方で`track_caret`を呼ぶ
  - `js/yoshiaki-lora-info.js` : 直前のタスクで書いた挿入処理を共通ファイルへ移動（挙動は同じ、区切りなし）
  - `CLAUDE.md` : YoshiakiWildcardProcessor節に挿入位置の説明を追記
- **変更内容**:
  - 区切りの`, `は必要な側にだけ付ける。例: `aaa|`→`aaa, X`、`aaa, |bbb`→`aaa, X, bbb`、`|bbb`→`X, bbb`、`aaa\n|`→`aaa\nX`（改行直後・先頭・既存の`,`の直後には前置しない。末尾・改行直前・`,`の直前には後置しない）
  - 「一度もフォーカスしていない」の判定はノードではなくtextarea要素に持たせた（Processorには`yoshiaki-lora-info.js`の処理が走らないため）
- **備考**:
  - この環境にはnode等のJSランタイムが無く、JSの構文チェックは未実施（実機での動作確認で問題なし）

---

## タスク: YoshiakiWildcardEncodeの「LoRA Add」をカーソル位置へ挿入するよう変更

- **完了日**: 2026-11-14
- **動作確認**: ✅済み（2026-11-14、ブラウザ上の実機でユーザーが確認）
- **修正ファイル**:
  - `js/yoshiaki-lora-info.js` : 「LoRA Add」の挿入先を末尾からカーソル位置へ変更
  - `CLAUDE.md` : LoRA Info節の「LoRA Add」の説明を更新
- **変更内容**:
  - 従来は`wildcard_text`の末尾に`<lora:名前>`を追記していたが、テキストエリアのカーソル位置に挿入するようにした（範囲選択中はその部分を置き換える）
  - ボタンを押すとテキストエリアはフォーカスを失うが、`selectionStart`/`selectionEnd`はblur後も保持されるのでそのまま利用する
  - 挿入後は`setSelectionRange`でカーソルを挿入文字列の直後へ移す（`value`の代入でカーソルが末尾へ飛ぶため）。連続で押すと順に並ぶ
  - テキストエリアに一度もフォーカスしていない場合、または`inputEl`が無い場合は従来どおり末尾へ追記する（未フォーカス時の`selectionStart`は0になり得て先頭挿入になるのを防ぐため）
  - ウィジェットの追加・並び替えは無いため、保存済みワークフローの位置ずれは発生しない。ワイルドカードコンボの挿入（`, `区切りで末尾追記）は変更していない

---

## タスク: YoshiakiLoadImageJXL（JPEG XL読み込み＋XMPパラメータ表示）ノードの新規作成

- **完了日**: 2026-11-03
- **動作確認**: ✅一部済み（podmanコンテナ`comfyui-igpu`で単体テスト155項目合格、実機ComfyUIでルート・実行を確認。**ブラウザ上のJS（プレビュー・表示欄・アップロードボタン）は未確認**、Windows版も未確認）
- **新規ファイル**:
  - `modules/yoshiaki_load_jxl/__init__.py` : パッケージ
  - `modules/yoshiaki_load_jxl/jxl_boxes.py` : ISOBMFFボックス走査によるXMP取り出し（指示書4.1）
  - `modules/yoshiaki_load_jxl/xmp_read.py` : XMP解析と正規化（4.2〜4.4）。ComfyUI非依存
  - `modules/yoshiaki_load_jxl/files.py` : .jxl一覧（2.1）とinputフォルダ外を拒否するパス解決（ノードとルートで共通）
  - `modules/yoshiaki_load_jxl/load_jxl.py` : ノード本体（`NODE_VERSION = "1.0.0"`）
  - `modules/yoshiaki_load_jxl/server.py` : `/yoshiaki/jxl/list`・`/preview`・`/info`（LRUキャッシュ付き）
  - `js/yoshiaki-load-jxl.js` : アップロードボタン・プレビュー・読み取り専用表示欄
  - `docs/yoshiaki/JXL_Load_Node_指示書.md` : 仕様書（リポジトリ直下から指示書記載の配置先へ移動）
- **修正ファイル**:
  - `__init__.py` : ノードとルートの登録。`pillow-jxl-plugin`が無ければこのノードだけ無効化
  - `README.md` / `CLAUDE.md` : 本ノードの説明を追記
- **タスク0（確認結果、コンテナ: ComfyUI 0.43.0 / frontend 1.57.6 / pillow-jxl-plugin 1.3.8 / Pillow 12.3.0 / Python 3.12.3）**:
  - 標準`LoadImage`は現在まず`InputImpl.VideoFromFile`（PyAV）で読み、失敗時に`ImageSequence`へフォールバックする。**アルファなしのMASKはどちらの経路でも64×64の全0**（指示書の「画像と同じサイズ」という想定と異なる）→ 標準に合わせて64×64にした。`IS_CHANGED`はSHA-256、`VALIDATE_INPUTS`は`exists_annotated_filepath`のみ
  - `POST /upload/image`は拡張子を検査しない。`.jxl`をそのまま受け付けることを実機で確認 → 自作のアップロードルートは作っていない
  - pillow-jxl-plugin 1.3.8は**アニメーション非対応**（`cjxl`で作った3フレームのJXLでも`n_frames == 1`、`ImageSequence`も1フレーム。プラグインのソースにも`# FIXME animation JXL hasn't supported yet`）。保存側も`save_all`非対応（`KeyError: 'JXL'`）
  - 16bitのモード: グレースケールは`I;16`（0〜65535のまま）、グレー＋アルファは`LA`（8bit）、**RGB/RGBAは8bitの`RGB`/`RGBA`に丸められる**（Pillowに16bit RGBのモードが無いため）。テスト用ファイルは`magick`で作った16bit PNGを`cjxl -d 0`で変換
  - `F`モード（float32グレー）もロスレスで往復でき、0〜1にクリップされることを確認
- **変更内容**:
  - XMPの取り出しは`Decoder()`を使わず、`seek`でボックスを飛ばして`xml `ボックスの中身だけを読む。`brob`は`brotli`がある場合のみ（`xml `ボックスが無いときだけ使う）
  - XMPは名前空間URIで検索（接頭辞を変えたXMPでも読めることを確認）。`rdf:Description`が複数でも全部から探し、属性形式のプロパティも読む
  - `status`の判定: `Parameters`が読めて`schema`一致・`version == 1` → `ok`、`version > 1` → `unsupported_version`、`Parameters`が無い／JSON不正／`schema`違い → `partial`（警告を`warnings`へ）、`ycomfy:*`も`CreatorTool`の`YoshiakiSaveImageJXL`も無い → `none`
  - `Parameters`の値を優先し、欠けている項目だけ重複プロパティ（`ycomfy:Seed`等、`dc:description`、`xmp:CreateDate`、`xmp:CreatorTool`）で補う。型が想定と違う値は捨てる（v2で型が変わっても落ちない）
  - `seed`はJS・`info`ルートには文字列のまま渡し、INT出力時だけ`int()`
  - 概要欄の文字列はJS側で`info`から組み立てる（実行前の`/info`と実行後の`ui.jxl_info`が同じ形なので同じ関数で表示）
  - プレビューはノードと同じ変換（`frame_to_arrays`）で8bit化してからWebP（品質85、長辺512px、アルファ保持）
  - フロントエンド1.57.6のソースで、`widget.serialize === false`のウィジェットが`widgets_values`の保存・復元の両方から除外されることを確認。APIのpromptからの除外は`options.serialize === false`で判定されるため両方設定した
- **テスト結果（コンテナ内、ComfyUI外の単体テスト155項目）**:
  - outputフォルダの実ファイル101枚すべてで、ボックス走査の結果が`pillow_jxl.Decoder()`の5番目の戻り値の`xml `ボックスとバイト単位で一致
  - コンテナなしの素のコードストリーム（`FF 0A`）、`write_xmp`なし、壊れたXML、他ツールのXMPのみ → `none`。切り詰めたファイル・サイズ欄が不正なファイルでも例外なし
  - 64bitサイズ（size=1）・size=0・`brob`の各ボックス形式（`brob`はzlibで代用したスタブで確認。コンテナには`brotli`が無く、その場合は警告してスキップすることも確認）
  - `Parameters`削除 → `partial`でプロンプト・seed・note・generatorを代替要素から取得、`version: 2` → `unsupported_version`で読める範囲を表示、`schema`違い → `partial`
  - ロスレスRGBが保存前の8bit値と完全一致、RGBAのMASKが`1 - alpha`、`I;16`が65535で割った値、アルファなしMASKが64×64の全0
  - `../x.jxl`・`/etc/x.jxl`・`C:\x.jxl`・`C:/x.jxl`・`sub/../../x.jxl`・UNCパス・input外を指すシンボリックリンク・`.png`・存在しないファイルを拒否
  - 一覧にサブフォルダの`.JXL`（大文字）が入り、`.png`は入らない
- **実機確認（`comfyui-igpu`を再起動して確認）**:
  - `/object_info`に9出力で登録、`/list`・`/info`・`/preview`（512×398のWebP）が動作。`../../etc/passwd`・`/etc/passwd`・`_jxltest/../../x.jxl`・`C:/x.jxl`はinfo/previewとも400、存在しないファイルは404
  - 実ファイル（`Anima-0001.jxl`）を`PreviewImage`／`PreviewAny`に繋いで実行し、`seed`/`negative_text`/`cfg`の出力が`/info`の値と一致。`ui.jxl_info`も返る
  - seed `18446744073709551615`（2^64-1）のファイルで`seed`出力が完全一致
  - `image: "../x.jxl"`のpromptは`VALIDATE_INPUTS`のエラーで弾かれる
  - `/upload/image`への`.jxl`アップロードがinputフォルダに保存される（アップロードボタン自体はブラウザ未確認）
- **備考**:
  - ブラウザでの確認項目（未実施）: 実行前のプレビュー・表示、Chrome/Edgeでのプレビュー、アップロード後の選択状態、ワークフロー保存→再読み込みで`image`がずれないこと、`positive_text`を`CLIPTextEncode`へ繋いでの再生成
  - `comfyui-egpu9070`／`comfyui-egpu9700`は再起動していないため、次回起動時から本ノードが出る
  - XMLの解析は`xml.etree.ElementTree`（外部実体は展開されない。Python 3.12＋expat 2.6以降は実体の爆発的展開にも上限がある）

---

## タスク: YoshiakiSaveImageJXL（JPEG XL保存＋XMPパラメータ埋め込み）ノードの新規作成

- **完了日**: 2026-11-03
- **動作確認**: ✅一部済み（ComfyUI外の単体テスト39項目合格。実機ComfyUIでの保存・exiftoolでの読み取り・`positive_text`入力の反映を2026-11-03に確認。Windows版・PromptTranslator接続・バッチ4・ロスレスの実機確認は未実施）
- **新規ファイル**:
  - `modules/yoshiaki_save_jxl/__init__.py` : パッケージ
  - `modules/yoshiaki_save_jxl/naming.py` : save-image-extended 2.88 から移植したファイル名・フォルダ・連番ロジック＋outputフォルダ外への書き込みガード
  - `modules/yoshiaki_save_jxl/metadata.py` : 値の収集（指示書第6章）とXMPパケット生成（第5章）。ComfyUI非依存
  - `modules/yoshiaki_save_jxl/save_jxl.py` : `YoshiakiSaveImageJXL`ノード本体（`NODE_VERSION = "1.0.0"`）
  - `docs/yoshiaki/JXL_Save_Node_指示書.md` : 仕様書（リポジトリ直下から指示書記載の配置先へ移動）
- **修正ファイル**:
  - `__init__.py` : ノード登録。`pillow-jxl-plugin`が無い場合はこのノードだけ無効化してエラーログ
  - `requirements.txt` : `pillow-jxl-plugin>=1.3.8`を追加
  - `README.md` : ノード一覧・説明セクション・依存パッケージ・ライセンス欄（save-image-extended、GPL-3.0）を追記
  - `CLAUDE.md` : 本ノードの説明を追記
- **変更内容**:
  - 本家`save_image_extended.py`（2.88）を取得して移植。拡張子分岐・jobs.json・EXIFへのprompt/workflow埋め込み・`one_counter_per_folder`等は削除
  - JXL保存は`img.save(path, format="JXL", lossless=, quality=, effort=, xmp=, compress_metadata=False)`。`write_xmp=False`のときは`xmp`を渡さない
  - XMPは`xml.etree.ElementTree`で組み立て（手作業の文字列連結なし）。XML 1.0で使えない制御文字はXMPのテキスト値から除去（`ycomfy:Parameters`は`json.dumps`が制御文字をエスケープするので影響なし）。NaN/Infinityは文字列化して不正JSONを防ぐ
  - seed探索: `images`入力から幅優先で`seed`/`noise_seed`を集め、`Sampler`/`Noise`を含むclass_type優先→距離最小→ノードID数値順。seedウィジェットがリンク（Primitive等）の場合はリンク先の`seed`/`noise_seed`/`value`/`int`/`number`をたどる（指示書に明記はないが互換な追加）
  - 主seedの`seed`オブジェクトに`distance`も入れた（指示書5.4の表にある項目。例のJSONには無いがキー追加なので`version: 1`のまま）
  - プロンプト自動取得は、主サンプラー自身に`positive`/`negative`が無い場合（SamplerCustomAdvanced）に上流のCFGGuider等の入力を使う
- **テスト結果（ComfyUI外、pillow-jxl-plugin 1.3.8 / Pillow 13.0.0 / Python 3.14、Linux）**:
  - 本家README例3つのフォルダ・ファイル名を再現（例2はREADME記載の`PREFIX-cfg-8.0-euler-…`ではなく`PREFIX-8.0-euler-…`になる。本家コードのロジックでもこちらになるため、README側の記載ミスと判断）
  - 連番の継続・`.jxl`以外の無視・`counter_digits=0`・`counter_position=first`、`../../x`の拒否
  - ロスレス保存（RGB / RGBA）が8bit変換後のテンソルと完全一致
  - ボックス並び`JXL ` → `ftyp` → `jxlp` → `xml ` → `jxlp`、`brob`なし
  - `ycomfy:Parameters`のJSONパース、`schema`/`version`、2^64-1のseed文字列、日本語・`<&>"`・改行の往復、16,384文字超の切り詰め、バッチ4の`batch_index` 0〜3、リスト入力の`positive_text`の添字対応（不足分は最後の要素）
  - KSampler構成とSamplerCustomAdvanced＋RandomNoise＋YoshiakiWildcardEncode構成で主seed・サンプラー・プロンプト（`populated_text`）を正しく選択、`primary_node`による上書き、`source: "unresolved"`
  - `write_xmp=False`でXMPボックスなし
- **備考**:
  - **exiftoolでの読み取り（指示書タスク0の残り）: ✅確認済み（2026-11-03）**。ユーザーが実機ComfyUIで保存した`sample_jxl/test-0001.jxl` / `test-0002.jxl`に対する`exiftool -XMP:all -G1`の出力で、`[XMP-dc] Description`・`[XMP-xmp] CreatorTool` / `CreateDate`・`[XMP-ycomfy] SchemaVersion` / `Seed` / `PositivePrompt` / `NegativePrompt` / `Parameters`がすべて読めた。exiftoolが出力した`Parameters`のJSONは、ファイルから直接取り出したXMPのJSONと完全に一致。exiftoolの表示では改行が`.`、`CreateDate`が`2026:11:03 17:37:02+09:00`形式になるが、これはexiftoolの表示上の変換で、格納値は変わっていない
  - 同じ実機サンプルで確認できたこと: ボックス並び`JXL `→`ftyp`→`jxlp`→`xml `→`jxlp`、2枚でseedが異なる（`randomize`の実際の値が記録される）、主seedはKSampler（distance 2）でYoshiakiWildcardEncodeのseedは候補止まり、ポジティブはYoshiakiWildcardEncodeの`populated_text`（ワイルドカード解決後）、ネガティブはCLIPTextEncodeから自動取得、`comfyui_version`は`0.43.0`
  - **`positive_text`入力の実機確認（2026-11-03）: ✅確認済み**。最初に「接続して保存した」とされたtest-0001.jxlは`positive_source: "auto"`だった。ComfyUIの`/history`（送信されたpromptと実行時のワークフローがリンク込みで残る）を調べると、test-0001を含むそれまでの4回の実行はすべて`positive_text`未接続でキューに入っていた（ノード側の不具合ではなく、キュー投入時点で接続が無かった）
    - 接続し直したtest-0003.jxlでは、`/history`上で`positive_text` → #32 YoshiakiWildcardEncodeの出力3（`populated_text`）のリンクが送られ、XMPは`positive_source: "input"`（`negative_source`は未接続のため`"auto"`）。入力の値は同じ実行の#32の`populated_text`と完全一致し、`ycomfy:PositivePrompt`・`dc:description`・`Parameters`の3か所が同じ文字列。`positive_text`のリンク自体は`nodes["34"].inputs`に含まれない（6.1節のリンク除外どおり）
    - 今回は接続元が自動取得の探索先と同じノードだったため、値は`auto`のときと同じで`source`だけが変わった。PromptTranslatorの`combined_prompt`のように自動取得では`unresolved`になる経路の実機確認は未実施
    - 調べ方: `curl http://127.0.0.1:8188/history`の各エントリの`prompt[2]`（API形式のprompt）でSaveノードの`inputs`にリンクがあるか、`prompt[3].extra_pnginfo.workflow`で実行時の接続を確認できる
  - podmanコンテナ（`comfyui-igpu` / `comfyui-egpu9070`、Python 3.12.3 / Pillow 12.3.0）にはまだ`pillow-jxl-plugin`が入っていない。入れるまではノードが表示されない（他ノードは影響なし）
  - JPEG XL非対応ブラウザではノード上のプレビューが表示されない（本家と同じ挙動）

---

## タスク: 起動時・F5時・キュー投入時の接続先をノードの設定に追従させる（yoshiaki-llm.ini ＋ VALIDATE_INPUTS）

- **完了日**: 2026-09-19
- **動作確認**: ✅済み（ini の読み書き・フォールバック・INPUT_TYPES への反映・`VALIDATE_INPUTS` の判定をローカルで検証。ComfyUI実機での動作をユーザーが確認済み・2026-09-20）
- **新規ファイル**:
  - `yoshiaki-llm.ini` : 実行時に自動生成（リポジトリには含めない。`.gitignore`対象）
- **修正ファイル**:
  - `modules/yoshiaki_llm/llm_common.py` : `read_last_server()` / `resolve_startup_server()` / `save_last_server()` を追加
  - `modules/yoshiaki_llm/llm_caption_node.py` : `INPUT_TYPES`が`resolve_startup_server()`を使うよう変更、`VALIDATE_INPUTS`を追加
  - `modules/yoshiaki_llm/llm_prompt_translator_node.py` : 同上（未使用になった`DEFAULT_LEMONADE_*`のimportを削除）
  - `modules/yoshiaki_llm/server.py` : 取得成功時に`save_last_server()`を呼ぶよう変更
  - `.gitignore` : `/yoshiaki-llm.ini` と書き込み用の一時ファイルを追加
  - `CLAUDE.md` / `README.md` : 接続先の解決順序と`model`の検証除外について追記
- **変更内容**:
  - **背景**: `INPUT_TYPES`はクラスメソッドでノード個別のウィジェット値を参照できず、常に`DEFAULT_LEMONADE_*`を見に行く。接続先サーバーを変えるたびにコード修正＋ComfyUI再起動が必要だった
  - **調査で判明した本当の実害**: `INPUT_TYPES()`は起動時・F5時だけでなく**キュー投入のたびに再評価**され（`execution.py`の`validate_inputs`）、`model`の値がその一覧に含まれるか検証される。ノードが既定接続先と別のサーバーを指していると、実在するモデル名でも`Value not in list`になる。しかもこのときComfyUIは**プロンプトをHTTP 200で受理したうえで、その出力系統だけを黙って捨てる**（ログに`Output will be ignored`が出るだけ）。実機ログで確認済み。JS側の再取得はフロントエンドのウィジェットしか変えないため、この検証は救えない
  - **対応1（ini）**: 最後にモデル一覧の取得へ成功した host/port をリポジトリ直下の`yoshiaki-llm.ini`へ記録し、`INPUT_TYPES`が ini →（無ければ）`DEFAULT_LEMONADE_*` の順で解決する。記録した値は`model`コンボの取得先とウィジェット既定値の両方に使う（新規ノードの接続先とコンボの中身が食い違わないようにするため）
  - 書き込みは`/yoshiaki/llm/models`ルートで**取得に成功したときだけ**行う（失敗した接続先を残すと次回起動が壊れた値で始まるため）。値が変わったときのみ、一時ファイル＋`os.replace`で原子的に置き換える（複数タブ・複数ノードの同時再取得対策）。`api_key`は平文で残さないため保存しない
  - **書き出し先を`yoshiaki-wildcard.ini`にしなかった理由**: あちらは手書きの設定ファイルで、`configparser`で書き戻すとユーザーが書いたコメント行が消える。実測したところヘッダのコメントが消滅し、インラインコメント（`; 環境依存のパス`）は値の一部として取り込まれた。自動生成ファイルは別ファイルに分離した
  - **対応2（VALIDATE_INPUTS）**: 両ノードに`VALIDATE_INPUTS(cls, model)`（常に`True`を返す）を追加。ComfyUIは`VALIDATE_INPUTS`に宣言された入力について汎用のコンボ検証・範囲検証を行わなくなる（`execution.py`の`if x not in validate_function_inputs and not validate_has_kwargs:`。稼働中の0.35.0のソースで確認）。モデル名が実在するかは実行時にサーバーが400を返して分かるため常に通す
  - iniが持てる接続先は1組だけなので「複数ノードが別サーバー」は救えないが、`VALIDATE_INPUTS`側がそのケースもカバーする（記録から漏れたノードでもキュー投入は弾かれない）
- **備考**:
  - **`VALIDATE_INPUTS`には`model`だけを宣言すること。`**kwargs`を付けると全入力の検証が無効になり、`temperature`の範囲チェックや`system_prompt_file`のコンボ検証まで効かなくなる**
  - `resolve_startup_server()`はキュー投入のたびに ini を読むが、同じ`INPUT_TYPES`内で行う`/v1/models`のHTTP取得に比べれば無視できるためキャッシュは持たせていない（キャッシュを持つと ini を更新しても再起動まで反映されない副作用の方が大きい）
  - ウィジェットの追加・削除・並べ替えはしていないため、保存済みワークフローの位置ずれは発生しない
  - 未対応: `/yoshiaki/llm/models`ルートは`urllib`の同期取得を`async`ハンドラ内で行っており、接続先が応答しない場合に最大3秒ComfyUIのイベントループを止める（今回の変更以前からの挙動。今回のスコープ外）

---

## タスク: 既定接続先を llama-server(8080) に変更し、Refresh Models の実行をログで追えるようにする

- **完了日**: 2026-09-19
- **動作確認**: ✅済み（実機ComfyUI `127.0.0.1:8188` の `/yoshiaki/llm/models` ルートと `/object_info` を直接叩いて確認。llama-server は `192.168.85.57:8080` で17件応答）
- **新規ファイル**: なし
- **修正ファイル**:
  - `modules/yoshiaki_llm/llm_common.py` : `DEFAULT_LEMONADE_PORT` を 13305 から 8080 へ変更し、この定数が INPUT_TYPES の取得先も兼ねる旨をコメントに明記
  - `modules/yoshiaki_llm/server.py` : `/yoshiaki/llm/models` が成否によらず取得結果を1行ログに出すよう変更
  - `CLAUDE.md` / `README.md` : 既定接続先と再取得ログについて追記
- **変更内容**:
  - **症状1**: ノードの `lemonade_port` に 8080 を設定しているのに、ComfyUIのログに `http://192.168.85.57:13305/v1/models` への接続エラーが並ぶ
  - **原因**: このエラーは `INPUT_TYPES` によるもの。`INPUT_TYPES` はクラスメソッドでノード個別のウィジェット値を参照できず、必ず `DEFAULT_LEMONADE_HOST`/`DEFAULT_LEMONADE_PORT` を見に行く（ComfyUI起動時・ブラウザF5時の `/object_info` 評価）。Lemonade Server を廃止して llama-server へ移行したのに既定値が 13305 のままだったため必ず失敗していた。**ノード実行時（`generate()`）は元々ウィジェット値（8080）を使っており、こちらは正しく動いていた**
  - **実害**: `/object_info` の `model` コンボが `['(Lemonade Server unavailable - check host/port)']` の1件だけになる。ノードごとの正しい一覧は `js/yoshiaki-llm.js` の再取得で入るが、それまでは空振りし、ログにも接続エラーが並ぶ
  - **対応**: `DEFAULT_LEMONADE_PORT` を 8080 に変更。これにより起動時・F5時点で `model` コンボに正しい一覧（キャプションノード7件／翻訳ノード17件）が入り、接続エラーのログも出なくなることを確認
  - **症状2**: 「Refresh Models」を押してもComfyUIのログに何も出ず、動いていないように見える
  - **原因**: ルート `/yoshiaki/llm/models` は**取得に成功すると何もログを出さない**実装だった（失敗時のみ `llm_common` 側が出力する）。実機のルートに直接POSTして検証したところ、`vision_only=True` で7件・`False` で17件を正しく返しており、**機能自体は正常に動作していた**（ログが無いための誤認）
  - **対応**: ルートに成否両方のログを追加し、押されたこと・実際の接続先・件数・絞り込みの有無が後から追えるようにした
    - 成功例: `[yoshiaki-comfy LLM] モデル一覧を更新しました (http://192.168.85.57:8080, 画像対応モデルのみ): 7件`
    - 失敗例: `[yoshiaki-comfy LLM] モデル一覧を更新できませんでした (http://192.168.85.57:8080, 全モデル): (Lemonade Server unavailable - check host/port)`
- **備考**:
  - `DEFAULT_LEMONADE_HOST`/`DEFAULT_LEMONADE_PORT` は**ウィジェットの既定値も兼ねる**ため、変更後に新規配置したノードは 8080 が初期値になる。既存の保存済みワークフローは各ノードが持つ値が優先されるので影響なし
  - Python側の変更のためComfyUIの再起動が必要（ブラウザF5だけでは反映されない）
  - 接続先がまた変わると同じ問題が再発する。`yoshiaki-wildcard.ini` と同様に ini で既定接続先を設定できるようにする案があるが、今回は要望の範囲外として未実装

---

## タスク: llama-server（ルータモード）対応 — コンテキスト長の取得と画像対応モデルの絞り込み

- **完了日**: 2026-09-19
- **動作確認**: ✅済み（実機 llama-server ルータ `127.0.0.1:8080`（build `b1-8172e65`、モデル17件）に対してノードの実コードで検証。Lemonade はサーバー停止中のため応答形状のモックで後方互換を確認）
- **新規ファイル**: なし
- **修正ファイル**:
  - `modules/yoshiaki_llm/llm_common.py` : サーバー種別判別・コンテキスト長のフォールバック・画像対応モデル絞り込みを追加（`fetch_lemonade_models`を`fetch_models_info`/`resolve_model_list`へ置き換え）
  - `modules/yoshiaki_llm/llm_caption_node.py` : `INPUT_TYPES`を`resolve_model_list(vision_only=True)`に変更
  - `modules/yoshiaki_llm/llm_prompt_translator_node.py` : `INPUT_TYPES`を`resolve_model_list()`（絞り込みなし）に変更
  - `modules/yoshiaki_llm/server.py` : `/yoshiaki/llm/models`ルートが`vision_only`を受け取るように変更、参照先を`llm_caption_node`から`llm_common`へ
  - `js/yoshiaki-llm.js` : キャプションノードのときだけ`vision_only`を送るように変更
  - `CLAUDE.md` : 両ノードの仕様に llama-server 対応・画像対応モデル絞り込み・コンテキスト長の取得方法を追記
  - `README.md` : 接続先が Lemonade 限定という記述を Lemonade / llama-server の両対応に修正（9箇所）
- **変更内容**:
  - **前提調査**: llm_common が使うエンドポイントは`/v1/models`と`/v1/chat/completions`の2つだけで、ペイロードは純粋なOpenAI互換。実機検証の結果、SSEストリーミング・`stream_options.include_usage`・`reasoning_content`分離・`chat_template_kwargs.enable_thinking`・画像のdata URI入力はすべて llama-server でも**無修正で動作**した（`enable_thinking`は True で reasoning 3864字／False で 0字と実際に効く）。キャンセルも両サーバーともTCP切断で効くことを確認済みのため、13.1/13.5 まわりは未変更
  - **コンテキスト長（本題1）**: llama-server は Lemonade の`max_context_window`を返さない。`_entry_context_window()`を追加し `max_context_window`（Lemonade・確定値）→ `meta.n_ctx`（llama.cpp・**ロード中のモデルのみ**・確定値）→ `status.args`の`--ctx-size`（llama.cpp・全モデルで取れるが起動時の要求値＝**暫定値**）の順で解決する
  - `--ctx-size`は過大なことがある（実測: `shisa-8b-ja` は`--ctx-size 65536`に対し実際の`meta.n_ctx`は 40960）。そのため暫定値は`PROVISIONAL_CONTEXT_WINDOWS`に記録し、`get_model_context_window()`が暫定値の間だけ取得し直して、モデルがロードされた後に確定値へ差し替える。この関数は`generate()`1回につき1回しか呼ばれない（画像ごとではない）ので再取得コストは実行あたり最大1リクエスト
  - 効果: `n_ctx=16384`のモデルで 13.6 の倍増が `8192 → 14928(クランプ) → 以降頭打ち` になる（修正前は `8192 → 16384 → 32768 → 65536` と無制限に増加していた）
  - **画像対応モデルの絞り込み（本題2）**: `architecture.input_modalities`に`image`を含むモデルだけを`model`コンボに出す。**画像を必須入力とする`YoshiakiLLMCaptionGenerator`のみ**で有効にし、`YoshiakiPromptTranslator`は従来どおり全件（実測17件中7件に絞られ、翻訳ノードは17件のまま）
  - Lemonade は modality 情報を返さないため`filter_vision_models()`は絞り込みを行わず全件を返す。判定は「全件が不明なら絞り込まない」「判断材料があるサーバーでは**非対応と確定したモデルだけ**を除外する（不明は残す）」という安全側の方向付け
  - **サーバー種別判別**: `detect_server_type()`を追加。判別専用のリクエストは投げず、既に取得している`/v1/models`の応答形状だけで判定する（`max_context_window`あり→Lemonade、`owned_by=="llamacpp"`／`status`／`architecture`あり→llama.cpp）。実機で他の判別材料（`/props`の`role`、`/api/v1/health`が404）も確認したが、Lemonade 側の応答が未確認のため主判別には使っていない
  - 繋がったが画像対応モデルが0件の場合は`NO_VISION_MODEL_LABEL`（`(no vision-capable model on this server)`）を出し、サーバーに繋がらない場合の`FALLBACK_MODEL_LABEL`と区別する
- **備考**:
  - **ウィジェットの追加・削除・並べ替えはしていない**ため、保存済みワークフローの`widgets_values`の位置ずれは発生しない（`INPUT_TYPES`の`required`のキー順が変更前と同一であることをテストで確認済み）
  - ただし llama-server 接続時にキャプションノードの`model`候補が減るため、**画像非対応モデルを選んで保存していたワークフローは、JS側の既存ロジック（候補に無ければ先頭を選ぶ）により別モデルへ切り替わる**。キャプションノードは画像必須なのでどのみち動かない組み合わせだが、挙動としては把握しておくこと
  - **llama.cpp のコンテキスト超過時の実挙動（実測）**: `max_tokens`単体が`n_ctx`を超えていてもサーバーはエラーにせず内部で丸める。HTTP 400（`exceed_context_size_error`）になるのは**プロンプト自体**が`n_ctx`を超えた場合で、これは`classify_error`では`http_400`＝13.2 の縮小対象外になりリトライしても回復しない。したがって今回のクランプの効果は「13.6 の倍増が実際のコンテキスト長で頭打ちになる」ことと、ログの`note=clamped_by_max_context_window`が実態と合うことにある
  - Lemonade 実機での再確認は未実施（検証時サーバー停止中）。モック（`max_context_window`を持つ応答）では判別・コンテキスト長取得・絞り込みなしの動作がいずれも従来どおりであることを確認済み
  - `fetch_lemonade_models()`は全呼び出し元を`fetch_models_info()`/`resolve_model_list()`へ移行したため削除した

---

## タスク: YoshiakiLLMCaptionGenerator のソケット表記を接続先・接続元と揃える（見た目のみ）

- **完了日**: 2026-09-08
- **動作確認**: ✅済み（ComfyUI実機でノード表示をユーザーが確認済み・2026-09-08。フロントエンド1.49.6のソースで`display_name`・`forceInput`・`placeholder`が入力オプションとして受理されることも事前に確認）
- **新規ファイル**: なし
- **修正ファイル**:
  - `modules/yoshiaki_llm/llm_caption_node.py` : `INPUT_TYPES`の`tags`/`image_names`/`reference_tags`のオプションと`RETURN_NAMES`を変更
  - `README.md` / `CLAUDE.md` : 表記変更とワークフロー互換の注意を追記
- **変更内容**:
  - ユーザー要望「接続先を明確にしたい・欄の目的を分かりやすくしたい」に対し、機能・引数名は変えずに表示だけ調整
  - `tags`: `forceInput: True`で接続専用ソケット化し、`display_name: "文字列"`（WD14 Taggerの出力`STRING`の日本語表示と同じ）。従来はリンク済みの複数行ウィジェットとしてラベル無しのソケットだけが描画されていた
  - `image_names`: 同様に`forceInput: True`＋`display_name: "Name list"`（LoRA Caption Loadの出力ラベルと同じ）
  - 出力`RETURN_NAMES`を`("caption_text",)`から`("text",)`へ（LoRA Caption Saveの`text`入力と同じ表記）。出力はスロット番号で結線されるため既存ワークフローの接続はそのまま
  - `reference_tags`: `placeholder`に「system pronptのcaption_training_costumeを使用する際に使用し、可変したい要素の生成時に使ったプロントを入力」を設定（ユーザー指定の原文どおり。表記の修正はしない）
  - `display_name`はフロントエンドの入力オプションスキーマ（`zBaseInputOptions`）に正式にあるキーで、`localized_name`より優先してラベルに使われる。`placeholder`は複数行STRINGウィジェットの`textarea.placeholder`にそのまま入る
- **備考**:
  - `tags`/`image_names`のウィジェットが無くなるため、`widgets_values`を位置で復元する古いフロントエンドでは保存済みワークフローの値が2つ分ずれうる。`widgets_values_named`を書き出す新しいフロントエンド（ユーザー環境のワークフローJSONには含まれている）では名前で復元されるため影響なし
  - `tags`は必須入力なので、未接続のまま実行すると「入力が不足」エラーになる（以前は空欄のまま実行できた）。WD14 Taggerを常に繋ぐ運用なので実害なし
  - 手入力でタグやファイル名を渡したい場合はPrimitive/StringノードをつないでSTRINGを入力する

---

## タスク: LoRA Caption Load / Save で画像ファイル名と学習用txtの中身がずれる不具合を修正

- **完了日**: 2026-09-08
- **動作確認**: ✅済み（スタンドアロンスクリプトで検証: ①大文字拡張子`.PNG`／`.Png`・ドット始まりファイル・`*.png`という名前のディレクトリが混在するフォルダで`Name list`と`Image list`の元になるファイル一覧が一致すること、②`INPUT_IS_LIST`形式（スカラーは1要素リスト、`text`はN要素リスト）で`Name list`i番目とキャプションi番目が1対1で書き出されること、③同一インスタンスで「途中で2件だけ処理→全件再実行」してもずれないこと、④`overwrite=OFF`で既存`.txt`はスキップ・無い分だけ書かれること、⑤`output_path`指定時に`.txt`と元ファイル名のままの画像コピーが両方出ること、⑥`text`が素の文字列で届く場合も動くこと、⑦件数不一致時に警告して少ない方の件数分だけ書くこと、⑧空フォルダ／PNG無しフォルダで`FileNotFoundError`になること。加えてComfyUI実機で Load→WD14 Tagger→LLMCaptionGenerator→Save のワークフローを実行し、画像ファイルと学習用txtがずれないことをユーザーが確認済み・2026-09-08）
- **新規ファイル**: なし
- **修正ファイル**:
  - `modules/yoshiaki_loracaption/lora_caption.py` : Saveを`INPUT_IS_LIST`＋位置ベース1対1対応に書き換え、`_overwrite_index`カウンターと`generate_filename()`を廃止。Loadの`Name list`/`Image list`を`list_image_files()`による単一走査（大文字小文字無視・ディレクトリ除外・ソート）に統一し、`glob`依存と`io_file_list()`・未使用の`pattern`引数を削除
  - `README.md` : Load/Saveの説明を新しい対応付け・`overwrite`の意味に合わせて更新、「同名`.txt`があるとエラー」の制約を削除、修正済みバグ一覧に本件を追記
  - `CLAUDE.md` : 同上＋「ノードインスタンスに実行状態を持たせない」注意を備考に追加
- **変更内容**:
  - ユーザーから「Load→WD14 Tagger→LLMCaptionGenerator→Save のワークフローで、画像ファイル名と学習用txtの中身がずれる」と報告があり、ワークフローJSONと各ノードのコード、ComfyUI本体（`D:\stable-diffusion\ComfyUI`）の`execution.py`／`comfy_execution/caching.py`を調査
  - 主因: Saveの`overwrite=ON`時のカウンター方式は「ComfyUIはキュー実行ごとにノードインスタンスを作り直す」前提だったが、実際は`caches.objects`（`CacheKeySetID`＝ノードID＋class_typeがキー）にインスタンスがキャッシュされ、サーバー起動中ずっと再利用される。そのため途中キャンセル／エラーで呼び出し回数が画像枚数の倍数から外れたり、画像枚数の違うフォルダへ切り替えたりすると`index = counter % len(namelist)`が0以外から始まり、以降のファイル名が全部ずれる。同じフォルダを繰り返し実行している間は偶然ずれないため気づきにくかった
  - 副因: Loadは`Name list`を`glob.glob('*.png')`、`Image list`を`os.listdir`＋`lower().endswith('.png')`と別々に集めていた。Linuxでは`glob`が大文字小文字を区別し、ドット始まりファイルも除外するため、`.PNG`等があると名前一覧だけ件数が少なくなり、その位置以降がずれる
  - 修正: Saveは`INPUT_IS_LIST = True`にしてキャプション全件を1回で受け取り、`Name list`と`zip`で1対1に対応付ける（ComfyUIの`map_node_over_list`による1件ずつの繰り返し呼び出しに依存しなくなり、実行間の状態も持たない）。`overwrite`はOFF＝既存`.txt`スキップ／ON＝上書きの意味だけになり、対応付けには関与しない。画像コピーはファイル名を`[:-4]`で切らず元の名前（大文字拡張子含む）のまま使う。戻り値は`{"ui": {"string": [...]}}`のみ（`RETURN_TYPES=()`のまま。ComfyUIの`get_output_from_returns`はuiのみのdictを受け付けることを確認）
  - Loadは`list_image_files()`1回の結果から`Name list`・画像読み込み両方を作り、`sorted()`で順序を固定
  - なおワークフロー側でLLMCaptionGeneratorの`image_names`に`Name list`ではなく`path`が繋がっていたが、これはログのラベルにしか使われないためずれの原因ではない（ログを見やすくするなら`Name list`へ繋ぎ直すと良い）
- **備考**:
  - 既存ワークフローの結線・ウィジェット数は変わらないので、保存済みワークフローの修正は不要
  - `overwrite=OFF`の挙動が「まだ`.txt`が無い最初の名前に書く」から「位置対応の名前に`.txt`が無ければ書く」に変わった。以前の挙動は対応付けを推測するための苦肉の策だったので、実用上は同じか改善になる
  - 実機確認の観点: 途中でキャンセルした直後に同じフォルダを再実行してもずれないこと、4枚→5枚のフォルダへ切り替えてもずれないこと

---

## タスク: 日本語プロンプト→英語プロンプト変換ノード（YoshiakiPromptTranslator）を新設、共通ロジックをllm_common.pyへ切り出し

- **完了日**: 2026-09-06
- **動作確認**: ⬜未確認（Pythonレベルの単体テスト・INPUT_TYPES/フォルダ分離/失敗パス確認は実施済み。ComfyUI実機でのノード表示・実際のLemonade Server翻訳結果の目視確認はユーザー側で実施予定）
- **新規ファイル**:
  - `modules/yoshiaki_llm/llm_common.py` : 画像非依存の共通ロジック（Lemonade Server呼び出し、リトライ／タイムアウト分類、ログ書き込み、システムプロンプトのメタデータ判定等）を`llm_caption_node.py`から移動。`output_mode`の許容値を`CAPTION_OUTPUT_MODES`/`TRANSLATION_OUTPUT_MODES`に分割し、`list_system_prompt_files`/`read_system_prompt_file`/`parse_system_prompt_file`は呼び出し側がフォルダパスを渡す形に変更。新規`ensure_log_dir_at(subdir_name)`（`logs_translate/`分離用）も追加
  - `modules/yoshiaki_llm/llm_prompt_translator_node.py` : 新ノード`YoshiakiPromptTranslator`本体。`fixed_tags`＋`japanese_prompt`の2入力、`combined_prompt`＋`translated_prompt`の2出力
  - `modules/yoshiaki_llm/system_prompts_translate/` : 翻訳ノード用システムプロンプト置き場（`.gitkeep`のみ配置。内容そのものは別タスクで用意予定）
- **修正ファイル**:
  - `modules/yoshiaki_llm/llm_caption_node.py` : 画像・PART分割処理に依存しないロジックを`llm_common.py`からimportする形に変更（ロジック自体は変更なし。`list_system_prompt_files()`→`list_system_prompt_files(SYSTEM_PROMPTS_DIR)`、`parse_system_prompt_file(system_prompt_file)`→`parse_system_prompt_file(system_prompt_file, CAPTION_OUTPUT_MODES, SYSTEM_PROMPTS_DIR)`の2箇所のみシグネチャ変更に伴う呼び出し側修正）
  - `__init__.py` : `YoshiakiPromptTranslator`の`NODE_CLASS_MAPPINGS`/`NODE_DISPLAY_NAME_MAPPINGS`を追加
  - `js/yoshiaki-llm.js` : 「Refresh Models」ボタン・host/port変更時の自動再取得の対象ノードを`YoshiakiLLMCaptionGenerator`単体からハードコード配列`TARGET_NODE_CLASSES`（`YoshiakiLLMCaptionGenerator`, `YoshiakiPromptTranslator`）に変更し、新ノードにも同機能を効かせた
  - `.gitignore` : `modules/yoshiaki_llm/logs_translate/`（翻訳ノードの実行ログ、キャプションノードの`logs/`とは別フォルダ）を追加
  - `CLAUDE.md` : `Yoshiaki-LLMCaptionGenerator`の備考にリファクタ内容を追記、`Yoshiaki-PromptTranslator`の説明を新規追加
- **変更内容**:
  - `llm_caption_node.py`の`generate()`は「画像バッチが処理の軸」という構造が骨格に食い込んでおり（`INPUT_IS_LIST`、`image`必須、`tags_per_image`との対応付け等）、画像なし・単一テキストin/outの翻訳処理を条件分岐で埋め込むとリグレッションのリスクが上がると判断し、別ノードとして新設する方針を採用
  - `CaptionParseError`・`fetch_lemonade_models`・`request_chat_completion`・`write_log`等、画像と無関係な汎用ロジックのみを`llm_common.py`へ移動。画像専用処理（`iter_images`, `tensor_to_pil`, `build_user_text`, `build_messages`, `split_both_parts`等）と`YoshiakiLLMCaptionGenerator`クラス本体は`llm_caption_node.py`に残置
  - `system_prompts/`（キャプション用）と`system_prompts_translate/`（翻訳用）を物理的に別フォルダにし、`list_system_prompt_files`/`parse_system_prompt_file`にフォルダパス・許可する`output_mode`を明示的に渡す設計にしたことで、互いのコンボボックスにファイルが混在しない・`output_mode`の値を間違えて逆フォルダに置いても即座に`INVALID_PROMPT_FILE`扱いで安全に失敗することをPythonレベルで確認
  - `server.py`は`from . import llm_caption_node`経由で`llm_caption_node.fetch_lemonade_models`等を直接参照しているが、`llm_caption_node.py`側で`from .llm_common import (...)`により名前をそのまま再エクスポートする形にしたため、`server.py`は無変更で動作することを実機インポートで確認
- **自己レビュー（指示書8章チェックリスト）**:
  - ✅ `llm_caption_node.py`のimportを`llm_common`経由に差し替えた後、既存の`YoshiakiLLMCaptionGenerator`の`generate()`/`IS_CHANGED()`のシグネチャ・`build_user_text`の出力（人物用・衣装用いずれも）が変更前と完全一致することを確認
  - ✅ `server.py`を一切変更せずに`llm_caption_node.fetch_lemonade_models`/`llm_caption_node.DEFAULT_LEMONADE_HOST`/`llm_caption_node.DEFAULT_LEMONADE_PORT`/`llm_caption_node.FALLBACK_MODEL_LABEL`が解決できることを実行確認
  - ✅ `INPUT_TYPES`のrequired/optionalの構造・`generate()`/`IS_CHANGED()`の引数並びが変更前と同一（`inspect.signature`で確認）なので、既存の保存済みワークフローJSONの`widgets_values`はズレない
  - ✅ `YoshiakiLLMCaptionGenerator`の`system_prompt_file`コンボに`system_prompts_translate/`内のファイルが表示されないことを実行確認（フォルダ分離）
  - ✅ `YoshiakiPromptTranslator`の`system_prompt_file`コンボには`system_prompts_translate/`内のファイルのみが表示され、`system_prompts/`の内容は表示されないことを実行確認
  - ✅ `prompt_translation`以外の`output_mode`（`both`）を持つファイルを新ノードで選ぶと即座に`INVALID_PROMPT_FILE`扱いでスキップされ（`combined_prompt`/`translated_prompt`とも空文字）ることを実行確認
  - ✅ `caption_training_both.txt`のようなキャプション用ファイルを誤って新ノードで選んだ場合も同様に安全側でスキップされることを確認（物理的に別フォルダのため「ファイルが存在しない」扱いになり、より安全な形で失敗）
  - ✅ `fixed_tags`に値、`japanese_prompt`が空欄のとき、LLMを呼ばず`combined_prompt`＝`fixed_tags`（トリム済み）、`translated_prompt`＝空文字になることを実行確認
  - ✅ `fixed_tags`が空欄、`japanese_prompt`に値のとき、`combined_prompt`＝`translated_prompt`と一致することを`combine_final_prompt`の単体テストで確認
  - ✅ `fixed_tags`・`japanese_prompt`の両方に値があるとき、`combined_prompt`が`"{fixed_tags}, {translated_prompt}"`の形で結合される（二重カンマにならない）ことを単体テストで確認
  - ✅ `system_prompt_file`が不正なとき、`fixed_tags`の内容に関わらず`combined_prompt`・`translated_prompt`ともに空文字になることを実行確認
  - ✅ `INPUT_TYPES`のrequired辞書順で`fixed_tags`が`japanese_prompt`より上に来ることを確認（UI表示順はdictの定義順に対応）
- **指示書からの調整点（実装前にファイルを読んで反映）**:
  - 指示書3章のimportリストに無かったが実際には必要だった`describe_params_source`・`ERROR_LOG_FILENAME`を`llm_caption_node.py`のimportに追加（`generate()`内で直接参照しているため）
  - 指示書4.3章の翻訳ノード側コードで`format_response_timing`が importされているにもかかわらず未使用（`RESPONSE`ログに経過時間が乗らない）だったため、キャプションノードと同じパターン（`request_started`/`elapsed`を計測して`format_response_timing`に渡す）で配線した
  - 指示書4.3章でimportされていたが実際には未使用だった`REASON_INVALID_PROMPT_FILE`（訳: `translate()`は`INVALID_PROMPT_FILE_REASON`のみ使用）、および未使用の`import re`は削除
- **備考**:
  - `prompt_translation`用システムプロンプトファイルの内容そのもの（Anima版・Krea2版・Qwen-Image-Edit版）は指示書の通りスコープ外。`system_prompts_translate/`フォルダには`.gitkeep`のみ配置
  - `js/yoshiaki-llm.js`の「Refresh Models」ボタンは`model`ウィジェットの直後に挿入されるため、新ノードでも`enable_thinking`以降のウィジェット位置は最初から1つずれた状態になる（新規ノードのため既存ワークフローへの影響はない）
  - 配布予定なし、個人利用限定

---

## タスク: caption_training_costume.txt が人物名（キャラクター名・シリーズ名）をタグ/自然文に出力してしまう不具合を修正

- **完了日**: 2026-09-06
- **動作確認**: ✅済み（ユーザーが実機で再テストし、人物名が出なくなったことを確認）
- **新規ファイル**: なし
- **修正ファイル**:
  - `modules/yoshiaki_llm/system_prompts/caption_training_costume.txt` : 人物名・シリーズ名の除外を明示
- **原因**:
  - 元のプロンプトは「WD14候補タグのうち衣装を指すものを除外する」指示のみで、モデル自身が画像から認識したキャラクター名をPART2の自然文に書いてしまうケースを想定していなかった（候補タグに人物名が含まれていなくても、モデルの知識で名指ししてしまう）
- **変更内容**:
  - Step 2に「Danbooruキャラクタータグ（`name (series)`形式）・単独の人物名・シリーズ/copyrightタグは常に除外する。画像から自分でキャラクターを認識できた場合でも同様（衣装LoRAが特定キャラクターと結びつくことを防ぐため）」を追加
  - PART 1の出力ルールに「人物名・キャラクタータグ・シリーズ/copyrightタグを含めない」を明記
  - PART 2の出力ルールに「候補タグに名前が無くても、認識できたとしてもキャラクター名・シリーズ名を書かない。she/the girl等の総称で表現する」を明記
- **備考**:
  - 衣装以外の身体的特徴（髪色・瞳の色・体型）は引き続き残す方針は変更なし。除外対象は「識別子（名前）」のみ
  - 配布予定なし、個人利用限定

---

## タスク: YoshiakiLLMCaptionGenerator に reference_tags（衣装LoRA用の基準タグ）を追加、caption_training_costume.txt を配置

- **完了日**: 2026-09-06
- **動作確認**: ✅済み（ユーザーが実機で新機能が想定通り機能することを確認）
- **新規ファイル**:
  - `modules/yoshiaki_llm/system_prompts/caption_training_costume.txt` : 衣装LoRA用システムプロンプト（`output_mode: both`）。WD14候補タグのうち衣装生成時の基準タグ（`reference_tags`）と同一物理アイテムを指すものを除外し、髪色・瞳の色等の身体的特徴は残す判断をLLMに行わせる
- **修正ファイル**:
  - `modules/yoshiaki_llm/llm_caption_node.py` : `reference_tags`（optional, multiline STRING, 既定空文字）を追加
- **変更内容**:
  - `build_user_text` / `build_messages` の末尾に `reference_tags=""` を追加。非空のときだけ「基準タグ列」ブロックを`tags`ブロックの前に追加する（空なら従来と1バイトも変わらない出力）
  - `INPUT_TYPES`の`optional`末尾（`image_names`の次）に`reference_tags`を追加。`required`ではなく`optional`かつ末尾に置くことで、既存ワークフローJSONの`widgets_values`位置ズレを避けた
  - `generate()`/`IS_CHANGED()`のシグネチャ末尾に`reference_tags=""`を追加し、`tags`と同じ`resolve_tags_per_image`規則（1件なら全画像へブロードキャスト、複数件なら画像ごとに1:1対応）で画像へ対応付け
  - プロンプトトークン概算・実際の送信メッセージ組み立て・`log_prompt`ON時のプロンプトログの3箇所すべてに`reference_tags=image_reference_tags`を渡すよう統一
- **自己レビュー（指示書7章チェックリスト）**:
  - ✅ `reference_tags`未接続/空欄で`build_user_text`の出力が変更前と完全一致することをPythonで実行確認（`reference_tags`省略・空文字・空白のみの3パターンとも一致）
  - ✅ `optional`末尾に追加したため既存ワークフローJSONの`widgets_values`位置はズレない（`image_names`と同じ扱い）
  - ✅ `reference_tags`が空文字である限り`caption_training_both.txt`等の既存プロンプトの送信内容は変更前と同一（コードパス上、空文字なら`build_user_text`の分岐に一切入らない）
  - ✅ `reference_tags`に1件だけ入力→`resolve_tags_per_image`で全画像に同じ基準タグが適用されることを実行確認
  - ✅ `reference_tags`に画像枚数分の複数件（リスト）を入力→画像ごとに対応する基準タグが使われることを実行確認
  - ✅ `log_prompt`ON時のprompt.log書き込み箇所（`PROMPT user ...`）にも`reference_tags=image_reference_tags`が渡っていることをコード確認
  - ✅ `caption_training_costume.txt` ＋ `reference_tags`（衣装タグ）＋実際の衣装画像で、出力タグに衣装関連の語が含まれず髪色・瞳の色等は含まれることをユーザーが実機で目視確認
- **備考**:
  - `reference_tags`の件数と画像枚数が食い違う場合の警告ログ、衣装が生成不良の画像の自動検出は指示書どおりスコープ外として未実装
  - 配布予定なし、個人利用限定

---

## タスク: YoshiakiLLMCaptionGenerator の model コンボを host/port変更時に動的更新（JS＋サーバールート方式）

- **完了日**: 2026-09-05
- **動作確認**: ✅済み（ユーザーがブラウザリロードで`model`コンボが更新されることを実機確認）
- **新規ファイル**:
  - `modules/yoshiaki_llm/server.py` : `/yoshiaki/llm/models`（POST）を新設。リクエストの`host`/`port`/`api_key`で既存の`fetch_lemonade_models()`を呼び、モデル一覧（取得失敗時は`FALLBACK_MODEL_LABEL`）をJSONで返す
  - `js/yoshiaki-llm.js` : `YoshiakiLLMCaptionGenerator`の`lemonade_host`/`lemonade_port`/`lemonade_api_key`ウィジェットの`.callback`をラップし、値確定のたびに上記ルートを叩いて`model`コンボの`options.values`と選択値を更新。`model`直後に手動再取得用の「Refresh Models」ボタンを追加。ワークフロー読み込み直後（`nodeCreated`の次tick）にも自動で一度実行し、保存済みworkflowが持つhost/portと食い違ったままにならないようにした
- **修正ファイル**:
  - `__init__.py` : `yoshiaki_llm.server`をimportしてルートを登録
  - `CLAUDE.md` : `Yoshiaki-LLMCaptionGenerator`の概要・備考に追記
- **原因（調査結果）**:
  - `model`コンボは`INPUT_TYPES`（classmethod）評価時にのみ`fetch_lemonade_models()`を呼んでいたが、そこで使うhost/portは個別ノードのウィジェット値ではなく常に固定の`DEFAULT_LEMONADE_HOST`/`DEFAULT_LEMONADE_PORT`定数だった。加えて`INPUT_TYPES`自体もサーバー起動時／ブラウザF5リロード時にしか評価されない仕組みで、ノード上でhost/portを変更しても`model`へは一切反映され得ない設計だった（指示書にも「動的Refreshボタンは今回スコープ外」と明記されていた既知の制約）
- **変更内容**:
  - サーバー側は新規`server.py`に切り出し、`llm_caption_node.py`が持つ`fetch_lemonade_models()`をそのまま再利用（モデル取得ロジックの重複を避けた）。`api_key`はcrential寄りの値のためGETクエリではなくPOSTボディで送るようにした
  - フロント側は`js/yoshiaki-wildcard.js`のフォルダ絞り込み実装と同様のパターン（`node.widgets.find`でウィジェット取得、`options.values`を差し替え）を踏襲。host/portは既存の`.callback`が無いためラップしても副作用なし
  - text/int系ウィジェットの`.callback`はlitegraphが値確定時（textはblur/Enter、intは変更確定時）にしか呼ばないため、入力中に毎キー打鍵でリクエストが飛ぶ心配はない
- **備考**:
  - 「Refresh Models」ボタンを`model`の直後に追加したため、既存の保存済み`YoshiakiLLMCaptionGenerator`ワークフローで`enable_thinking`以降のウィジェット位置が1つずれる可能性がある（`YoshiakiWildcardEncode`側で既に何度も発生している既知のパターンと同種の影響）
  - サーバー側の`fetch_lemonade_models()`はタイムアウト3秒・例外を握りつぶして空リストを返す既存の安全設計をそのまま利用しているため、このルート自体がComfyUIサーバーを巻き込んでハングすることはない

---

## タスク: 「モデルファイルが不足しています」警告を、表示を変えずに解決（本体ウィジェット非表示化方式）

- **完了日**: 2026-09-05
- **動作確認**: ✅済み（見た目・フォルダ絞り込みは問題なかったが、**警告は解消しなかった**。詳細は次タスク参照）
- **新規ファイル**: なし
- **修正ファイル**:
  - `js/yoshiaki-wildcard.js` : 前タスクで追加した読み取り専用「LoRA Selected」欄を廃止。代わりに、Python側が宣言した実体のウィジェット（`Select to add LoRA`）を`computeSize`で高さ0にして非表示化しつつフォルダ込みのフルパスを保持させ、ユーザーが実際に操作する見た目上の`Select to add LoRA`は名前の異なる（末尾スペース付き、`.label`で表示だけ揃える）新規コンボウィジェットに差し替え。未使用になった`ComfyWidgets`のimportを削除
- **経緯**:
  - ユーザーから「表示用のUIと実際のモデル名を保持するものを分け、実際の値を保持する方を非表示にすれば、使い勝手を変えずに警告を消せるのでは」と提案があり、検討の結果採用
  - 前タスクの「LoRA Selected」読み取り専用欄はウィジェットが1行増える分、見た目が変わってしまっていた
- **変更内容**:
  - ComfyUIの「モデルファイル不足」チェックはウィジェット**名**（Python側`INPUT_TYPES`で宣言された`Select to add LoRA`）で対象を特定し、その値を`folder_paths`の実ファイル一覧と照合していると判明（前々タスクで、これより前に別ウィジェットを挿入しても警告が出なかった一方、この名前のウィジェットの表示形式を変えたときだけ警告が出た経緯から）。そのため名前は変えずに残しつつ、`computeSize = () => [0, -4]`で描画・クリック不可にした
  - 見た目上操作する新規ウィジェットは`options.values`を`items_in_folder()`によるフォルダ絞り込み結果にし、選択時に本体ウィジェットの`.value`へ実際のフルパスを書き込む。表示は`lora_basename()`でファイル名のみにする
  - `js/yoshiaki-lora-info.js`側の`node.widgets.find(w => w.name === "Select to add LoRA")`によるlookupは、本体ウィジェットの名前を変えていないため無修正で動作継続する
- **備考**: ウィジェット総数は前タスク（LoRA Selected追加版）と同じ（非表示ウィジェット1つ＋新規表示用ウィジェット1つで、実質的な追加は変わらず）のため、`seed`位置ずれの累計回数に新たな影響はない（前タスク時点の5回目から変化なし）

---

## タスク: 「モデルファイルが不足しています」警告を根本解決（表示用ウィジェットをcomboからbuttonへ変更）

- **完了日**: 2026-09-05
- **動作確認**: ✅済み（警告解消、表示もファイル名のみで問題なし。ポップアップの見た目も元とほぼ同じ）
- **新規ファイル**: なし
- **修正ファイル**:
  - `js/yoshiaki-wildcard.js` : 見た目上の`Select to add LoRA`ウィジェットを、`combo`タイプ（名前だけ変えたもの）から`button`タイプ＋自前実装のポップアップ（`LiteGraph.ContextMenu`）に変更。見た目はcomboウィジェット風に`draw()`を手動実装して再現。未使用になった`resolve_lora_value()`ヘルパーを削除
- **経緯**:
  - 前タスクの「本体ウィジェット非表示化＋別名の表示用comboウィジェット」を実機テストしたところ、警告は解消しなかった。しかもComfyUIの「不足しているモデル」パネルに表示されたファイル名は、非表示にしたはずの本体ウィジェット（常にフォルダ込みフルパスを保持）の値ではなく、**表示用ウィジェット（ファイル名のみ表示）側の値**と一致していた
  - これにより、「ComfyUIの不足モデルチェックはウィジェットの内部`.name`だけで対象を特定している」という前提が誤りだったと判明。表示用ウィジェットにも同じ表示文字列（`.label`で"Select to add LoRA"に揃えていた）を持たせていたため、`combo`タイプ同士のどちらか（おそらく配列の先頃にあるほう）が誤って参照されていたと推測される
  - ユーザーから「lora選択用の表示用ウィジェットの種類（クラス）自体を変えれば、チェック対象から外れるのでは」という提案があり、検討の上で採用
- **変更内容**:
  - 表示用ウィジェットを`node.addWidget('button', 'lora_picker', null, callback)`で作成し、内部名を`Select to add LoRA`と一切関係のない`lora_picker`にした（`.label`によるテキスト上書きも廃止）。これにより、ノード上に`combo`タイプかつ"Select to add LoRA"を名乗るウィジェットは非表示の本体1つだけになり、ComfyUI側が誤認識する余地がなくなった
  - クリック時はlitegraphネイティブのcomboドロップダウンではなく、`LiteGraph.ContextMenu`で自前のポップアップメニュー（フォルダ絞り込み済み・ファイル名のみ表示）を表示し、選択結果を本体ウィジェットの`.value`とファイル名表示用の`node._lora_value`へ書き込む方式に変更
  - 見た目を保つため、`draw()`を手動実装してcomboウィジェット風（左右の矢印・ラベル/値の左右配置）に描画。litegraphの`LiteGraph.WIDGET_BGCOLOR`等の標準カラー変数を利用し、他のcomboウィジェットとの統一感を維持
  - 表示用ウィジェットが`combo`ではなくなったことで、ドロップダウン内の選択肢もフォルダ込みのフルパスではなく**ファイル名のみ**に変更（可読性向上。フォルダは`LoRA Folder`側で既に絞り込み済みのため）
- **備考**:
  - `lora_picker`という名前はComfyUIの検証やlookupの対象にならない前提（`Select to add LoRA`という名前・表示を一切持たない）。この方式ならウィジェットの種類・名前・表示のいずれで対象を特定していても誤認識されないはず
  - 元のcombo方式にあった「候補が多いときの検索用Filter list」は、独自ポップアップには未実装。litegraphの`ContextMenu`は検索欄を持たないため、ComfyUI標準のFilter listはComfyUI側の独自拡張と判明。実装自体は可能（ポップアップのDOMへ検索用`<input>`を追加し、入力に応じて候補`<div>`の表示/非表示を切り替える）と判断したが、ユーザー判断で現時点では見送り。必要になったら追加実装を検討

---

## タスク: ブラウザリロード時にワイルドカードファイルの新規追加・削除も再スキャンするように変更

- **完了日**: 2026-09-04
- **動作確認**: ⬜未確認（コード修正のみ。ユーザー側で実機確認予定）
- **新規ファイル**: なし
- **修正ファイル**:
  - `js/yoshiaki-wildcard.js` : `load_wildcards()`が叩くエンドポイントを`/yoshiaki/wildcards/list`（再スキャンなし）から`/yoshiaki/wildcards/refresh`（再スキャンしてから一覧を返す）に変更。`Yoshiaki: Refresh Wildcard List`コマンドは`load_wildcards()`を呼ぶだけの実装に簡略化（重複した`/refresh`呼び出しを解消）
- **変更内容**:
  - 以前は「ファイルの中身の変更は即座に反映されるが、ファイルの新規追加・削除は`Yoshiaki: Refresh Wildcard List`コマンド実行かサーバー再起動が必要」という仕様だったが、ユーザーからブラウザリロードだけで新規追加・削除も反映してほしいとの要望があった
  - `load_wildcards()`はブラウザ読み込み時（`js`モジュール評価時）に必ず1回呼ばれるため、ここが叩くエンドポイントを再スキャンありの`/refresh`に変更するだけで、ブラウザリロードのたびに自動でワイルドカードフォルダが再スキャンされるようになる
- **備考**: サーバー側（Python）の変更は無し。`/yoshiaki/wildcards/list`ルート自体は互換性のため残している（現在このJSからは呼ばれていない）

---

## タスク: 「モデルファイルが不足しています」警告を根本解決（LoRA Selected表示欄を新設）

- **完了日**: 2026-09-05
- **動作確認**: ⬜未確認（コード修正のみ。ユーザー側で警告が消えるか実機確認予定）
- **新規ファイル**: なし
- **修正ファイル**:
  - `js/yoshiaki-wildcard.js` : `ComfyWidgets`をimport。`lora_widget`（Select to add LoRA）の`.value`をフォルダ込みのフルパスに戻す（ComfyUIの存在チェックと一致させるため）。代わりに読み取り専用の新規ウィジェット「LoRA Selected」を追加し、そこにファイル名のみの分かりやすい表示を出す。`move_widget_after()`ヘルパーを新設
- **原因**:
  - 前タスクの修正（`node._lora_value`をフルパスに復元する）を試したが警告は消えなかった。これにより、ComfyUIの「モデルファイル不足」チェックは`node._lora_value`のような内部変数ではなく、**ウィジェット自身の`.value`（表示値そのもの）を直接見ている**ことが判明した
  - 「表示はファイル名だけにしたい」という要望と、「ウィジェットの`.value`は実在するフォルダ込みのパスと完全一致していないと警告が出る」というComfyUI側の制約は、ウィジェット1つの値だけでは両立できない
- **変更内容**:
  - `Select to add LoRA`自体の`.value`は常に実在するフォルダ込みのフルパスを返すように戻し、ComfyUIの検証を確実に通すようにした
  - 別途「LoRA Selected」という読み取り専用の表示欄を新設し、そこにファイル名だけの見やすい表示を出すことで、「見やすさ」と「警告が出ない」を両立させた
  - 「LoRA Selected」はワークフロー復元時に誤って上書きされないよう、`.value`のセッターを無効化し、常に`node._lora_value`由来の内容をDOM要素へ直接書き込む方式にした（`lora_widget`のセッターより後の配列位置にあるため、素朴な実装だと復元時に空文字で上書きされてしまう可能性があったため）
- **備考**: この方式なら、ComfyUIの検証ロジックの詳細（保存データの事前スキャンかライブなチェックか）に関わらず確実に警告を回避できるはず。ただし「Select to add LoRA」の直後に新しいウィジェットを追加したため、既存の保存済み`YoshiakiWildcardEncode`ワークフローで`seed`の位置がさらに1つずれる可能性がある（累計5回目の影響）

---

## タスク: リロード後に「モデルファイルが不足しています」警告が出る問題への対応（node._lora_value復元の修正）

- **完了日**: 2026-09-05
- **動作確認**: ⬜未確認（コード修正のみ。ユーザー側で実機確認・警告が消えるか確認予定）
- **新規ファイル**: なし
- **修正ファイル**:
  - `js/yoshiaki-wildcard.js` : `resolve_lora_value()`を新設。`lora_widget`の`value`セッターで、渡された値が`lora_list`内のフルパスと一致すればそのまま、一致しなければ（＝リロード時に渡ってくるファイル名のみの値の場合）`lora_list`からファイル名が一致するフルパスを検索して解決するようにした
- **原因・経緯**:
  - 前タスクで「Select to add LoRA」の表示をフォルダ名なしのファイル名だけにしたところ、ブラウザリロード後にComfyUIの「モデルファイルが不足しています」という警告が出るようになったとの報告があった
  - ワークフロー保存・復元の際、ウィジェットに渡る値は表示用のゲッターが返した値（フォルダ名なしのファイル名）になっており、`node._lora_value`もフォルダ名なしのまま復元されてしまっていた（実際のLoRA一覧はフォルダ込みで管理されているため、ComfyUI側の存在チェックと一致せず警告が出ていたと推測）
  - ユーザーからの提案（「選び直したときと同じ仕組みをリロード時にも適用できないか」）を受けて、セッターに「渡された値がファイル名だけの場合はフルパスを検索して補完する」処理を追加した
- **変更内容**: `node._lora_value`は常にフォルダ込みのフルパスを保持するようになり、表示（ファイル名のみ）はそのまま維持
- **備考**: **警告バナー自体がComfyUIのどの内部処理（保存データの事前スキャンか、読み込み後のライブな値チェックか）に基づいているか未確定のため、この修正で警告が完全に消えるかは実機確認が必要**。`node._lora_value`自体の復元が正しくなる点（LoRA Add/Infoが常に正しいファイルを参照できる点）は確実な改善。警告が消えない場合は、ワークフロー保存時に書き込まれる値自体をフルパスにする、より踏み込んだ対応が別途必要になる

---

## タスク: ワイルドカードファイルのUTF-8フォールバックが機能しない潜在バグを修正

- **完了日**: 2026-09-05
- **動作確認**: ✅済み（`example_jp.txt`という日本語・アクセント付き文字（`日本語のタグ`, `café, naïve`）を含むファイルを実際に作成し、修正後は正しくデコードされることを確認。純ASCIIファイルはエンコーディングの性質上、挙動が変わらないことを確認済み）
- **新規ファイル**: なし
- **修正ファイル**:
  - `modules/yoshiaki_wildcard/wildcards.py` : `load_txt_wildcard()`と`_read_yaml()`で、エンコーディングを試す順序を「ISO-8859-1→UTF-8」から「UTF-8→ISO-8859-1」に入れ替え
- **原因**:
  - 別件（`outfit_variation.txt`の`#21`エラー）の調査中に発見。`open(path, encoding="ISO-8859-1")`は**どんなバイト列でも例外を出さずデコードに成功してしまう**ため、`except UnicodeDecodeError`によるUTF-8への切り替えが実質的に一度も発動しない設計ミスだった
  - 影響: ワイルドカードファイルの中身（ファイル名・フォルダ名ではなく行の内容）に日本語や特殊文字を書いた場合、正しいUTF-8として読まれず文字化けする可能性があった
- **変更内容**: 順序を入れ替え、UTF-8を優先的に試すようにした。UTF-8として不正なバイト列の場合のみISO-8859-1にフォールバックする（本来意図されていた動作）
- **備考**: 今回の`outfit_variation.txt`の件自体は無関係（ユーザーが別の場所にある同名ファイルを編集していたことが原因と判明、機能自体は正常）。今回の修正はその調査中に見つかった別の潜在バグへの対応

---

## タスク: 選択中LoRA名の表示からフォルダパスを除去

- **完了日**: 2026-09-04
- **動作確認**: ⬜未確認（コード修正のみ。ユーザー側で実機確認予定）
- **新規ファイル**: なし
- **修正ファイル**:
  - `js/yoshiaki-wildcard.js` : `lora_basename()`ヘルパーを追加。`Select to add LoRA`コンボの表示（getter）だけをファイル名のみ（フォルダ部分を除去）にし、`node._lora_value`自体はフォルダ込みのフルパスのまま維持
- **変更内容**:
  - 前タスクで「選択中のLoRA名をコンボの表示に反映する」ようにしたところ、`Illustrious/Princess Connect! ReDive/Misora.safetensors`のようにフォルダ込みで表示され見づらいとの指摘があった
  - 表示だけをファイル名部分のみに短縮。`LoRA Add`/`LoRA Info`が実際に使う`node._lora_value`はフォルダ込みのフルパスのまま変更していない（`folder_paths.get_full_path`でのファイル特定に必要なため）
- **備考**: なし

---

## タスク: LoRA選択と実際のプロンプトへの追加を分離（LoRA Addボタンの新設）

- **完了日**: 2026-09-04
- **動作確認**: ⬜未確認（コード修正のみ。ユーザー側で実機確認予定）
- **新規ファイル**: なし
- **修正ファイル**:
  - `js/yoshiaki-wildcard.js` : `lora_widget`の`value`セッターから`wildcard_text`への挿入処理を削除。getterも常に固定ラベルを返す方式から、選択中のLoRA名（`node._lora_value`）をそのまま表示する方式に変更
  - `js/yoshiaki-lora-info.js` : 「LoRA Info」の直下に新しく「LoRA Add」ボタンを追加。押すと、現在選択中のLoRA（`node._lora_value`）を`<lora:名前>`の形で`wildcard_text`へ追加する（区切り文字なしで直接追記する、既存の挙動を踏襲）
- **変更内容**:
  - ユーザーから、LoRA Info機能を「情報を見るためだけ」に使いたいのに、`Select to add LoRA`で選ぶと同時にプロンプトへ`<lora:...>`が追加されてしまい不便との指摘があった
  - `Select to add LoRA`は「どのLoRAを選択中か」を表示・保持するだけにし、実際にテキストへ追加するかどうかは新設の「LoRA Add」ボタンを押したときだけに変更した。これにより、LoRAを選んで「LoRA Info」で内容を確認するだけ（プロンプトには追加しない）という使い方ができるようになった
- **備考**: なし

---

## タスク: リロード後、Wildcard Folder/LoRA Folderの絞り込みが「(no folder)」に戻ってしまう不具合を修正

- **完了日**: 2026-09-04
- **動作確認**: ⬜未確認（コード修正のみ。ユーザー側で実機確認予定）
- **新規ファイル**: なし
- **修正ファイル**:
  - `js/yoshiaki-wildcard.js` : `wildcard_folder_widget`/`lora_folder_widget`の値管理を、`.callback`頼みから`Object.defineProperty`による`value`セッター経由に変更（`node._wildcard_folder`/`node._lora_folder`はこのセッター内でのみ更新するようにした）
- **原因**:
  - `no folder`以外のフォルダを選んだ状態でブラウザをリロードすると、ウィジェット自体の表示（復元された値）は正しいのに、絞り込みに使っている内部変数（`node._wildcard_folder`等）が`nodeCreated`実行時点の値のまま止まってしまい、「(no folder)」の内容が表示され続けていた
  - ComfyUIはワークフロー復元（リロード）時、保存済みウィジェットの値を`.callback`を呼ばずに`widget.value`へ直接代入する。今までは値の更新を`.callback`だけに頼っていたため、復元時にウィジェットの表示は直っても内部変数だけが同期されずに取り残されていた（候補が多いときの検索UIで発生した不具合と同じ根本原因）
  - 同じ値を選び直しても直らなかったのは、値が変化しない選択操作ではLiteGraphが`.callback`（今回のケースでは`.value`の代入自体も）を発火させないため。別のフォルダを選ぶと値が変化して初めて同期されるので正常に見えていた
- **変更内容**: `.value`の読み書きをすべて`Object.defineProperty`のgetter/setter経由にし、ユーザーの手動選択・ComfyUIによる復元のどちらの経路で値が代入されても`node._wildcard_folder`/`node._lora_folder`が必ず同期されるようにした
- **備考**: なし

---

## タスク: LoRA Info初回表示時にCivitai情報を自動取得するように変更

- **完了日**: 2026-09-04
- **動作確認**: ⬜未確認（コード修正のみ。ユーザー側で実機確認予定）
- **新規ファイル**: なし
- **修正ファイル**:
  - `js/yoshiaki-lora-info.js` : `open_lora_info_dialog()`で、そのLoRAのCivitai情報が一度も取得されていない（`hasCivitaiData`も`civitaiError`も無い）場合、「Fetch info from Civitai」ボタンを押させずに自動で`/yoshiaki/lora_info/refresh`を呼ぶように変更。あわせて`render_civitai_cell()`を整理し、取得エラーがキャッシュされている場合にも「Retry」ボタンで再試行できるようにした（従来はエラー文言が出るだけで再試行手段が無かった）
- **変更内容**:
  - ユーザーから、初めて見るLoRAの場合に「Fetch info from Civitai」ボタンを押さないとサンプル画像等が表示されないのが不便で、ダイアログを開いた時点で未取得なら自動取得してほしいとの要望があった
  - 2回目以降（既にCivitai問い合わせ済みでキャッシュがある場合）は、従来通りキャッシュを即座に表示するだけでCivitaiへは再問い合わせしない（無駄な通信を避けるため）。手動での再取得は、成功時は不要、エラー時は新設の「Retry」ボタンから可能
- **備考**: なし

---

## タスク: LoRA Infoダイアログにサンプル画像のプロンプト表示・コピー機能を追加

- **完了日**: 2026-09-04
- **動作確認**: ✅済み（実際のCivitai API応答構造を確認した上で、`_build_info()`が`meta.seed`/`meta.steps`/`meta.cfgScale`/`meta.sampler`/`meta.Model`/`meta.prompt`/`meta.negativePrompt`を正しく抽出できることをスタンドアロンテストで確認。画像がまだ無いフォールバック表示も含む。ComfyUI実機での見た目・コピー動作の確認はユーザー側で実施予定）
- **新規ファイル**: なし
- **修正ファイル**:
  - `modules/yoshiaki_lora_info/lora_info.py` : `_build_info()`の画像情報を、`url`/`type`だけでなく`seed`/`steps`/`cfg`/`sampler`/`model`/`positive`/`negative`（`img.meta`から抽出）まで含むように拡張
  - `js/yoshiaki-lora-info.js` : `render_images()`を全面改修。1枚ずつ縦に並ぶカード形式にし、画像の下にseed等のメタ情報タグ、Positive/Negativeプロンプト（それぞれ個別の「Copy」ボタン付き）を表示するようにした。Civitaiのデータ取得済みでも画像が0件の場合は「(Civitai returned no sample images for this model version)」と明示表示。パネル幅・CSSも画像カード表示に合わせて調整
- **変更内容**:
  - ユーザーから、実装したダイアログでサンプル画像が表示されないとの報告があり、あわせて添付されたCivitai本家ページのスクリーンショット（画像＋seed/steps/cfg/sampler/model＋Positive/Negativeプロンプト＋コピー機能）と同等の表示を追加してほしいとの要望があった
  - 実際のCivitai APIレスポンス（`/api/v1/model-versions/{id}`）を確認し、各画像の`meta`フィールドに`prompt`/`negativePrompt`/`seed`/`steps`/`cfgScale`/`sampler`/`Model`が含まれることを確認した上で、これらを`_build_info()`で抽出するよう拡張
  - 画像そのものの表示（`url`/`type`の取得）は元々のコードでも動作するはずだったため、「表示されない」という報告に対しては、Civitai側がそのモデルバージョンに対して画像を0件返している可能性（NSFW設定等の影響も含む）を考慮し、その場合に理由が分かるようフォールバック文言を追加した
- **備考**: 修正後も画像が表示されない場合は、Civitai側の応答で本当に画像が0件なのか、別の原因（読み込みエラー等）なのかの切り分けが必要なため、ユーザーに実機確認を依頼

---

## タスク: LoRA Infoダイアログのトリガーワード欄が本家より長く見える問題を修正

- **完了日**: 2026-09-04
- **動作確認**: ⬜未確認（コード修正のみ。ユーザー側で実機確認予定）
- **新規ファイル**: なし
- **修正ファイル**:
  - `js/yoshiaki-lora-info.js` : `.yoshiaki-lora-info-words`（トリガーワードのチップ一覧）に`max-height: 220px`と`overflow-y: auto`を追加
- **変更内容**:
  - ユーザーから、実装したLoRA Infoダイアログと本物のrgthree-comfyで同じLoRAを表示した際、こちらの方がトリガーワードが多く表示されているとの報告があった
  - 実際にスクリーンショットで両者を比較したところ、表示されている単語・件数（`1girl (119)`等）はすべて完全一致しており、データ取得ロジックに問題はなかった
  - 原因は表示方法の違い: 本家rgthree-comfyは「Trained Words」欄の高さを固定してその中だけスクロールさせる作りだが、こちらは高さ制限が無くダイアログ全体に全タグをそのまま流し込んでいたため、見た目上「大量にある」ように見えていた
  - トリガーワード一覧の表示エリアに高さ制限とスクロールを追加し、本家と同様のコンパクトな見た目にした
- **備考**: データ取得・マージロジック自体は正しく動作していたことが今回の調査で確認できた

---

## タスク: YoshiakiWildcardEncode に LoRA情報表示ダイアログを追加（rgthree-comfy風・縮小独自実装）

- **完了日**: 2026-09-04
- **動作確認**: ✅済み（`server`/`folder_paths`/`aiohttp`をスタブ化し、実際に`__metadata__`付きの偽`.safetensors`ファイルを生成して検証。①SHA256ハッシュ計算、②埋め込みメタデータからの`ss_tag_frequency`抽出、③Civitai未取得時の情報構築（`hasCivitaiData: false`）、④偽のCivitai応答をマージした場合の情報構築（`baseModel`/`civitaiLink`/トリガーワードの`source: "both"`判定を含む）、⑤メタデータ・Civitai応答それぞれのキャッシュファイルが正しく書き込まれることを確認。実機でのダイアログ表示・実際のCivitai問い合わせ・トリガーワードのコピー動作はユーザー側で実施予定）
- **新規ファイル**:
  - `modules/yoshiaki_lora_info/lora_info.py` : SHA256ハッシュ計算、`.safetensors`埋め込みメタデータの読み取り、Civitai API（`model-versions/by-hash`）への問い合わせ、ハッシュ単位のJSONキャッシュ、`/yoshiaki/lora_info`・`/yoshiaki/lora_info/refresh`サーバールート。[rgthree-comfy](https://github.com/rgthree/rgthree-comfy)（MIT）の`py/server/routes_model_info.py`・`utils_info.py`にある同種機能を参考にしたが、コードは移植せず独自に書き直した縮小版
  - `js/yoshiaki-lora-info.js` : `YoshiakiWildcardEncode`の「Select to add LoRA」の直後に「LoRA Info」ボタンを追加。押すと、そのコンボで最後に選択したLoRA（`node._lora_value`）の情報を独自の簡易ダイアログ（オーバーレイ＋パネル、外部ライブラリ不使用）で表示。トリガーワードは選択トグル可能で「Copy selected」（選択分のみ）と「Copy all」（全件、本家rgthree-comfyには無い追加機能）の2つのコピーボタンを実装
- **修正ファイル**:
  - `__init__.py` : `yoshiaki_lora_info.lora_info`をimportしてサーバールートを登録（ノードではないため`NODE_CLASS_MAPPINGS`には追加しない）
  - `.gitignore` : `modules/yoshiaki_lora_info/cache/`を追加
  - `README.md` : LoRA構文セクションに「LoRA情報表示」の説明を追加
  - `CLAUDE.md` : 「含まれるカスタムノード」セクションに追記（ノードではなく付随機能として区別）
- **変更内容（事前検討でユーザーと合意した設計判断）**:
  - フル機能（rgthree-comfyそのまま）ではなく縮小版として実装。含めたもの: ローカルメタデータ読み取り、Civitai問い合わせ＋キャッシュ、トリガーワード表示・選択・コピー、サンプル画像表示。含めなかったもの: 編集可能なメモ欄、独自の動画再生コントロール（ブラウザ標準の`<video controls>`で代替）、開発者向けメニュー、モデル一覧取得/削除/保存等の管理系API
  - 新規pip依存を避けるため、本家の同期的な`requests`ではなく既存の`aiohttp`で非同期に書き直した
  - キャッシュは本家rgthree-comfyの`<LoRA名>.rgthree-info.json`（LoRA本体の隣、ComfyUI共通の`models/loras/`フォルダに保存）や専用userdataディレクトリとは完全に独立させ、`modules/yoshiaki_lora_info/cache/`にハッシュ単位で保存する設計にした（同一環境に本物のrgthree-comfyが入っていても、互いのキャッシュファイルに一切触れない）
  - 対象は`YoshiakiWildcardEncode`のみ（`YoshiakiWildcardProcessor`はLoRA機能自体が無いため対象外）
- **備考**:
  - 「Select to add LoRA」の直後にボタンウィジェットを挿入したため、既存の保存済み`YoshiakiWildcardEncode`ワークフローで`seed`の位置がさらに1つずれる可能性がある（Wildcard Folder・LoRA Folder追加時と同様の影響で、今回で3回目）
  - ボタンの配置は、ユーザー提示のスクリーンショットで示された位置（LoRA Folder行付近）に近い「Select to add LoRA」の直後とした（rgthree本家のような、コンボ行に埋め込む形のアイコンボタンではなく、独立したボタン行として実装。埋め込み型はLiteGraphの独自ウィジェット描画が必要でより複雑なため、今回は見送り）
  - MITライセンス（本家rgthree-comfy）
  - 配布予定なし、個人利用限定

---

## タスク: ComfyUI-WD14-Tagger(フォーク)を yoshiaki-comfy へ統合(YoshiakiWD14Tagger)

- **完了日**: 2026-09-04
- **動作確認**: ✅済み（ローカル環境に`onnxruntime`/`aiohttp`が無いため、両モジュールと`server.PromptServer`/`comfy.utils`/`folder_paths`をスタブ化した上で、`InferenceSession`を偽の分類結果を返すフェイクに差し替えてエンドツーエンドで検証。①`config.json`から既知モデル一覧11件が読み込めること、②`ortProviders`がCPU限定になっていること、③`.onnx`+`.csv`が揃ったモデルが正しく「インストール済み」と判定されること、④`tag()`が実際に画像リサイズ→CSV解析→閾値フィルタ→`exclude_tags`のワイルドカード除外（`fnmatch`）→character/generalタグ結合→`replace_underscore`まで一連の流れを正しく処理することを確認。実機でのComfyUI起動・モデル自動ダウンロード・実際のONNX推論の確認はユーザー側で実施予定）
- **新規ファイル**:
  - `modules/yoshiaki_wd14tagger/wd14tagger.py` : [Yoshiaki21/ComfyUI-WD14-Tagger](https://github.com/Yoshiaki21/ComfyUI-WD14-Tagger)（本家: [pythongosssss/ComfyUI-WD14-Tagger](https://github.com/pythongosssss/ComfyUI-WD14-Tagger)、MIT）の`wd14tagger.py`を移植。クラス名`WD14Tagger`→`YoshiakiWD14Tagger`、`class_type`を`WD14Tagger|pysssss`→`YoshiakiWD14Tagger`に変更、`CATEGORY`を`image`→`yoshiaki-comfy/LLM`に変更。「右クリックで任意の画像をタグ付け」機能とその`/pysssss/wd14tagger/tag`ルートは未使用のため統合せず削除（詳細は下記備考）
  - `modules/yoshiaki_wd14tagger/helpers.py` : 本家`pysssss.py`のうち実際に使われている機能のみ抜き出して再実装（設定読み込み、モデルダウンロード、非同期呼び出しのラップ、ステータス通知）。レガシーJSインストール機構（`web/extensions/pysssss`へのシンボリックリンク作成等）は、yoshiaki-comfyが既にモダンな`EXTENSION_WEB_DIRS`方式を使っているため移植せず
  - `modules/yoshiaki_wd14tagger/tag_priority.py` : フォーク元からそのまま移植（タグの優先順位並べ替え機能）
  - `modules/yoshiaki_wd14tagger/priority.json` : フォーク元からそのまま移植（優先順位の定義）
  - `modules/yoshiaki_wd14tagger/config.json` : 本家`pysssss.json`から移植。`ortProviders`はフォークの設定（CPU限定）を維持。pysssss固有の`name`/`logging`キーは不要なため削除
  - `modules/yoshiaki_wd14tagger/config.user.json.example` : ローカル設定上書き用のひな型（新規、yoshiaki-wildcard.ini.exampleと同じ考え方）
  - `js/yoshiaki-wd14tagger.js` : 本家`web/js/wd14tagger.js`のうち、モデルダウンロード中の進捗バッジ表示と、実行後の読み取り専用タグ表示のみを移植。「どの画像でも右クリックでタグ付け」というキャンバス全体に影響する`getExtraMenuOptions`パッチは統合せず削除。進捗バッジハンドラも全ノード型ではなく`YoshiakiWD14Tagger`のみに限定するよう整理
- **修正ファイル**:
  - `__init__.py` : `yoshiaki_wd14tagger.wd14tagger`の`NODE_CLASS_MAPPINGS`/`NODE_DISPLAY_NAME_MAPPINGS`を他3パックとマージ。依存チェックに`onnxruntime`を追加
  - `requirements.txt` : `onnxruntime`、`tqdm`を追加
  - `.gitignore` : `modules/yoshiaki_wd14tagger/models/`（ダウンロードしたONNXモデル）と`modules/yoshiaki_wd14tagger/config.user.json`を追加
  - `README.md` : ノード一覧に追加、`Yoshiaki WD14 Tagger`セクション（入出力・独自機能・注意点）を追加、インストール節の依存パッケージ表記を更新、ライセンス節に統合元を追記
  - `CLAUDE.md` : 「含まれるカスタムノード」セクションに追記
- **変更内容（統合前にユーザーと合意した設計判断）**:
  - モデル保存先は、ComfyUI共通の`models/`フォルダではなく拡張機能フォルダ内（`modules/yoshiaki_wd14tagger/models/`）を選択。このノードでしか使わないため
  - 「どの画像でも右クリックでタグ付け」機能（キャンバス上の全ノードの`getExtraMenuOptions`に影響する本家の機能）は未使用のため統合せず削除。ノードとしての通常利用（ワークフロー上に置いて画像→タグを出力）には影響しないことを確認した上で実施
  - `CATEGORY`は`yoshiaki-comfy/LLM`（WD14 Taggerは厳密には画像タグ分類モデルでありLLMではない旨を伝えた上で、ユーザー希望によりこのカテゴリに配置）
- **備考**:
  - フォーク元の3つの独自機能（`exclude_tags`のワイルドカード対応、タグ優先順位並べ替え、CPU限定推論）はすべてそのまま維持
  - MITライセンス（今まで統合した中で唯一ライセンスが明記されているコード）
  - モデル自動ダウンロード（HuggingFaceから数百MB規模）は本家由来の標準動作としてそのまま維持
  - 配布予定なし、個人利用限定

---

## タスク: 画像枚数表示の文言を "N image(s)" から "N images" に変更

- **完了日**: 2026-09-04
- **動作確認**: ✅済み（実機で"5 image(s)"と表示されることを確認済みのユーザーからの表記変更依頼。文字列変更のみのため動作リスクなし）
- **新規ファイル**: なし
- **修正ファイル**:
  - `modules/yoshiaki_loracaption/lora_caption.py` : `image_count`表示文言を`f"{len(images)} image(s)"`→`f"{len(images)} images"`に変更
- **変更内容**: 表記の簡潔化（ユーザー指定）
- **備考**: なし

---

## タスク: image_countウィジェットが表示されないエラーを修正（multiline指定漏れ）

- **完了日**: 2026-09-04
- **動作確認**: ⬜未確認（コード修正のみ。ユーザー側で実機確認予定）
- **新規ファイル**: なし
- **修正ファイル**:
  - `js/yoshiaki-loracaption.js` : `ComfyWidgets["STRING"]`呼び出し時のオプションを`{ multiline: false }`→`{ multiline: true }`に変更。デバッグ用の`console.log`を削除
- **変更内容**:
  - 前タスクの`OUTPUT_NODE = True`追加は正しく機能しており、ブラウザコンソールで`message`に`{text: ["N image(s)"]}`が正しく届いていることを確認できた
  - しかし`widget.inputEl.readOnly = true`の行で`TypeError: widget.inputEl is undefined`が発生していた。原因は`ComfyWidgets["STRING"]`が`multiline: false`（1行）指定のときはLiteGraph標準のcanvas描画のみのテキストウィジェットを返し、`.inputEl`（実DOM要素）を持たないため。`.inputEl`はmultiline指定（複数行、textarea実装）のときのみ生成される仕様だった
  - `multiline: true`に変更して解消
- **備考**: なし

---

## タスク: YoshiakiLoRACaptionLoad の画像枚数表示が空になる不具合を修正（OUTPUT_NODE未設定が原因）

- **完了日**: 2026-09-04
- **動作確認**: ⬜未確認（コード修正のみ。ユーザー側で実機確認予定）
- **新規ファイル**: なし
- **修正ファイル**:
  - `modules/yoshiaki_loracaption/lora_caption.py` : `YoshiakiLoRACaptionLoad`に`OUTPUT_NODE = True`を追加
  - `js/yoshiaki-loracaption.js` : `widget.inputEl.value`も明示的に設定、`setDirtyCanvas`で再描画を強制するよう堅牢化
- **変更内容**:
  - 前タスクでJSを追加したところ、表示欄自体は作られるが中身が空という報告を受けた
  - 原因調査の結果、ComfyUIは`{"ui": {...}}`の中身を、`OUTPUT_NODE = True`が指定されているノード（`SaveImage`や`YoshiakiLoRACaptionSave`等）以外には転送しない可能性が高いと判断。`YoshiakiLoRACaptionLoad`には`OUTPUT_NODE`が未設定だったため、`onExecuted`は呼ばれるがメッセージの中身が空になっていたと推測される
  - `OUTPUT_NODE = True`を追加して対応
- **備考**: 実機確認待ち。これでも解消しない場合は、`api.addEventListener("executed", ...)`で実際のメッセージ内容をログ出力して原因を再調査する

---

## タスク: YoshiakiLoRACaptionLoad の画像枚数表示にJSを追加（ui.textが自動描画されなかったため）

- **完了日**: 2026-09-04
- **動作確認**: ⬜未確認（コード修正のみ。ユーザー側で実機確認予定 — 前タスクで実機確認した際、`ui.text`だけでは画面に何も表示されないことが判明したための対応）
- **新規ファイル**:
  - `js/yoshiaki-loracaption.js` : `YoshiakiLoRACaptionLoad`実行後、読み取り専用のテキストウィジェットを追加/更新して画像枚数を表示する
- **修正ファイル**: なし（`__init__.py`の`EXTENSION_WEB_DIRS`は既に`js/`フォルダ全体を指しているため、ファイル追加のみで反映される）
- **変更内容**:
  - Python側が返す`{"ui": {"text": [...]}}`は、ComfyUIコアが画像プレビュー(`ui.images`)のようには自動描画してくれないことが実機確認で判明
  - ComfyUI-Custom-Scripts の `ShowText` ノードと同じ手法（`nodeType.prototype.onExecuted`をフックし、`ComfyWidgets["STRING"]`で読み取り専用ウィジェットを都度作り直す）で対応
  - `path`ウィジェット（INPUT_TYPESで宣言された唯一のウィジェット）は残し、それより後ろのウィジェット（前回実行時の表示用ウィジェット）だけを毎回クリアしてから新しいものを追加するため、実行を繰り返しても表示が積み重ならない
- **備考**: なし

---

## タスク: YoshiakiLoRACaptionLoad の潜在バグ修正（画像0枚・1枚のケース）

- **完了日**: 2026-09-04
- **動作確認**: ✅済み（スタンドアロンスクリプトで3パターンを検証: ①PNGが1枚も無いフォルダを渡すと明確な`FileNotFoundError`になること、②画像がちょうど1枚のフォルダで`RETURN_TYPES`(3出力)と一致した正しい戻り値になること、③画像が複数枚の既存動作に影響が無いこと。いずれも`ui`の画像枚数表示が正しい値になることも確認。ComfyUI実機での確認はユーザー側で実施予定）
- **新規ファイル**: なし
- **修正ファイル**:
  - `modules/yoshiaki_loracaption/lora_caption.py` : `YoshiakiLoRACaptionLoad.captionload()`を修正
- **変更内容**:
  - **画像0枚（PNGが1枚も無い）の場合**: 拡張子フィルタ後のファイル数チェックを追加し、`FileNotFoundError(f"No PNG images found in path '{path}'.")`を明示的に送出するようにした（修正前は`image1`が未定義のまま参照され、分かりにくい`UnboundLocalError`になっていた）
  - **画像がちょうど1枚の場合**: `if len(images)==1: return (images[0], 1)`という、`RETURN_TYPES`（3出力: Name list, path, Image list）と噛み合わない特殊分岐を削除。1枚でも複数枚でも同じバッチ化ループで処理する統一実装に変更（ループは`images[1:]`が空なら自然に1回も回らないだけなので、1枚のケースも複数枚のケースと同じコードパスで正しく動く）
  - **戻り値の形**: 従来`return text, path, image1, len(images)`と`RETURN_TYPES`(3個)に対して4値returnしていた食い違いを解消。`len(images)`（画像枚数）は他ノードへの出力にはせず、`{"ui": {"text": [...]}, "result": (text, path, image1)}`という ComfyUI標準の「ui表示専用」形式で`YoshiakiLoRACaptionLoad`自身のノード上にのみ表示するようにした（`RETURN_TYPES`は3出力のまま変更なし、既存ワークフローの出力配線に影響なし）
  - ついでに、実質到達不能だった`os.path.ex`という存在しない属性への参照（`if os.path.isdir(image_path) and os.path.ex:`）も、意図を保ったまま`if os.path.isdir(image_path): continue`に修正（今回のリファクタ対象コードに含まれていたため合わせて修正。動作は変わらない）
- **備考**:
  - `ui`によるノード上のテキスト表示が実際にComfyUIのフロントエンドで見えるかは、ComfyUIのバージョンに依存する可能性がある（ユーザーと合意済みの方針: まずJS無しの標準的な`ui`形式で実装し、実機で表示されなければ専用のJSを追加する）。実機での見た目確認が必要
  - 配布予定なし、個人利用限定

---

## タスク: YoshiakiLoRACaptionSave に output_path（保存先分離＋画像コピー）と overwrite（上書き）を追加

- **完了日**: 2026-09-04
- **動作確認**: ✅済み（スタンドアロンスクリプトで4パターンを検証: ①`output_path`未指定時は従来通りの挙動を維持しコピーも発生しないこと、②`output_path`指定時は`.txt`と元画像コピーの両方が新フォルダに書き出され、複数回呼び出しても正しく次のファイルへ進むこと、③`overwrite=True`で`Name list`の順番通りに既存ファイルの中身を実際に上書きできること、④新しい`YoshiakiLoRACaptionSave`インスタンスを作るとカウンターが0にリセットされること。ComfyUI実機でのキュー実行を跨いだインスタンス再生成の確認はユーザー側で実施予定）
- **新規ファイル**: なし
- **修正ファイル**:
  - `modules/yoshiaki_loracaption/lora_caption.py` : `YoshiakiLoRACaptionSave`に`optional`入力`output_path`（STRING, 既定空文字）・`overwrite`（BOOLEAN, 既定False）を追加。`copy_source_image()`メソッドを新設し、`output_path`が`path`と異なる場合に元画像ファイルを`shutil.copy2`でそのままコピー（再エンコードなし）。`__init__`に`self._overwrite_index`カウンターを追加
  - `README.md` : `Yoshiaki LoRA Caption Load / Save`セクションに`output_path`/`overwrite`の説明を追加
  - `CLAUDE.md` : 該当ノードの備考を更新
- **変更内容**:
  - 従来`YoshiakiLoRACaptionSave`は「`.txt`が無い最初のファイル名」を毎回探して1件処理する仕組みで、画像ファイル自体はコピーしていなかった（`path`に`.txt`を書くのみ）
  - `output_path`を空欄のままにすれば完全に従来通りの挙動（画像コピー無し）。指定すると、そのフォルダへ`.txt`と元画像コピーの両方を書き出す設計にし、既存ワークフローへの互換性を確保した
  - `overwrite`のデフォルトはOFF（既存ファイルを残す、ユーザー確定事項）。ONの場合の.txt選択ロジックが技術的な検討事項になった: このノードは画像何枚分もの`text`をComfyUIの`map_node_over_list`機構（`text`がWD14Tagger等のリスト出力に接続されている場合、ComfyUIが画像枚数分Saveノードを自動的に繰り返し呼ぶ）で1件ずつ受け取り、「.txtが無い最初のファイル」という判定だけで「今回はどの画像か」を推測している。`overwrite=True`で単純に「存在を無視して書く」だけにすると毎回同じ1件目を上書きし続けてしまうため、ノードインスタンスの`self._overwrite_index`カウンターを使い、`Name list`の順番通りに1件ずつ進める方式にした
  - 画像コピー側にも同じ`overwrite`設定を適用（OFF:コピー先に同名ファイルがあればスキップ、ON:上書き）
- **備考**:
  - `self._overwrite_index`によるカウンター方式は、「ComfyUIはキュー実行ごとにノードインスタンスを新しく作り直す」という前提に依存している。この前提はComfyUIの一般的な実行モデルとして妥当だが、実機での複数回キュー実行（特に同一ワークフローを続けて何度も投入するケース）での動作確認を推奨
  - ユーザーの実際の利用目的: 同じ画像セットに対し複数のLLMモデルでキャプションを生成し比較する実験用途。「最悪上書きされて消えても問題ない」との実験目的での利用であることを確認済み

---

## タスク: Image-Captioning-in-ComfyUI(フォーク)を yoshiaki-comfy へ統合(YoshiakiLoRACaptionLoad / YoshiakiLoRACaptionSave)

- **完了日**: 2026-09-04
- **動作確認**: ✅済み（`modules/yoshiaki_loracaption/lora_caption.py`を単体importし、`comfy`をスタブ化した上で実際に2枚のPNG画像を生成→`YoshiakiLoRACaptionLoad`で読み込み→`YoshiakiLoRACaptionSave`でprefix付きキャプションを`.txt`保存するまでの一連の動作を確認。ComfyUI実機でのWD14 Tagger連携込みの確認はユーザー側で実施予定）
- **新規ファイル**:
  - `modules/yoshiaki_loracaption/lora_caption.py` : [Yoshiaki21/Image-Captioning-in-ComfyUI](https://github.com/Yoshiaki21/Image-Captioning-in-ComfyUI)（本家: [LarryJane491/Image-Captioning-in-ComfyUI](https://github.com/LarryJane491/Image-Captioning-in-ComfyUI)）の`LoRAcaption.py`を移植。クラス名を`LoRACaptionSave`/`LoRACaptionLoad`→`YoshiakiLoRACaptionSave`/`YoshiakiLoRACaptionLoad`に変更、`CATEGORY`を`LJRE/LORA`→`yoshiaki-comfy/LoRA`に変更、`NODE_CLASS_MAPPINGS`のキーをPascalCase形式に統一、`NODE_DISPLAY_NAME_MAPPINGS`を新規追加（元は空だった）
- **修正ファイル**:
  - `__init__.py` : `yoshiaki_loracaption.lora_caption`の`NODE_CLASS_MAPPINGS`/`NODE_DISPLAY_NAME_MAPPINGS`を他2パックとマージするよう変更
  - `README.md` : ノード一覧に追加、`Yoshiaki LoRA Caption Load / Save`セクション（使い方・ワークフロー図・既知の制約）を追加、ライセンス節に統合元を追記
  - `CLAUDE.md` : 「含まれるカスタムノード」セクションに追記
- **変更内容**:
  - フォーク元（本家からの差分3箇所: `cstr`未import対策、`prefix`空文字対策、`IS_CHANGED`未定義対策、いずれも機能追加ではなくバグ回避パッチ）をGitHub API経由で調査し、本家との差分をdiffで確認した上でそのまま移植
  - 依存関係を確認した結果、標準ライブラリ＋`PIL`/`numpy`（既存の`requirements.txt`でカバー済み）＋ComfyUI本体が提供する`torch`/`comfy`のみで完結しており、他のComfyUIカスタムノードパックへのコード依存はゼロと判断
  - JSファイル（独自フロントエンドUI）は無いため、今回の統合ではPython側のみの追加で完結（既存ワークフローへの互換性リスクなし）
- **備考**:
  - **既知の未修正バグをそのまま移植**: `YoshiakiLoRACaptionLoad.captionload()`は、画像がちょうど1枚のフォルダを渡すと戻り値の要素数が`RETURN_TYPES`(3種)と合わず壊れる（`return (images[0], 1)`のみ返す分岐）。また画像が0枚（PNGが1つも無い）場合は`image1`が未定義のまま参照され`UnboundLocalError`になる別の潜在バグも発見。どちらも本家・フォーク双方に存在する既存バグで、今回の統合では意図的に修正せずそのまま移植した（ユーザーの運用上、画像1枚・0枚のケースが無いため）。修正する場合は別タスクとして対応予定
  - フォーク元・本家ともにOSSライセンスの明記なし（`license: null`）。個人利用・非公開のためリスクは低いが留意事項として記録
  - 配布予定なし、個人利用限定

---

## タスク: LoRA選択にもフォルダ絞り込みを追加

- **完了日**: 2026-09-04
- **動作確認**: ⬜未確認（コード修正のみ。ユーザー側で再確認予定）
- **新規ファイル**: なし
- **修正ファイル**:
  - `js/yoshiaki-wildcard.js` : `YoshiakiWildcardEncode`の「Select to add LoRA」直上に「LoRA Folder」コンボを追加。ワイルドカード側の実装（`get_wildcard_folders`等）を汎用化（`folders_from_items`/`items_in_folder`/`default_folder`/`initial_folder`/`move_widget_above`）し、ワイルドカードとLoRAの両方で共通利用する形にリファクタリング
- **変更内容**:
  - LoRA一覧はワイルドカードと違い専用のサーバーAPIを新設せず、ノード生成時に既にPython側（`folder_paths.get_filename_list("loras")`）から渡されている`lora_widget.options.values`をJS側でそのままスナップショットして使用（サーバー変更なし）
  - フォルダ絞り込みの仕様（全階層フラット列挙・先頭に(no folder)・直下のみ絞り込み・中身のあるフォルダを自動初期選択・localStorageに`yoshiaki-lora-folder:`プレフィックスで記憶)はワイルドカードと同一
  - LoRAファイル名のパス区切り文字はWindows環境で`\`になる可能性があるため、`/`に正規化してから解析するようにした
- **備考**:
  - `Select to add LoRA`の直上に新規ウィジェットを挿入した結果、`YoshiakiWildcardEncode`内でそれより後ろにあるウィジェット（Wildcard Folder・Select to add Wildcard・seed）の配列位置がさらに1つずつ後ろにずれる。前回（Wildcard Folder追加時）に続き**2回目**の位置ずれとなるため、既存の保存済み`YoshiakiWildcardEncode`ワークフローを開いた際は`seed`の値を再度確認・入力し直す必要がある場合がある（ユーザー了承済み）
  - `YoshiakiWildcardProcessor`側はLoRA機能自体を持たないため影響なし

---

## タスク: 候補が多いときの検索一覧UIでワイルドカード/LoRA選択がテキストに挿入されない不具合を修正

- **完了日**: 2026-09-04
- **動作確認**: ⬜未確認（コード修正のみ。ユーザー側で再確認予定）
- **新規ファイル**: なし
- **修正ファイル**:
  - `js/yoshiaki-wildcard.js` : `wildcard_widget`/`lora_widget`の値反映処理を、別立ての`.callback`から`Object.defineProperty`の`value`セッター内に統合
- **変更内容**:
  - 候補が絞り込まれ「Select to add Wildcard」の候補は空でなくなったが、今度は候補を選んでも`wildcard_text`にテキストが追加されない不具合が発生（ユーザー報告、スクリーンショット添付あり）
  - 原因: 「Select to add Wildcard」の候補数が多いため、ComfyUIが検索ボックス付きの一覧UI（"Filter list"）でコンボを描画するようになっており、このUIは選択時に`widget.value`のみを更新し、`widget.callback`を呼び出さない実装だった。テキスト追加処理は`.callback`側にのみ実装していたため反映されなかった
  - `value`のセッター（両UIパターンで確実に呼ばれる）内でテキスト追加処理を直接行うように変更し、`.callback`には依存しない実装にした。同じ構造だった「Select to add LoRA」（`YoshiakiWildcardEncode`）も同様に修正
- **備考**: 候補数が少なかった開発初期の動作確認時は簡易な一覧UIが使われていたため`.callback`でも問題なく動いていたと考えられる。候補数が今後さらに増減しても、この修正後はどちらのUIパターンでも動作する

---

## タスク: フォルダ絞り込み追加後、ワイルドカード選択が効かなくなる不具合を修正

- **完了日**: 2026-09-03
- **動作確認**: ⬜未確認（コード修正のみ。ユーザー側で再確認予定）
- **新規ファイル**: なし
- **修正ファイル**:
  - `js/yoshiaki-wildcard.js` : 「Wildcard Folder」の初期選択を`NO_FOLDER_LABEL`固定から`get_default_folder()`（実際に中身があるフォルダを自動選択、無ければ`NO_FOLDER_LABEL`）に変更
- **変更内容**:
  - 直前のタスクで追加した「Wildcard Folder」フォルダ絞り込み機能で、初期選択を常に「(no folder)」にしていたため、ワイルドカードを全てサブフォルダに置いているユーザー環境では「Select to add Wildcard」の候補が最初から空になり、「選んでもテキストに追加されない」ように見える不具合が発生していた
  - 「(すべて表示)」は追加せず、代わりに「実際に選択肢があるフォルダ」を自動的に初期選択することで解決
- **備考**: `wildcard_widget`のクリック→テキスト追加のロジック自体にバグはなかった（候補が空だったことが原因）

---

## タスク: ワイルドカード選択コンボにフォルダ絞り込みを追加

- **完了日**: 2026-09-03
- **動作確認**: ⬜未確認（コード修正のみ。ComfyUI実機でのフォルダ選択・絞り込み・localStorage永続化の確認はユーザー側で実施予定）
- **新規ファイル**: なし
- **修正ファイル**:
  - `js/yoshiaki-wildcard.js` : 「Select to add Wildcard」直上に「Wildcard Folder」コンボを追加。フォルダ一覧は`wildcards_list`から全階層のフォルダパスをJS側でフラット抽出（サーバー側の変更は不要）。既存の「Select to add Wildcard」「Select to add LoRA」の参照も配列インデックスから`widget.name`によるlookupに変更
- **変更内容**:
  - ワイルドカードファイルが増えて「Select to add Wildcard」の選択肢が探しにくくなった問題に対応
  - 「Wildcard Folder」で選んだフォルダの**直下**にあるワイルドカードのみが「Select to add Wildcard」の候補になる（サブフォルダの中身は含まない。深い階層を見たい場合はその階層自体をフォルダ一覧から選ぶ）
  - フォルダ一覧の先頭は常に「(no folder)」（サブフォルダに属さないワイルドカードを絞り込む選択肢）で固定。「(すべて表示)」のような選択肢は無し（絞り込みが目的のため）
  - 選択したフォルダは`localStorage`にノードID単位で保存し、ページ再読み込み後も復元（ワークフローJSON自体には保存しない）
  - `YoshiakiWildcardProcessor` / `YoshiakiWildcardEncode` の両方に適用
- **備考**:
  - Python側（`INPUT_TYPES`、サーバールート）は一切変更していない。新しいウィジェットは`nodeCreated`時にJS側で動的追加し、ワークフロー保存データには意味を持たせていない（folderの実体はlocalStorage）
  - **`YoshiakiWildcardEncode`のみ既存の保存済みワークフローに影響の可能性あり**: 新ウィジェットを「Select to add LoRA」と「Select to add Wildcard」の間に挿入する都合上、それより後ろにある`seed`ウィジェットの配列位置が1つずれる。ComfyUIは`widgets_values`をウィジェット定義順（配列インデックス）で復元するため、本更新後に古い`YoshiakiWildcardEncode`ワークフローを開くと`seed`の値が意図しないものになっている可能性がある（実行が壊れるわけではなく、`seed`欄を目視確認・再入力すれば解消）。`YoshiakiWildcardProcessor`は`seed`が新ウィジェットより前に位置するため影響なし

---

## タスク: YoshiakiLLMCaptionGenerator の CATEGORY を yoshiaki-comfy 配下に統一

- **完了日**: 2026-09-03
- **動作確認**: ⬜未確認（文字列変更のみ。ComfyUI実機でのカテゴリ表示確認は未実施）
- **新規ファイル**: なし
- **修正ファイル**:
  - `modules/yoshiaki_llm/llm_caption_node.py` : `CATEGORY`を`"LLM"`→`"yoshiaki-comfy/LLM"`に変更
  - `CLAUDE.md` : 上記変更に合わせて記載を修正
- **変更内容**:
  - `YoshiakiWildcardProcessor`/`YoshiakiWildcardEncode`の`CATEGORY`（`yoshiaki-comfy/Prompt`）と揃え、ノード一覧で`yoshiaki-comfy`配下にまとまって表示されるようにした
- **備考**: なし

---

## タスク: ComfyUI-LLM-Tagger を yoshiaki-comfy へ統合（YoshiakiLLMCaptionGenerator）

- **完了日**: 2026-09-03
- **動作確認**: ✅済み（`modules/yoshiaki_llm/llm_caption_node.py`を単体importし、`INPUT_TYPES()`実行時にWD14タグ用のsystem_promptsファイル一覧が正しく読めること、および実際にLemonade Server（LAN上）へ接続してモデル一覧を取得できることを確認。ComfyUI実機での画像入力込みの動作確認は未実施）
- **新規ファイル**:
  - `modules/yoshiaki_llm/llm_caption_node.py` : 元`ComfyUI-LLM-Tagger`の`llm_caption_node.py`を移植。クラス名を`LLMCaptionGenerator`→`YoshiakiLLMCaptionGenerator`に変更（ログ出力中の全プレフィックス文字列も含め置換）、`CATEGORY`を`Image-Captioning-in`→`LLM`に変更、末尾に`NODE_CLASS_MAPPINGS`/`NODE_DISPLAY_NAME_MAPPINGS`を追加
  - `modules/yoshiaki_llm/system_prompts/caption_tags_only.txt` : 元リポジトリからそのまま移植
  - `modules/yoshiaki_llm/system_prompts/caption_text_only.txt` : 元リポジトリからそのまま移植
  - `docs/yoshiaki/tasks_done.LLM.md` : 元`ComfyUI-LLM-Tagger`の`docs/yoshiaki/tasks_done.md`をそのまま保存（本体のtasks_done.mdには統合せず、別ファイルとして参照用）
  - `docs/yoshiaki/LLM_Caption_Node_指示書.md` : 元リポジトリの詳細仕様書をそのまま保存
- **修正ファイル**:
  - `__init__.py` : `yoshiaki_wildcard.nodes`と`yoshiaki_llm.llm_caption_node`の両方の`NODE_CLASS_MAPPINGS`/`NODE_DISPLAY_NAME_MAPPINGS`をマージして公開するよう変更
  - `requirements.txt` : `Pillow`を追加（`llm_caption_node.py`が画像処理に使用。numpy/pyyamlは既存）
  - `.gitignore` : `modules/yoshiaki_llm/logs/`（実行時ログ出力先）を追加
  - `README.md` : ノード一覧に追加、`Yoshiaki-LLMCaptionGenerator`セクション（入出力・仕組み・前提条件）を追加、インストール節の依存パッケージ表記を更新、ライセンス節に統合元リポジトリを追記
  - `CLAUDE.md` : 「含まれるカスタムノード」セクションに追記
- **変更内容**:
  - [github.com/Yoshiaki21/ComfyUI-LLM-Tagger](https://github.com/Yoshiaki21/ComfyUI-LLM-Tagger)（画像+WD14タグをローカルLLM「Lemonade Server」に渡してタグ補正・キャプション生成するノード、単一ファイル1254行）をGitHub API経由で取得・調査
  - 依存関係を確認した結果、標準ライブラリ＋numpy＋Pillowのみで完結しており、他のComfyUIカスタムノードパックへのコード依存はゼロ（README記載の「WD14 Taggerと組み合わせて使う」はワークフロー上の運用であり、コード上のimport依存ではないことを確認）と判断し、そのまま`modules/yoshiaki_llm/`として統合
- **備考**:
  - デフォルトの接続先（Lemonade Server）はローカルLAN内の固定IPが設定されているため、別環境で使う場合は`lemonade_host`/`lemonade_port`ウィジェットの変更が必要
  - 元リポジトリ`ComfyUI-LLM-Tagger`は統合後アーカイブ予定（削除ではなく読み取り専用化。ユーザー判断待ち）
  - 配布予定なし、個人利用限定

---

## タスク: README.md 作成

- **完了日**: 2026-09-02
- **動作確認**: ✅済み（記載したワイルドカード構文例をスタブ環境で実際に`process()`に通し、説明と実挙動が一致することを確認）
- **新規ファイル**:
  - `README.md` : GitHubリポジトリ表示用。含まれるノード一覧、`YoshiakiWildcardProcessor`/`YoshiakiWildcardEncode`の入出力・LoRA構文・`mode`挙動・ワイルドカード構文リファレンス・設定ファイルの使い方・インストール手順を記載
- **修正ファイル**: なし
- **変更内容**:
  - ワイルドカード構文（`__name__`, `__name#N__`固定行, `{a|b}`, 重み付け`{2::a|1::b}`, 複数選択`{2$$a|b|c}`/範囲/区切り文字指定, 繰り返し`N#__name__`, YAMLネストキー）をそれぞれ実際に解決させて検証しながら記載
- **備考**:
  - 検証の過程で、繰り返し構文`N#__name__`は**単体で書いた場合**は3回分の独立抽選結果を`|`で連結したテキストになり（「1つに絞られる」わけではない）、**`{}`で囲んだ場合**（`{N#__name__}`）にのみその中から1つを選ぶ挙動になることが判明。README初稿の説明が誤っていたため修正した

---

## タスク: yoshiaki-wildcard.ini のひな型ファイル追加

- **完了日**: 2026-09-02
- **動作確認**: ✅済み（`configparser`で`.example`ファイルが問題なくパースできることを確認）
- **新規ファイル**:
  - `yoshiaki-wildcard.ini.example` : `yoshiaki-wildcard.ini`のひな型。`custom_wildcards`キーの書き方をコメントで説明
- **修正ファイル**: なし
- **変更内容**:
  - `yoshiaki-wildcard.ini`は`.gitignore`対象かつ未作成時はデフォルト値で動くため、設定ファイルの書き方が分かるようにexampleファイルを追加
  - 使い方: `yoshiaki-wildcard.ini.example`を`yoshiaki-wildcard.ini`にコピーして`custom_wildcards`にパスを記入
- **備考**: なし

---

## タスク: YoshiakiWildcardProcessor / YoshiakiWildcardEncode ノードパックの新規作成

- **完了日**: 2026-09-02
- **動作確認**: ⬜未確認（コード生成のみ。実機ComfyUIでの動作確認はユーザー側で実施予定）
- **新規ファイル**:
  - `__init__.py` : ComfyUIエントリポイント（NODE_CLASS_MAPPINGS登録、EXTENSION_WEB_DIRS登録）
  - `requirements.txt` : pyyaml, numpy
  - `modules/yoshiaki_wildcard/config.py` : `yoshiaki-wildcard.ini`の`custom_wildcards`設定読み込み
  - `modules/yoshiaki_wildcard/wildcards.py` : ワイルドカード解決本体ロジック（`process`, `process_with_loras`等）
  - `modules/yoshiaki_wildcard/nodes.py` : `YoshiakiWildcardProcessor`/`YoshiakiWildcardEncode`ノード定義
  - `modules/yoshiaki_wildcard/server.py` : `/yoshiaki/wildcards/list`・`/yoshiaki/wildcards/refresh`ルートと、`populate`モードの実行前自動生成onpromptフック
  - `js/yoshiaki-wildcard.js` : ワイルドカード/LoRA選択コンボボックス、mode切り替えのフロントエンド挙動
  - `wildcards/example.txt` : 動作確認用のサンプルワイルドカードファイル
- **修正ファイル**:
  - `.gitignore` : `/yoshiaki-wildcard.ini`（環境依存のカスタムパス設定）を追加
  - `CLAUDE.md` : 「含まれるカスタムノード」セクションに本ノードの説明を追記
- **変更内容**:
  - ComfyUI-Impact-Pack ([D:\GitHub_data\ComfyUI-Impact-Pack](../../../ComfyUI-Impact-Pack)) の`ImpactWildcardProcessor`/`ImpactWildcardEncode`を調査し、実際に必要なロジック（`impact/wildcards.py`のワイルドカード展開・LoRA適用部分のみ）を特定
  - segment-anything/sam2/piexif/opencv/scikit-image等、他ノード群のためだけの重い依存を排除し、pip依存を`pyyaml`と`numpy`のみに削減
  - ノード名衝突を避けるため`class_type`を`YoshiakiWildcardProcessor`/`YoshiakiWildcardEncode`に変更、Pythonパッケージ名も`yoshiaki_wildcard`（元は`impact`）に変更、サーバールートも`/yoshiaki/wildcards/*`（元は`/impact/wildcards/*`）に変更し、元のImpact-Packと同一ComfyUI環境に共存インストール可能な設計にした
  - ユーザーとの相談の結果、以下の仕様で実装：
    - ワイルドカードのキャッシュ機構は撤廃し、常にディスクから再読込（no-cache固定、設定項目なし）
    - `populate`モードの実行前自動生成（サーバーフック＋JS連携）は元と同じ使い勝手で移植
    - LoRA構文（`<lora:...>`）は維持するが、Inspire Pack LBW連携・nunchaku専用ローダー連携は未実装（不要のため意図的に省略）
    - ワイルドカードファイルの場所は`custom_wildcards`設定（`yoshiaki-wildcard.ini`）で切り替え可能な仕組みを踏襲。デフォルトはパック内`wildcards/`フォルダの空状態とし、既存Impact-Packのwildcardsフォルダとは独立させた
- **備考**:
  - GPLv3ライセンスのComfyUI-Impact-Packからの派生コードを含むが、配布予定はなく個人利用限定
  - 実機でのComfyUI起動・ワイルドカード解決・LoRA適用・populateモードのUI動作は未検証。custom_nodesフォルダへの配置（シンボリックリンク等）を含め、動作確認はユーザー側で実施予定

---
