import configparser
import datetime
import http.client
import json
import os
import re
import time
import urllib.error
import urllib.request

# llama_host / llama_port ウィジェットの既定値であると同時に、
# INPUT_TYPES がモデル一覧を取りに行く先でもある。INPUT_TYPES はクラスメソッドで
# ノード個別のウィジェット値を見られないため、**ここを実在するサーバーに向けておかないと**
# ComfyUI起動時・ブラウザF5時のモデル一覧取得が必ず失敗し、`model` コンボが
# FALLBACK_MODEL_LABEL 1件だけになる（ノードごとの正しい一覧は js/yoshiaki-llm.js の
# 再取得で入るが、それまでは空振りし、ログにも接続エラーが並ぶ）。
# 2026-09-19: Lemonade Server(13305) から llama-server(8080) へ移行したため既定値を変更。
DEFAULT_LLAMA_HOST = "192.168.85.57"
DEFAULT_LLAMA_PORT = 8080

# 最後にモデル一覧の取得へ成功した接続先の記録先（2026-09-19 追加）。
# INPUT_TYPES はノード個別のウィジェット値を見られないため、ここに残した値を次回以降使い、
# 無ければ上の DEFAULT_LLAMA_* へフォールバックする（resolve_startup_server 参照）。
#
# yoshiaki-wildcard.ini と同居させず別ファイルにしているのは、あちらが手書きの設定ファイルで、
# configparser で書き戻すとユーザーが書いたコメント行が消えてしまうため
# （実測: ヘッダのコメントが消え、インラインコメントは値へ混入する）。
# こちらは毎回テンプレートごと上書きする自動生成ファイルとして扱う。
LAST_SERVER_INI_PATH = os.path.abspath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "yoshiaki-llm.ini"))
LAST_SERVER_INI_SECTION = "default"
LAST_SERVER_INI_HEADER = (
    "# yoshiaki-comfy が自動生成するファイルです。\n"
    "# 手動で編集しても、次にモデル一覧の再取得が成功した時点で上書きされます。\n"
    "# ComfyUI起動時・ブラウザF5時・キュー投入時に INPUT_TYPES が参照する接続先を記録します。\n"
    "# api_key は平文で残さないため意図的に保存していません。\n"
)
# 名前付きサーバー一覧（2026-12-10 追加）。手書きファイルで、ノードからは書き戻さない
# （自動生成の yoshiaki-llm.ini と分けているのは上と同じ理由）。1行1サーバーで
# "host:port 名前"。# で始まる行と空行は無視する。read_named_servers 参照。
NAMED_SERVERS_PATH = os.path.abspath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "yoshiaki-llm-servers.txt"))
# llama_server コンボの「名前を使わず llama_host / llama_port をそのまま使う」選択肢
MANUAL_SERVER_LABEL = "(manual)"
MODELS_FETCH_TIMEOUT_SEC = 3
FALLBACK_MODEL_LABEL = "(llama-server unavailable - check host/port)"

# system_prompts系フォルダはノードごとに分離する。
# キャプションノード用（既存のパスをそのまま維持）と翻訳ノード用（新規）の2つ。
SYSTEM_PROMPTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "system_prompts")
TRANSLATION_SYSTEM_PROMPTS_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "system_prompts_translate"
)
FALLBACK_SYSTEM_PROMPT_LABEL = "(no .txt files found in system_prompts/)"

# 4.1 output_mode はウィジェットではなく、プロンプトファイル1行目のメタデータ行から判定する
#     例: <!-- output_mode: both -->
OUTPUT_MODE_HEADER_PATTERN = re.compile(r"^\s*<!--\s*output_mode\s*:\s*([A-Za-z_]+)\s*-->\s*$")
# ノードごとに許可する output_mode が異なるため、呼び出し側が valid_modes を指定する
# （parse_system_prompt_file 参照）。
CAPTION_OUTPUT_MODES = ("tags_only", "caption_only", "both")
TRANSLATION_OUTPUT_MODES = ("prompt_translation",)
# 4.1 メタデータ行が無い／値が不正なファイルを選択したときのログ・スキップ理由
INVALID_PROMPT_FILE_REASON = "missing_or_invalid_output_mode_header"
REASON_INVALID_PROMPT_FILE = "invalid_prompt_file"

# 5.3 top_p はリクエストに含めない（2026-11-22）。サーバー側の設定（llama-server の
# presets.ini 等）の値をそのまま使わせるため。以前は内部固定値 1.0 を常に送っていた。

# 13.5 リクエストはストリーミングで送る。
# Lemonade Server は「クライアントへ書き込む際に接続をポーリングする」実装（v11.7.0 PR #3133）
# のため、非ストリーミングだと生成フェーズでの切断がサーバーへ伝わらず、打ち切ったはずの生成が
# 最後まで走り続ける（実機で 4/4 再現。stream=True では 4/4 即解放）。
CHAT_COMPLETIONS_PATH = "/v1/chat/completions"
SSE_DATA_PREFIX = "data:"
SSE_DONE_MARKER = "[DONE]"
# HTTPエラー時に読み取る本文の上限
MAX_ERROR_BODY_BYTES = 2048

# 6章 出力パース
# 実機の Lemonade Server は thinking を message.reasoning_content に分離して返し、
# content にはインラインの <think> を含めない（2026-08-23 実機再確認）。
# ただし <think> をインラインで返すサーバー／モデルもあるため、保険として除去処理は残す。
THINK_CLOSE_TAG = "</think>"
# 6.2 これより短い応答は「応答不正」とみなす（タグ1個の最短ケースを潰さない範囲で設定）
MIN_VALID_RESPONSE_CHARS = 4

