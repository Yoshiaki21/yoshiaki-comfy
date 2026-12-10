"""Server route for the LLM nodes' dynamic model-list refresh.

`INPUT_TYPES` (see llm_caption_node.py / llm_prompt_translator_node.py) is a
classmethod: ComfyUI evaluates it once per server start / browser reload
(`/object_info`), with no access to any particular node instance's current
widget values. It also only ever queries DEFAULT_LLAMA_HOST /
DEFAULT_LLAMA_PORT, never the node's own llama_host/llama_port
widgets. So changing those widgets on a node can never update its `model`
combo on its own -- the frontend (js/yoshiaki-llm.js) has to explicitly ask
this route to re-fetch against whatever host/port/api_key the user actually
typed in.

`vision_only` is sent by the caption node only (it requires an image input).
It is honoured per request rather than per route because both node classes
share this one endpoint.

`/yoshiaki/llm/servers` returns the named servers from yoshiaki-llm-servers.txt
so the frontend can fill llama_host / llama_port when a name is picked in the
`llama_server` combo, and refresh that combo's choices without a browser reload.
"""

from aiohttp import web
from server import PromptServer

from . import llm_common


@PromptServer.instance.routes.post("/yoshiaki/llm/models")
async def yoshiaki_llm_models(request):
    try:
        payload = await request.json()
    except Exception:
        payload = {}

    host = (payload.get("host") or llm_common.DEFAULT_LLAMA_HOST).strip()
    try:
        port = int(payload.get("port") or llm_common.DEFAULT_LLAMA_PORT)
    except (TypeError, ValueError):
        port = llm_common.DEFAULT_LLAMA_PORT
    api_key = payload.get("api_key") or ""
    vision_only = bool(payload.get("vision_only"))

    models, ok = llm_common.resolve_model_list(host, port, api_key, vision_only=vision_only)

    # 取得できたときに何もログが出ないと、「Refresh Models を押しても動いていない」ようにしか
    # 見えない（失敗時しか llm_common 側の出力が出ないため）。押されたこと・結果・実際の接続先が
    # 後から追えるよう、成否によらず必ず1行残す（2026-09-19 追加）。
    scope = "画像対応モデルのみ" if vision_only else "全モデル"
    if ok:
        # 取得に成功した接続先だけを記録する。次回のComfyUI起動時・ブラウザF5時・
        # キュー投入時に INPUT_TYPES がこの値を使うため、失敗した接続先を残すと
        # 次回の起動が壊れた値で始まってしまう（llm_common.save_last_server 参照）。
        saved = llm_common.save_last_server(host, port)
        print(f"[yoshiaki-comfy LLM] モデル一覧を更新しました "
              f"(http://{host}:{port}, {scope}): {len(models)}件"
              f"{' / 次回起動時の接続先として記録しました' if saved else ''}")
    else:
        print(f"[yoshiaki-comfy LLM] モデル一覧を更新できませんでした "
              f"(http://{host}:{port}, {scope}): {models[0]}")
    return web.json_response({"ok": ok, "models": models})


@PromptServer.instance.routes.get("/yoshiaki/llm/servers")
async def yoshiaki_llm_servers(request):
    servers = llm_common.read_named_servers()
    return web.json_response({
        "manual_label": llm_common.MANUAL_SERVER_LABEL,
        "servers": [{"name": name, "host": host, "port": port}
                    for name, (host, port) in servers.items()],
    })
