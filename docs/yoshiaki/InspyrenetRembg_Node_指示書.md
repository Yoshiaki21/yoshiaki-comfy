# Inspyrenet背景除去ノード 組み込み指示書

2026-12-30 · よしあき

## 1. 概要

ComfyUI-Inspyrenet-Rembg が依存パッケージの衝突で読み込めなくなったため、必要な推論コードだけを取り込み、yoshiaki-comfy の1ノードとして作り直す。

- 追加先：[yoshiaki-comfy](https://github.com/Yoshiaki21/yoshiaki-comfy)。本家のフォークは作らない
- 作業ブランチ：`feature/inspyrenet-rembg`。`main` へのマージは、よしあきの実機確認が終わってから行う
- リポジトリ直下の `CLAUDE.md` の規約に従う。本書と食い違う場合は `CLAUDE.md` を優先し、報告する
- モジュール：`modules/yoshiaki_inspyrenet/`
- `class_type`：`YoshiakiInspyrenetRembg`
- 表示名：`Yoshiaki Inspyrenet Rembg`
- `CATEGORY`：`yoshiaki-comfy/image`
- 本書は `docs/yoshiaki/InspyrenetRembg_Node_指示書.md` として保存する

### 実行環境（起動ログより）

ComfyUI 0.50.0 / Python 3.12.3 / torch 2.13.0+rocm10.1.0 / Radeon 8060S（gfx1151）/ podmanコンテナ（本体 `/app`、venv `/opt/venv`）

### 参照コード

`inspyrenet_reference.zip` に、動作確認済みの実装一式を入れてある。**ゼロから書かず、これを土台にする。**

| 中身 | 内容 |
| --- | --- |
| `modules/yoshiaki_inspyrenet/` | ノード本体と推論コード。そのまま `modules/` に置ける |
| `verify/` | 元ノードの出力との比較スクリプト。リポジトリには入れない |

取り込み元（どちらもMIT）：

- plemeri/transparent-background `6860e05`
- john-mnz/ComfyUI-Inspyrenet-Rembg `87ac452`

## 2. 原因（背景情報）

- `albumentations` と後継の `albumentationsx` が、同じ `albumentations` フォルダに入って上書きし合っている
- 中身は `albumentationsx` なのに `albucore` が古く、`cannot import name 'median_blur' from 'albucore'` で止まる
- 元ノードの処理では `albumentations` を実際には使っていない。importされるだけで落ちている

そのため、次のパッケージは**このノードで使わない（importもしない）**：
`transparent_background`、`albumentations`、`albumentationsx`、`albucore`、`cv2`、`kornia`、`timm`、`easydict`、`wget`、`gdown`

## 3. ノード仕様

元の通常版とAdvancedを1ノードにまとめる。

### 入力

| 順 | 名前 | 型 | 既定値・範囲 | 説明 |
| --- | --- | --- | --- | --- |
| 1 | `image` | IMAGE | — | RGBAが来たらアルファを捨ててRGBとして処理する |
| 2 | `use_threshold` | BOOLEAN | False | False＝元の通常版、True＝元のAdvanced |
| 3 | `threshold` | FLOAT | 0.5（0〜1、step 0.01） | `use_threshold` がTrueのときだけ使う |

元ノードの `torchscript_jit` は付けない（torch 2.16.0 で `torch.jit.load` / `trace` が無くなっているため）。

### 出力

| 名前 | 型 | 説明 |
| --- | --- | --- |
| IMAGE | IMAGE | RGBA（4チャンネル）。元ノードと同じ |
| MASK | MASK | アルファと同じ値。被写体が1 |

### 処理

1. 画像を1枚ずつ、PILのBILINEARで1024×1024に縮小・拡大する
2. ImageNetの平均・標準偏差で正規化し、float32で推論する
3. 結果を元のサイズに戻してアルファにする
4. `use_threshold` がFalse：`pymatting` の `estimate_foreground_ml` で前景色を補正する
5. `use_threshold` がTrue：アルファをしきい値で0/1にする。前景色の補正はしない

## 4. 変えてはいけない点

| 項目 | 理由 |
| --- | --- |
| バッチでも1枚ずつ推論する | モデル出力の正規化がテンソル全体の最小・最大を使うため、まとめると他の画像の影響を受ける |
| 縮小・拡大はPILのBILINEAR | torchの補間に変えると、元ノードと結果が変わる |
| `load_models_gpu(..., force_full_load=True)` | モデルが `comfy.ops` を使っておらず、部分ロードに対応できない |
| `ImagePyramid.kernel` は `persistent=False` のバッファ | GPUへ一緒に移動させつつ、重みの `strict=True` 読み込みを通すため |
| `pymatting` は関数内でimport | 依存のnumbaのimportが重く、ComfyUIの起動を遅くしないため |

## 5. モデルの重み

- ファイル：`ckpt_base.pth`（約367MB、md5 `d692e3dd5fa1b9658949d452bebf1cda`）
- フォルダ種別 `inspyrenet` として `folder_paths` に登録する
- 探す順番：
  1. `inspyrenet` に登録されたフォルダ（`extra_model_paths.yaml` の指定が先、次に `models/inspyrenet/`）
  2. 元ノードが保存した `~/.transparent-background/`
- 見つからなければ、1の先頭のフォルダへ初回実行時に自動ダウンロードする。`.part` に書き、md5が合ったときだけ正式な名前にする
- モデルは一度読んだら保持し、VRAMの出し入れはComfyUIに任せる

コンテナを作り直しても重みが残るように、`extra_model_paths.yaml` の `/models` を指している項目に次の1行を足す。これはリポジトリ外なので、**Claude Codeは変更せず、READMEに手順として書く。**

```yaml
    inspyrenet: inspyrenet
```

## 6. リポジトリの変更

| ファイル | 変更内容 |
| --- | --- |
| `modules/yoshiaki_inspyrenet/` | 参照コードを配置（LICENSE 2ファイルを含む） |
| `__init__.py` | 下記の登録処理を追加 |
| `requirements.txt` | `pymatting` を追加 |
| `CLAUDE.md` | 「含まれるカスタムノード」に追記。4章の内容を備考に入れる |
| `README.md` | ノード一覧、使い方、重みの置き場所、ライセンス欄に追記 |
| `docs/yoshiaki/tasks_done.md` | 履歴を追記。実機確認前は「⬜未確認」 |

`__init__.py` はJXLノードと同じく、失敗してもこのノードだけが無効になる形にする。

```python
# YoshiakiInspyrenetRembg: a failure here must not stop the rest of the pack.
try:
    from yoshiaki_inspyrenet.nodes import (  # noqa: E402
        NODE_CLASS_MAPPINGS as _INSPYRENET_NODE_CLASS_MAPPINGS,
        NODE_DISPLAY_NAME_MAPPINGS as _INSPYRENET_NODE_DISPLAY_NAME_MAPPINGS,
    )
except Exception as e:
    logging.exception(f"[yoshiaki-comfy] YoshiakiInspyrenetRembg disabled: {e} (pip install pymatting)")
    _INSPYRENET_NODE_CLASS_MAPPINGS, _INSPYRENET_NODE_DISPLAY_NAME_MAPPINGS = {}, {}
```

`NODE_CLASS_MAPPINGS` と `NODE_DISPLAY_NAME_MAPPINGS` の末尾にも、それぞれ展開を1行足す。

## 7. 作業手順

1. ブランチを作り、参照コードを配置する
2. 6章の変更を行う
3. `verify.py` を実行する

   ```bash
   /opt/venv/bin/python verify.py /app /app/custom_nodes/yoshiaki-comfy/modules
   ```

4. ComfyUIを再起動し、起動ログを確認する
5. 結果を報告し、よしあきの実機確認を待つ

コンテナに入れない環境で作業している場合は、3と4のコマンドを提示して、よしあきに実行を依頼する。

## 8. 受け入れ条件

### 確認済み（ComfyUI 0.50.0のコード上、CPU、Python 3.13、torch 2.16.0、テスト画像）

- 元の通常版・Advancedとの差が0
- バッチ2枚の結果が、1枚ずつの結果と一致
- RGBA入力で落ちない
- `albumentationsx` と `albucore` が衝突した環境でも読み込める
- 6章の `__init__.py` の変更を入れた状態で、yoshiaki-comfy がエラーなく読み込まれる

### 未確認（今回確認すること）

- [ ] ログと同じコンテナで、yoshiaki-comfy 全体がエラーなく読み込まれる
- [ ] 既存のyoshiaki-comfyノードがすべて残っている
- [ ] Radeon 8060S（ROCm）で推論できる
- [ ] `verify.py` の差が小さい。GPUでは0にならなくてよい（目安：softのalpha平均1以下）。大きい場合は `--cpu` の結果と比べて報告する
- [ ] 2回目の実行で重みを読み直さない（`InSPyReNet: loaded` のログが1回だけ）
- [ ] 画像生成モデルと続けて使っても、デバイス不一致のエラーが出ない
- [ ] 重みがない状態から自動ダウンロードできる
- [ ] 実際のアニメ絵で、髪などの細部に問題がない（よしあきが目視）
- [ ] `YoshiakiSaveImageJXL` につないで透過が保存される

## 9. 切り替え（実機確認後）

1. 既存ワークフローの `InspyrenetRembg` / `InspyrenetRembgAdvanced` を新ノードに差し替える（名前が違うので自動では置き換わらない）
2. `main` にマージする
3. `custom_nodes/comfyui-inspyrenet-rembg` を削除する（よしあきが行う）

## 10. 対象外

- `fast` / `base-nightly` モード、動的リサイズ、背景色の合成
- `albumentations` / `albumentationsx` の衝突そのものの解消