# 7章 エラーハンドリング・リトライ・ログ
# 7.1 接続失敗／タイムアウト／パース失敗を同一カウンタで最大 max_retries 回試行する。
# 回数は 2.1 の max_retries ウィジェットで指定する（初回送信を含む総試行回数）。
# 下限1はリトライなし（初回失敗で即スキップ）、上限は暴走時の待ち時間が膨らむのを防ぐため10。
DEFAULT_MAX_RETRIES = 3
MIN_MAX_RETRIES = 1
MAX_MAX_RETRIES = 10
ERROR_LOG_FILENAME = "error.log"
FULL_LOG_FILENAME = "log.log"
# log_prompt が ON のときだけ書き出す、LLMへの送信内容と生応答の記録
PROMPT_LOG_FILENAME = "prompt.log"
# prompt.log の多行本文につけるインデント（行指向のログと混ざらないようにする）
PROMPT_LOG_INDENT = "    "
# 7.3 ログのタイムスタンプ書式
LOG_TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S"

# 13章 Thinkモード暴走対策
# 13.1 タイムアウト時にサーバー側の生成を明示的に中断させるキャンセルAPIのパス。
# 【2026-08-23 実サーバー調査結果】Lemonade Server 11.5.0 にはキャンセル用エンドポイントが
# 存在しない（/openapi.json /docs は404。/api/v1 配下の halt / stop / cancel / abort /
# interrupt / terminate / kill / requests / generate-stop、および OpenAI Responses API 形式の
# /responses/{id}/cancel、DELETE /chat/completions/{id} をすべて確認し全て404）。
# 唯一 POST /api/v1/unload が200を返すが、これはモデル自体をアンロードするため
# 他の処理・他の利用者にも影響し、キャンセル用途には使えない。
# → 空文字の間はキャンセル呼び出しをスキップする。将来サーバーが対応したらここにパスを設定するだけでよい
#    （例: "/api/v1/cancel"）。リクエストのボディは {"request_id": ...} で送る。
LEMONADE_CANCEL_PATH = ""
CANCEL_TIMEOUT_SEC = 5

# 7.1 / 6.3 リトライ対象の失敗分類
REASON_CONNECTION = "connection"
REASON_TIMEOUT = "timeout"
REASON_PARSE_LENGTH = "parse_length"
REASON_PARSE_FORMAT = "parse_format"
# 13.2 の縮小方向の調整を適用する分類（それ以外はパラメータを据え置く）
SHRINK_REASONS = (REASON_TIMEOUT, REASON_PARSE_FORMAT)

# 13.2 リトライ時のパラメータ調整。ウィジェットには公開しない。
# 2回目は max_tokens 半分・temperature +0.2、3回目は 1/4・+0.4。下限/上限でクリップする。
#
# 【max_retries 対応：案B（計算式への一般化）を採用】
# 旧実装は3行固定のテーブル（scale 1.0/0.5/0.25、delta 0.0/0.2/0.4）だったが、
# max_retries が3を超えると4回目以降の行が無い。案A（3回目の調整幅を据え置いて繰り返す）
# ではなく案B（計算式）を採用した。理由は、テーブルの値がもともと「半分ずつ縮小・+0.2ずつ上昇」
# という規則そのものであり、式にすれば試行回数が何回になっても同じ規則で延長できるため。
#   max_tokens  = ウィジェット設定値 * RETRY_MAX_TOKENS_SHRINK_RATIO ** (試行回数-1)
#   temperature = min(上限, ウィジェット設定値 + RETRY_TEMPERATURE_STEP * (試行回数-1))
# 試行1〜3の結果は旧テーブルと完全に一致する（1.0 / 0.5 / 0.25、+0.0 / +0.2 / +0.4）。
# 下限（RETRY_MAX_TOKENS_FLOOR）と上限（RETRY_TEMPERATURE_CEILING）は既存の定数のまま据え置き、
# 4回目以降は下限テーブル末尾の値（256）と temperature 上限（1.0）でクリップされ続ける。
RETRY_MAX_TOKENS_SHRINK_RATIO = 0.5
RETRY_MAX_TOKENS_FLOOR = (0, 512, 256)
RETRY_TEMPERATURE_STEP = 0.2
RETRY_TEMPERATURE_CEILING = 1.0

# 13.6 parse_length（finish_reason=="length"）時は max_tokens を直前の2倍にして再試行する
RETRY_MAX_TOKENS_GROWTH = 2
# 13.6.1 クランプ後もこれを下回らせない
MIN_MAX_TOKENS = 256
# 13.6.1 プロンプト側トークン数の概算。usage.prompt_tokens が取れる場合はそちらを優先する
CHARS_PER_TOKEN_ESTIMATE = 4
IMAGE_PROMPT_TOKENS_ESTIMATE = 1024
# 13.6.1 max_context_window ぎりぎりを避けるための余裕
CONTEXT_SAFETY_MARGIN_TOKENS = 256
CLAMP_LOG_NOTE = "note=clamped_by_max_context_window"

# 3章のモデル一覧取得時に拾うコンテキスト長のキャッシュ（13.6.1のクランプに使う）
MODEL_CONTEXT_WINDOWS = {}
# そのうち「暫定値」（llama.cpp の --ctx-size 由来。下の _entry_context_window 参照）で
# 埋まっているモデルID。確定値が取れるまで取得し直す対象になる。
PROVISIONAL_CONTEXT_WINDOWS = set()

# 3章 接続先サーバーの種別。/v1/models の応答の形だけで判別できるため、
# 判別専用のリクエストは発行しない（2026-09-19 追加）。
#   Lemonade  : エントリに max_context_window を持つ（13.6.1 のクランプが元々これを使っている）
#   llama.cpp : owned_by=="llamacpp" / status / architecture を持ち、max_context_window は無い
SERVER_TYPE_LEMONADE = "lemonade"
SERVER_TYPE_LLAMACPP = "llamacpp"
SERVER_TYPE_UNKNOWN = "unknown"
LLAMACPP_OWNED_BY = "llamacpp"
# llama.cpp が status.args に持つ、そのモデルの起動時コンテキスト長指定
LLAMACPP_CTX_SIZE_ARG = "--ctx-size"
# architecture.input_modalities に入る、画像入力に対応していることを示す値
VISION_MODALITY = "image"
# 画像対応モデルへの絞り込みの結果、候補が1件も無かったときにコンボへ出すラベル。
# 「サーバーには繋がっているが条件に合うモデルが無い」ことを
# FALLBACK_MODEL_LABEL（サーバーに繋がらない）と区別して示す。
NO_VISION_MODEL_LABEL = "(no vision-capable model on this server)"


class CaptionParseError(Exception):
    """6.2 応答不正。7.1 のリトライ対象。

    category には 6.3 の分類（parse_length / parse_format）を持たせ、
    13.2（縮小）と 13.6（増量）のどちらへ分岐するかの判断に使う。
    クラス名は CaptionParseError のままだが、画像専用ではなく
    LLM呼び出し全般（キャプション・翻訳の両ノード）の応答パース例外として使う。
    """

    def __init__(self, message, category=REASON_PARSE_FORMAT):
        super().__init__(message)
        self.category = category


def read_last_server():
    """最後にモデル一覧の取得へ成功した接続先を (host, port) で返す。

    ファイルが無い／壊れている／値が不正な場合は (None, None) を返し、
    呼び出し側が DEFAULT_LLAMA_* へフォールバックする。
    INPUT_TYPES から呼ばれる＝ComfyUI起動中とキュー投入のたびに評価されるため、
    例外は決して外に出さないこと。
    """
    try:
        parser = configparser.ConfigParser()
        parser.read(LAST_SERVER_INI_PATH, encoding="utf-8")
        section = parser[LAST_SERVER_INI_SECTION]
        host = section.get("host", "").strip()
        port = int(section.get("port", "").strip())
    except Exception:
        return None, None
    if not host or not 0 < port < 65536:
        return None, None
    return host, port


def resolve_startup_server():
    """INPUT_TYPES が使う接続先を (host, port) で返す。

    記録があればそれを、無ければ DEFAULT_LLAMA_* を使う。
    ここでファイルを読むコストは毎回発生するが、同じ INPUT_TYPES の中で行う
    /v1/models のHTTP取得に比べれば無視できるため、キャッシュは持たせていない
    （キャッシュを持つと ini を更新しても再起動まで反映されない副作用の方が大きい）。
    """
    host, port = read_last_server()
    if host is None:
        return DEFAULT_LLAMA_HOST, DEFAULT_LLAMA_PORT
    return host, port


def save_last_server(host, port):
    """モデル一覧の取得に成功した接続先を記録する。成功したら True。

    - 取得に**成功した**ときだけ呼ぶこと。失敗した接続先を残すと、次回起動が
      壊れた値で始まってしまう。
    - 値が変わっていなければ書き込まない（再取得のたびにディスクへ書かないため）。
    - 一時ファイル＋os.replace で原子的に置き換える（複数タブ・複数ノードが同時に
      再取得しても中途半端な内容が残らないようにする）。
    - 記録はあくまで次回起動を楽にするためのものなので、失敗しても本処理は止めない。
    """
    try:
        port = int(port)
    except (TypeError, ValueError):
        return False
    host = (host or "").strip()
    if not host or not 0 < port < 65536:
        return False
    if (host, port) == read_last_server():
        return False

    body = (f"{LAST_SERVER_INI_HEADER}"
            f"[{LAST_SERVER_INI_SECTION}]\n"
            f"host = {host}\n"
            f"port = {port}\n")
    tmp_path = f"{LAST_SERVER_INI_PATH}.{os.getpid()}.tmp"
    try:
        with open(tmp_path, "w", encoding="utf-8") as f:
            f.write(body)
        os.replace(tmp_path, LAST_SERVER_INI_PATH)
    except OSError as e:
        print(f"[yoshiaki-comfy LLM] 接続先の記録に失敗しました ({LAST_SERVER_INI_PATH}): {e}")
        try:
            os.remove(tmp_path)
        except OSError:
            pass
        return False
    return True


def parse_named_servers(text):
    """サーバー一覧ファイルの中身を解析し、({名前: (host, port)}, [警告文]) を返す。

    書式は1行1サーバーで "host:port 名前"。最初の空白までが host:port（最後の ":" で分ける）、
    残りが名前（前後の空白は除き、途中の空白はそのまま）。# で始まる行と空行は無視する。
    不正な行は読み飛ばして警告に入れる。名前が重複したら先にある行を使う。
    """
    servers = {}
    warnings = []
    for lineno, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 1)
        address = parts[0]
        name = parts[1].strip() if len(parts) > 1 else ""
        host, sep, port_text = address.rpartition(":")
        try:
            port = int(port_text)
        except ValueError:
            port = 0
        if not sep or not host or not 0 < port < 65536 or not name:
            warnings.append(f"{lineno}行目を読み飛ばしました（書式は 'host:port 名前'）: {line}")
            continue
        if name == MANUAL_SERVER_LABEL:
            warnings.append(f"{lineno}行目: 名前 '{name}' は予約済みのため使えません")
            continue
        if name in servers:
            warnings.append(f"{lineno}行目: 名前 '{name}' が重複しているため先の行を使います")
            continue
        servers[name] = (host, port)
    return servers, warnings


def read_named_servers(log=True):
    """名前付きサーバー一覧ファイルを読み、{名前: (host, port)} を返す（ファイル順）。

    ファイルが無ければ空の dict。INPUT_TYPES から呼ばれるため例外は外に出さない。
    毎回読み直す（キャッシュすると書き換えが再起動まで反映されないため）。
    """
    try:
        with open(NAMED_SERVERS_PATH, encoding="utf-8") as f:
            text = f.read()
    except FileNotFoundError:
        return {}
    except Exception as e:
        if log:
            print(f"[yoshiaki-comfy LLM] サーバー一覧を読めませんでした ({NAMED_SERVERS_PATH}): {e}")
        return {}
    servers, warnings = parse_named_servers(text)
    if log:
        for warning in warnings:
            print(f"[yoshiaki-comfy LLM] {os.path.basename(NAMED_SERVERS_PATH)}: {warning}")
    return servers


def server_choices(startup_host, startup_port):
    """llama_server コンボの (選択肢, 既定値) を返す。

    既定値は、起動時の接続先（yoshiaki-llm.ini）と同じ host:port の名前があればその名前、
    無ければ MANUAL_SERVER_LABEL。
    """
    servers = read_named_servers()
    default = MANUAL_SERVER_LABEL
    for name, address in servers.items():
        if address == (startup_host, startup_port):
            default = name
            break
    return [MANUAL_SERVER_LABEL] + list(servers), default


def resolve_server(server_name, host, port, log_prefix="[yoshiaki-comfy LLM]"):
    """実行時の接続先を (host, port) で返す。

    server_name が MANUAL_SERVER_LABEL（または空）なら host / port をそのまま使う。
    名前が指定されていればファイルを読み直して引く（ファイルを書き換えた後でも
    ノードを選び直さずに新しい値が使われる）。名前がファイルに無ければ警告して
    host / port（JS が最後に入れた値）で続行する。
    """
    if not server_name or server_name == MANUAL_SERVER_LABEL:
        return host, port
    servers = read_named_servers()
    if server_name in servers:
        return servers[server_name]
    print(f"{log_prefix} WARNING: サーバー名 '{server_name}' が "
          f"{os.path.basename(NAMED_SERVERS_PATH)} に見つかりません。"
          f"llama_host / llama_port の値 ({host}:{port}) で続行します")
    return host, port


def build_base_url(host, port):
    host = (host or DEFAULT_LLAMA_HOST).strip()
    return f"http://{host}:{port}/v1"


def detect_server_type(raw_entries):
    """/v1/models の生エントリから接続先サーバーの種別を判定する。

    判定専用のリクエストは投げない（この情報はモデル一覧の応答に含まれている）。
    どちらとも判断できない場合は SERVER_TYPE_UNKNOWN を返し、呼び出し側は
    「サーバー固有の情報は使えない」として従来どおりの動作にフォールバックする。
    """
    for entry in raw_entries:
        if not isinstance(entry, dict):
            continue
        if entry.get("max_context_window") is not None:
            return SERVER_TYPE_LEMONADE
        if entry.get("owned_by") == LLAMACPP_OWNED_BY:
            return SERVER_TYPE_LLAMACPP
        if isinstance(entry.get("architecture"), dict) or isinstance(entry.get("status"), dict):
            return SERVER_TYPE_LLAMACPP
    return SERVER_TYPE_UNKNOWN


def _entry_context_window(entry):
    """13.6.1 クランプ用のコンテキスト長を1エントリから取り出す。

    戻り値は (値, 確定値か)。取れなければ (None, False)。優先順位は次のとおり。
      1. max_context_window       : Lemonade。確定値
      2. meta.n_ctx               : llama.cpp。**ロード中のモデルにしか付かない**が、
                                    実際に確保された値なので確定値
      3. status.args の --ctx-size : llama.cpp。未ロードのモデルでも取れる代わりに
                                    「起動時の要求値」でしかなく、VRAM不足等で llama.cpp 側が
                                    小さく確保することがある（実測: --ctx-size 65536 に対し
                                    meta.n_ctx は 40960）。過大評価すると 13.6 の増量が
                                    実際のコンテキスト長を超える値まで伸びてクランプが
                                    意味を失うため暫定値として扱い、モデルがロードされた後の
                                    呼び出しで 2. の確定値へ差し替える。

    【2026-09-19 llama.cpp 実機確認】max_tokens 単体が n_ctx を超えていてもサーバーは
    エラーにせず内部で丸める。400 (`exceed_context_size_error`) になるのは
    プロンプト自体が n_ctx を超えた場合で、これは classify_error では http_400 に分類され
    13.2 の縮小対象にならない（リトライしても回復しない）。したがってこのクランプの効果は
    「13.6 の倍増がサーバーに無視される値まで暴走せず、実際のコンテキスト長で頭打ちになる」
    ことと、ログの note=clamped_by_max_context_window が実態と合うことにある。
    """
    window = entry.get("max_context_window")
    if isinstance(window, int) and window > 0:
        return window, True

    meta = entry.get("meta")
    if isinstance(meta, dict):
        n_ctx = meta.get("n_ctx")
        if isinstance(n_ctx, int) and n_ctx > 0:
            return n_ctx, True

    status = entry.get("status")
    args = status.get("args") if isinstance(status, dict) else None
    if isinstance(args, list) and LLAMACPP_CTX_SIZE_ARG in args:
        index = args.index(LLAMACPP_CTX_SIZE_ARG) + 1
        if index < len(args):
            try:
                ctx_size = int(args[index])
            except (TypeError, ValueError):
                return None, False
            if ctx_size > 0:
                return ctx_size, False
    return None, False


def _entry_supports_vision(entry):
    """1エントリが画像入力に対応しているかを返す。

    判断材料が無い場合は None（＝不明）を返す。Lemonade は modality 情報を返さないため
    常に None になる。「不明」と「非対応と確定」を区別するのが重要で、
    絞り込みでは非対応と確定したモデルだけを除外する（filter_vision_models 参照）。
    """
    architecture = entry.get("architecture")
    if not isinstance(architecture, dict):
        return None
    modalities = architecture.get("input_modalities")
    if not isinstance(modalities, (list, tuple)):
        return None
    return VISION_MODALITY in modalities


def fetch_models_info(host=DEFAULT_LLAMA_HOST, port=DEFAULT_LLAMA_PORT, api_key=""):
    """/v1/models を1回だけ取得し、(entries, server_type) を返す。

    entries は {"id", "context_window", "supports_vision"} の dict のリスト。
    ついでに 13.6.1 のクランプ用キャッシュ（MODEL_CONTEXT_WINDOWS）も更新する。

    ComfyUI の INPUT_TYPES 評価タイミング（起動時／ブラウザF5）からも呼ばれる。
    ここで例外を外に投げると ComfyUI 自体の起動が止まるため、失敗時は必ず
    ([], SERVER_TYPE_UNKNOWN) を返す。
    """
    url = f"{build_base_url(host, port)}/models"
    headers = {"Accept": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=MODELS_FETCH_TIMEOUT_SEC) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as e:
        print(f"[yoshiaki-comfy LLM] モデル一覧の取得に失敗しました ({url}): {e}")
        return [], SERVER_TYPE_UNKNOWN

    raw_entries = payload.get("data", []) if isinstance(payload, dict) else []
    server_type = detect_server_type(raw_entries)

    entries = []
    for raw in raw_entries:
        if not isinstance(raw, dict) or not raw.get("id"):
            continue
        model_id = raw["id"]
        window, authoritative = _entry_context_window(raw)
        if window:
            MODEL_CONTEXT_WINDOWS[model_id] = window
            if authoritative:
                PROVISIONAL_CONTEXT_WINDOWS.discard(model_id)
            else:
                PROVISIONAL_CONTEXT_WINDOWS.add(model_id)
        entries.append({
            "id": model_id,
            "context_window": window,
            "supports_vision": _entry_supports_vision(raw),
        })
    return entries, server_type


def filter_vision_models(entries):
    """画像入力に対応したモデルだけへ絞り込む（判断材料があるサーバーでのみ機能する）。

    supports_vision が全件 None（＝Lemonade のように modality 情報が無いサーバー）の場合は
    絞り込みようが無いため全件をそのまま返す。判断材料があるサーバー（llama.cpp）では、
    **非対応と確定したモデルだけ**を除外する。情報が欠けた一部のモデルを
    取りこぼさないための方向付けで、「不明なら残す」side に倒している。
    """
    if not any(entry["supports_vision"] is not None for entry in entries):
        return [entry["id"] for entry in entries]
    return [entry["id"] for entry in entries if entry["supports_vision"] is not False]


def resolve_model_list(host=DEFAULT_LLAMA_HOST, port=DEFAULT_LLAMA_PORT, api_key="",
                       vision_only=False):
    """`model` コンボへ出す一覧を、空だったときの表示ラベルまで含めて決める。

    戻り値は (models, ok)。ok=False のときの models は表示用ラベル1件だけのリストで、
    「サーバーに繋がらない」のか「繋がったが画像対応モデルが無い」のかを出し分ける。
    vision_only は画像を必須とするノード（YoshiakiLLMCaptionGenerator）だけが True にする。
    """
    entries, _server_type = fetch_models_info(host, port, api_key)
    if not entries:
        return [FALLBACK_MODEL_LABEL], False

    models = filter_vision_models(entries) if vision_only else [entry["id"] for entry in entries]
    if not models:
        return [NO_VISION_MODEL_LABEL], False
    return models, True


def get_model_context_window(host, port, api_key, model):
    # 13.6.1 クランプ用のコンテキスト長。モデル一覧取得時のキャッシュを使い、
    # 未取得なら取りに行く。取得できなければ None を返し、その場合クランプは行わない。
    #
    # llama.cpp で --ctx-size からしか取れなかった暫定値（_entry_context_window 参照）は、
    # そのモデルがロードされると meta.n_ctx で確定値が取れるようになるため、暫定値の間は
    # 取得し直す。この関数は generate() 1回につき1回しか呼ばれない（画像ごとではない）ので、
    # 再取得のコストは実行あたり最大1リクエストに収まる。
    if model in MODEL_CONTEXT_WINDOWS and model not in PROVISIONAL_CONTEXT_WINDOWS:
        return MODEL_CONTEXT_WINDOWS[model]

    fetch_models_info(host, port, api_key)
    # 取得できなかった場合も None をキャッシュし、画像ごとに再取得しにいかないようにする
    MODEL_CONTEXT_WINDOWS.setdefault(model, None)
    return MODEL_CONTEXT_WINDOWS[model]


def list_system_prompt_files(directory):
    # system_prompts系フォルダが存在しない、または .txt が1つもない場合は空リストを返す。
    # INPUT_TYPES から呼ばれるため、例外で ComfyUI 起動を止めないこと。
    try:
        filenames = [f for f in os.listdir(directory) if f.lower().endswith(".txt")]
    except OSError as e:
        print(f"[yoshiaki-comfy LLM] system_prompts フォルダの読み取りに失敗しました ({directory}): {e}")
        return []
    return sorted(filenames)


def read_system_prompt_file(filename, directory):
    path = os.path.join(directory, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def parse_system_prompt_file(filename, valid_modes, directory):
    """1行目のメタデータ行から output_mode を判定し、その行を除いた本文を返す。

    戻り値は (output_mode, system_message)。メタデータ行が無い・valid_modes に
    含まれない値・ファイルが読めない場合は output_mode を None にして返す
    （呼び出し側で失敗扱いにする）。ComfyUI自体を止めないため例外は送出しない。
    """
    try:
        text = read_system_prompt_file(filename, directory)
    except OSError as e:
        print(f"[yoshiaki-comfy LLM] system prompt の読み込みに失敗しました ({filename}): {e}")
        return None, ""

    lines = text.splitlines()
    match = OUTPUT_MODE_HEADER_PATTERN.match(lines[0]) if lines else None
    if not match:
        return None, text

    output_mode = match.group(1).strip()
    if output_mode not in valid_modes:
        return None, text

    # メタデータ行はLLMに見せない。除去後に先頭へ残る空行も落とす
    return output_mode, "\n".join(lines[1:]).lstrip("\n")


def uses_server_temperature(temperature):
    # 5.3 temperature が 0 以下のときはリクエストに含めず、サーバー側の設定
    # （llama-server の presets.ini 等）の値を使わせる（2026-11-22）。
    # そのため temperature=0（greedy）を明示して送る手段は無い。必要なら 0.01 等で代用する。
    return temperature is None or temperature <= 0


def format_temperature(temperature):
    # ログ表記用。送らない場合は "0" ではなく "server" と出し、0 を送ったと誤読させない
    return "server" if uses_server_temperature(temperature) else str(temperature)


def build_chat_payload(model, messages, enable_thinking, temperature, max_tokens):
    # 5.3 enable_thinking は chat template 側のフラグとして渡す（llama.cpp / vLLM 系の
    # OpenAI互換サーバー共通の指定方法）。サーバー側が未対応の場合は無視されるだけで害はない。
    payload = {
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens,
        "chat_template_kwargs": {"enable_thinking": bool(enable_thinking)},
        # 13.5 切断をサーバーに伝えるためストリーミングで受け取る（上のコメント参照）。
        # include_usage を付けると最終チャンクに usage が入り、6.3 の分類・13.6 のクランプ・
        # tok/s の算出にそのまま使える（実機で取得できることを確認済み）。
        "stream": True,
        "stream_options": {"include_usage": True},
    }
    if not uses_server_temperature(temperature):
        payload["temperature"] = temperature
    return payload


def read_sse_completion(conn, response, deadline):
    """13.5 SSE を読み、非ストリーミング応答と同じ形の dict に集約して返す。

    deadline（`time.monotonic()` 基準の絶対時刻）を超えたら TimeoutError を送出する。
    ストリーミングではソケットの timeout は「チャンク間隔」にしか効かないため、
    総経過時間の管理は自前で行い、読み取りごとに残り時間をソケットへ設定する。
    """
    content_parts = []
    reasoning_parts = []
    finish_reason = None
    usage = None

    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            # 呼び出し元の finally で接続を閉じ、切断をサーバーへ伝える
            raise TimeoutError("timed out")
        if conn.sock is not None:
            conn.sock.settimeout(remaining)

        raw_line = response.readline()
        if not raw_line:
            break

        line = raw_line.decode("utf-8", "replace").strip()
        if not line.startswith(SSE_DATA_PREFIX):
            continue
        data = line[len(SSE_DATA_PREFIX):].strip()
        if data == SSE_DONE_MARKER:
            break

        try:
            chunk = json.loads(data)
        except json.JSONDecodeError:
            # 壊れた行は読み飛ばす（全体を失敗させない）
            continue

        if chunk.get("usage"):
            usage = chunk["usage"]
        for choice in chunk.get("choices") or []:
            if choice.get("finish_reason"):
                finish_reason = choice["finish_reason"]
            delta = choice.get("delta") or {}
            if delta.get("content"):
                content_parts.append(delta["content"])
            if delta.get("reasoning_content"):
                reasoning_parts.append(delta["reasoning_content"])

    # 6.3 の分類・13.6 のクランプ・各種ログ処理を変更せずに使えるよう、
    # 非ストリーミング応答と同じ構造に組み立てて返す
    return {
        "choices": [{
            "finish_reason": finish_reason,
            "message": {
                "content": "".join(content_parts),
                "reasoning_content": "".join(reasoning_parts),
            },
        }],
        "usage": usage or {},
    }


def request_chat_completion(host, port, api_key, payload, timeout_sec, request_id=None):
    """ストリーミングでリクエストし、SSE を集約した応答 dict を返す。

    例外はそのまま呼び出し元（7.1 のリトライ処理）へ送出する。
    `timeout_sec` は「総経過時間」の上限として扱う（read_sse_completion 参照）。
    """
    host = (host or DEFAULT_LLAMA_HOST).strip()
    url = f"http://{host}:{port}{CHAT_COMPLETIONS_PATH}"
    headers = {"Content-Type": "application/json", "Accept": "text/event-stream"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    # 13.1 タイムアウト時にサーバー側の生成を特定・中断できるよう一意なIDを付与する
    if request_id:
        headers["X-Request-Id"] = request_id

    body = json.dumps(payload).encode("utf-8")
    deadline = time.monotonic() + timeout_sec

    # 13.5.1 ストリーミングでは接続の明示クローズが必須。urllib ではなく http.client を
    # 直接使うことで、読み取りごとの残り時間設定と finally での確実な close を保証する。
    conn = http.client.HTTPConnection(host, port, timeout=timeout_sec)
    try:
        conn.request("POST", CHAT_COMPLETIONS_PATH, body=body, headers=headers)
        response = conn.getresponse()
        if response.status >= 400:
            detail = response.read(MAX_ERROR_BODY_BYTES).decode("utf-8", "replace")
            # classify_error が http_{code} を返せるよう urllib の例外型に合わせる
            raise urllib.error.HTTPError(url, response.status, detail, response.headers, None)
        return read_sse_completion(conn, response, deadline)
    finally:
        # 13.5 タイムアウト・例外時に確実にTCP接続を閉じ、切断をサーバーへ伝える。
        # 生成フェーズの切断がサーバーへ届くのはストリーミングだからで、
        # 非ストリーミングだと打ち切った生成が最後まで走り続ける（実機確認済み）。
        conn.close()


def extract_response_text(response_payload):
    # HTTP応答から生のテキストを取り出すだけ（パースは呼び出し側で行う）
    choice = response_payload["choices"][0]
    message = choice["message"]
    content = (message.get("content") or "").strip()
    if content:
        return content

    # 実機のサーバーは thinking を reasoning_content に分離するため、
    # content が空 = 本文が1文字も生成されていない状態。ここで理由を確定させておかないと
    # 6章のパースで「応答が短すぎます (0文字)」という原因不明のエラーになる。
    finish_reason = choice.get("finish_reason")
    thinking_chars = len((message.get("reasoning_content") or "").strip())
    if finish_reason == "length":
        # 6.3 parse_length。13.6 の max_tokens 増量で回復を狙う
        raise CaptionParseError(
            f"max_tokens に達したため本文が生成されませんでした"
            f"（thinking で {thinking_chars} 文字を消費）",
            REASON_PARSE_LENGTH,
        )
    raise CaptionParseError(
        f"モデルが本文を返しませんでした (finish_reason={finish_reason}, "
        f"thinking {thinking_chars} 文字)",
        REASON_PARSE_FORMAT,
    )


def strip_thinking(text):
    # </think> 以降のみを抽出する。<think> が無い場合は全体を対象とする。
    # 複数回出現した場合は最後の </think> 以降を採用する。
    # 実機のサーバーは thinking を分離して返すためここは通常ノーオペだが、
    # インラインで <think> を返す構成向けの保険として残している。
    text = text or ""
    _, separator, after = text.rpartition(THINK_CLOSE_TAG)
    return after if separator else text


def classify_parse_failure(response_payload, requested_max_tokens):
    # 6.3 パース失敗の理由を finish_reason で分類する（"---" の有無だけで判定しない）。
    choices = response_payload.get("choices") or [{}]
    choice = choices[0] if isinstance(choices[0], dict) else {}
    if choice.get("finish_reason") == "length":
        return REASON_PARSE_LENGTH

    # usage が取れる場合は補強材料として使う（completion_tokens が max_tokens に張り付いていれば
    # finish_reason が "stop" でも打ち切りとみなす）。usage 未対応サーバーでは finish_reason のみ。
    usage = response_payload.get("usage") or {}
    completion_tokens = usage.get("completion_tokens")
    if (requested_max_tokens and isinstance(completion_tokens, (int, float))
            and completion_tokens >= requested_max_tokens):
        return REASON_PARSE_LENGTH
    return REASON_PARSE_FORMAT


def first_value(value, default=None):
    # INPUT_IS_LIST = True のため全入力がリストで届く。ウィジェット値は要素1個のリストになる。
    # 未接続の optional 入力は素の値（関数定義のデフォルト）で来る場合もあるため両方許容する。
    if isinstance(value, list):
        return value[0] if value else default
    return default if value is None else value


def resolve_max_retries(value):
    """2.1 / 7.1 max_retries ウィジェット値を安全な試行回数（整数）に丸める。

    max_retries ウィジェットが存在しなかった頃のワークフローJSONを読み込むと、値が
    届かない（None）／型が違うことがある。その場合でもエラーにせず既定の3回を使う。
    範囲外の値は 1〜10 にクリップする（下限1＝リトライなし、上限は暴走防止）。
    """
    try:
        retries = int(value)
    except (TypeError, ValueError):
        return DEFAULT_MAX_RETRIES
    return max(MIN_MAX_RETRIES, min(MAX_MAX_RETRIES, retries))


def ensure_log_dir_at(subdir_name):
    # 7.3 ログ出力先を用意する汎用版（ensure_log_dir の subdir_name 指定版）。
    # 作成に失敗してもログ書き込み側で握りつぶすため、ここでは警告を出すだけで本処理は止めない。
    log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), subdir_name)
    try:
        os.makedirs(log_dir, exist_ok=True)
    except OSError as e:
        print(f"[yoshiaki-comfy LLM] ログ出力先の作成に失敗しました ({log_dir}): {e}")
    return log_dir


def append_log_line(log_dir, filename, line):
    # 7.3 追記型。書き込みのたびに open/close する（長時間バッチの途中でも内容が確定し、
    # ComfyUIが落ちてもログが失われない）。ログ書き込みの失敗で本処理を止めないこと。
    path = os.path.join(log_dir, filename)
    try:
        with open(path, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError as e:
        print(f"[YoshiakiLLMCaptionGenerator] ログ書き込みに失敗しました ({path}): {e}")


def log_timestamp():
    return datetime.datetime.now().strftime(LOG_TIMESTAMP_FORMAT)


def write_log(log_dir, message, is_error=False):
    # log.log は全処理ログ、error.log は失敗のみ（error.log の内容は log.log にも含まれる）
    line = f"[{log_timestamp()}] {message}"
    append_log_line(log_dir, FULL_LOG_FILENAME, line)
    if is_error:
        append_log_line(log_dir, ERROR_LOG_FILENAME, line)


def write_prompt_log(log_dir, header, body=""):
    # log_prompt が ON のときだけ呼ばれる。多行の本文はインデントして1ブロックとして追記する。
    block = f"[{log_timestamp()}] {header}"
    if body:
        indented = "\n".join(PROMPT_LOG_INDENT + line for line in body.splitlines())
        block = f"{block}\n{indented}"
    append_log_line(log_dir, PROMPT_LOG_FILENAME, block)


def format_duration(seconds):
    # 実行全体の所要時間表示用
    seconds = max(0.0, seconds)
    if seconds < 60:
        return f"{seconds:.1f}秒"
    minutes, secs = divmod(int(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return f"{hours}時間{minutes}分{secs}秒"
    return f"{minutes}分{secs}秒"


def format_response_timing(elapsed_sec, response_payload):
    # RESPONSE の見出し用。usage を返さないサーバーもあるため tok/s は取れるときだけ付ける。
    parts = [f"{elapsed_sec:.1f}秒"]
    usage = response_payload.get("usage") or {}
    completion_tokens = usage.get("completion_tokens")
    if isinstance(completion_tokens, (int, float)) and elapsed_sec > 0:
        parts.append(f"{completion_tokens / elapsed_sec:.1f} tok/s")
    return ", ".join(parts)


def format_response_for_log(response_payload):
    # 生応答の記録用。thinking は content と分離して返るサーバーがあるため両方を残す。
    # ここで例外を出すとリトライ判定に紛れ込むため、すべて defensive に取り出す。
    choices = response_payload.get("choices") or [{}]
    choice = choices[0] if isinstance(choices[0], dict) else {}
    message = choice.get("message") or {}
    content = message.get("content") or ""
    reasoning = message.get("reasoning_content") or ""

    blocks = [f"finish_reason={choice.get('finish_reason')} usage={response_payload.get('usage')}"]
    if reasoning:
        blocks.append(f"--- reasoning_content ({len(reasoning)}文字) ---\n{reasoning}")
    blocks.append(f"--- content ({len(content)}文字) ---\n{content}")
    return "\n".join(blocks)


def classify_error(error):
    # 7.1 の4分類（connection / timeout / parse_length / parse_format）を返す。
    # 4分類に当てはまらないもの（HTTPエラー・不正JSON等）は独自の名前を返し、
    # パラメータ調整の対象外（据え置き）として扱う。
    if isinstance(error, CaptionParseError):
        return getattr(error, "category", REASON_PARSE_FORMAT)
    if isinstance(error, urllib.error.HTTPError):
        return f"http_{error.code}"
    # 読み取りタイムアウトは TimeoutError、接続タイムアウトは URLError(reason=TimeoutError) で来る
    if isinstance(error, TimeoutError) or isinstance(getattr(error, "reason", None), TimeoutError):
        return REASON_TIMEOUT
    if isinstance(error, urllib.error.URLError):
        return REASON_CONNECTION
    if isinstance(error, (json.JSONDecodeError, KeyError, IndexError)):
        return "invalid_response"
    return type(error).__name__


def estimate_prompt_tokens(system_prompt_text, user_text, has_image=True):
    # 13.6.1 プロンプト側トークン数の概算。厳密なトークナイザ計算は不要で、
    # 「明らかに超過する組み合わせを避ける」ことが目的。
    # 実応答の usage.prompt_tokens が取れる場合はそちらを優先する（呼び出し側で差し替える）。
    chars = len(system_prompt_text or "") + len(user_text or "")
    estimate = chars // CHARS_PER_TOKEN_ESTIMATE
    if has_image:
        # 画像はbase64の文字数ではなく画像トークンとして数えられるため固定値で見積もる
        estimate += IMAGE_PROMPT_TOKENS_ESTIMATE
    return estimate


def clamp_max_tokens(desired_max_tokens, prompt_tokens, max_context_window):
    # 13.6.1 「プロンプト側の推定トークン数 + max_tokens」が max_context_window を
    # 超えないようクランプする。戻り値は (max_tokens, クランプしたか)。
    if not max_context_window:
        return desired_max_tokens, False

    allowed = max_context_window - prompt_tokens - CONTEXT_SAFETY_MARGIN_TOKENS
    allowed = max(MIN_MAX_TOKENS, allowed)
    if desired_max_tokens > allowed:
        return allowed, True
    return desired_max_tokens, False


def shrink_retry_params(attempt, base_max_tokens, base_temperature):
    # 13.2 暴走の再発防止。調整幅は「試行回数」から計算する（基準はウィジェット設定値）。
    # 案Bを採用しているため max_retries が4以上でも同じ規則で縮小・上昇を続けられる。
    steps = attempt - 1
    scaled = int(base_max_tokens * (RETRY_MAX_TOKENS_SHRINK_RATIO ** steps))
    # 下限は既存の定数のまま。テーブルを超える試行回数では末尾の値（256）を使い続ける。
    floor = RETRY_MAX_TOKENS_FLOOR[min(steps, len(RETRY_MAX_TOKENS_FLOOR) - 1)]
    # 下限でクリップしたうえで、元の設定値を超えないようにする
    # （ユーザーが下限より小さい max_tokens を設定している場合に増えてしまうのを防ぐ）
    max_tokens = min(base_max_tokens, max(floor, scaled))
    if uses_server_temperature(base_temperature):
        # サーバー側の temperature は分からないので +0.2 しても意味がない。
        # 送らないまま max_tokens の縮小だけ行う
        return max_tokens, base_temperature
    # 浮動小数の誤差がログに出ないよう丸める（0.3 + 0.4 = 0.7000000000000001 対策）
    temperature = round(min(RETRY_TEMPERATURE_CEILING,
                            base_temperature + RETRY_TEMPERATURE_STEP * steps), 2)
    return max_tokens, temperature


def describe_params_source(previous_reason, attempt):
    """13.3 ログ可読性のための補助。

    `RETRY` 行の `reason=` は「その試行が失敗した理由」であって
    「そのパラメータを選んだ理由」ではない。両者を取り違えた誤読が実運用で発生したため、
    パラメータがどの分岐で決まったのかを `applied=` として併記する。
    """
    if attempt <= 1:
        return "initial"
    if previous_reason == REASON_PARSE_LENGTH:
        return f"13.6_grow(prev={previous_reason})"
    if previous_reason in SHRINK_REASONS:
        return f"13.2_shrink(prev={previous_reason})"
    return f"keep(prev={previous_reason})"


def next_attempt_params(previous_reason, attempt, current_max_tokens, current_temperature,
                        base_max_tokens, base_temperature, max_context_window, prompt_tokens):
    """7.1 直前の試行の失敗理由で次の試行のパラメータを決める（固定の試行回数テーブルではない）。

    戻り値は (max_tokens, temperature, クランプしたか)。
    - parse_length            : 13.6 直前に使用した値の2倍（max_context_window でクランプ）
    - timeout / parse_format  : 13.2 の縮小テーブル（試行回数で索く。基準はウィジェット設定値）
    - connection / その他     : 調整なし（直前に使用した値のまま再試行）
    """
    if attempt <= 1:
        return base_max_tokens, base_temperature, False

    if previous_reason == REASON_PARSE_LENGTH:
        desired = current_max_tokens * RETRY_MAX_TOKENS_GROWTH
        max_tokens, clamped = clamp_max_tokens(desired, prompt_tokens, max_context_window)
        # 13.6 は max_tokens のみを調整し temperature は据え置く
        return max_tokens, current_temperature, clamped

    if previous_reason in SHRINK_REASONS:
        max_tokens, temperature = shrink_retry_params(attempt, base_max_tokens, base_temperature)
        return max_tokens, temperature, False

    return current_max_tokens, current_temperature, False


def cancel_request(log_dir, host, port, api_key, request_id):
    # 13.1 タイムアウト時にサーバー側の生成を明示的に中断させる。
    # ベストエフォートであり、失敗しても 7.1 のリトライ処理は継続する（成功は必須条件にしない）。
    if not LEMONADE_CANCEL_PATH:
        write_log(log_dir,
                  f"CANCEL_SKIPPED request_id={request_id} reason=no_endpoint_configured")
        return False

    host = (host or DEFAULT_LLAMA_HOST).strip()
    url = f"http://{host}:{port}{LEMONADE_CANCEL_PATH}"
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    body = json.dumps({"request_id": request_id}).encode("utf-8")
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=CANCEL_TIMEOUT_SEC):
            pass
    except (OSError, ValueError) as e:
        write_log(log_dir, f"CANCEL_FAILED request_id={request_id} reason={e}")
        return False

    write_log(log_dir, f"CANCEL_REQUEST_SENT request_id={request_id}")
    return True


# 7.1 リトライ対象の例外。
# urllib.error.URLError / HTTPError / TimeoutError はいずれも OSError のサブクラスなので
# 接続失敗・タイムアウトは OSError で捕捉できる。JSON/キー欠落は応答異常、
# CaptionParseError は 6.2 の応答不正。
RETRYABLE_EXCEPTIONS = (OSError, json.JSONDecodeError, KeyError, IndexError, CaptionParseError)
