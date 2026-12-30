"""
@author: Yoshiaki21
@title: yoshiaki-comfy
@nickname: yoshiaki-comfy
@description: Personal ComfyUI custom node pack.
"""

import logging
import os
import sys

modules_path = os.path.join(os.path.dirname(__file__), "modules")
sys.path.append(modules_path)

import yoshiaki_wildcard.config as config
logging.info(f"### Loading: yoshiaki-comfy ({config.version})")

try:
    import folder_paths  # noqa: F401
    import nodes  # noqa: F401
    import yaml  # noqa: F401
    from PIL import Image  # noqa: F401
    import onnxruntime  # noqa: F401
except Exception as e:
    logging.error("[yoshiaki-comfy] Failed to import due to missing dependencies (see requirements.txt).")
    raise e

import yoshiaki_wildcard.server  # noqa: F401  (registers server routes + on-prompt hook)

from yoshiaki_wildcard.nodes import (  # noqa: E402
    NODE_CLASS_MAPPINGS as _WILDCARD_NODE_CLASS_MAPPINGS,
    NODE_DISPLAY_NAME_MAPPINGS as _WILDCARD_NODE_DISPLAY_NAME_MAPPINGS,
)
from yoshiaki_llm.llm_caption_node import (  # noqa: E402
    NODE_CLASS_MAPPINGS as _LLM_NODE_CLASS_MAPPINGS,
    NODE_DISPLAY_NAME_MAPPINGS as _LLM_NODE_DISPLAY_NAME_MAPPINGS,
)
from yoshiaki_llm.llm_prompt_translator_node import (  # noqa: E402
    NODE_CLASS_MAPPINGS as _LLM_TRANSLATOR_NODE_CLASS_MAPPINGS,
    NODE_DISPLAY_NAME_MAPPINGS as _LLM_TRANSLATOR_NODE_DISPLAY_NAME_MAPPINGS,
)
import yoshiaki_llm.server  # noqa: F401, E402  (registers the LLM model-list refresh route)
from yoshiaki_loracaption.lora_caption import (  # noqa: E402
    NODE_CLASS_MAPPINGS as _LORACAPTION_NODE_CLASS_MAPPINGS,
    NODE_DISPLAY_NAME_MAPPINGS as _LORACAPTION_NODE_DISPLAY_NAME_MAPPINGS,
)
from yoshiaki_wd14tagger.wd14tagger import (  # noqa: E402
    NODE_CLASS_MAPPINGS as _WD14TAGGER_NODE_CLASS_MAPPINGS,
    NODE_DISPLAY_NAME_MAPPINGS as _WD14TAGGER_NODE_DISPLAY_NAME_MAPPINGS,
)
import yoshiaki_lora_info.lora_info  # noqa: F401, E402  (registers the LoRA info server routes; not a node)

# YoshiakiSaveImageJXL needs pillow-jxl-plugin. If it is missing, only this node is
# skipped so the rest of the pack keeps working.
try:
    from yoshiaki_save_jxl.save_jxl import (  # noqa: E402
        NODE_CLASS_MAPPINGS as _SAVE_JXL_NODE_CLASS_MAPPINGS,
        NODE_DISPLAY_NAME_MAPPINGS as _SAVE_JXL_NODE_DISPLAY_NAME_MAPPINGS,
    )
except ImportError as e:
    logging.error(f"[yoshiaki-comfy] YoshiakiSaveImageJXL disabled: {e} (pip install pillow-jxl-plugin)")
    _SAVE_JXL_NODE_CLASS_MAPPINGS, _SAVE_JXL_NODE_DISPLAY_NAME_MAPPINGS = {}, {}

# YoshiakiLoadImageJXL: same rule as the save node (skipped alone without pillow-jxl-plugin).
try:
    from yoshiaki_load_jxl.load_jxl import (  # noqa: E402
        NODE_CLASS_MAPPINGS as _LOAD_JXL_NODE_CLASS_MAPPINGS,
        NODE_DISPLAY_NAME_MAPPINGS as _LOAD_JXL_NODE_DISPLAY_NAME_MAPPINGS,
    )
    import yoshiaki_load_jxl.server  # noqa: F401, E402  (registers the /yoshiaki/jxl/* routes)
except ImportError as e:
    logging.error(f"[yoshiaki-comfy] YoshiakiLoadImageJXL disabled: {e} (pip install pillow-jxl-plugin)")
    _LOAD_JXL_NODE_CLASS_MAPPINGS, _LOAD_JXL_NODE_DISPLAY_NAME_MAPPINGS = {}, {}

# YoshiakiResolutionLatent: a failure here must not stop the rest of the pack.
try:
    from yoshiaki_resolution_latent.nodes import (  # noqa: E402
        NODE_CLASS_MAPPINGS as _RESLATENT_NODE_CLASS_MAPPINGS,
        NODE_DISPLAY_NAME_MAPPINGS as _RESLATENT_NODE_DISPLAY_NAME_MAPPINGS,
    )
    import yoshiaki_resolution_latent.server  # noqa: F401, E402  (registers /yoshiaki/resolution_latent/presets)
except Exception as e:
    logging.exception(f"[yoshiaki-comfy] YoshiakiResolutionLatent disabled: {e}")
    _RESLATENT_NODE_CLASS_MAPPINGS, _RESLATENT_NODE_DISPLAY_NAME_MAPPINGS = {}, {}

# YoshiakiInspyrenetRembg: a failure here must not stop the rest of the pack.
try:
    from yoshiaki_inspyrenet.nodes import (  # noqa: E402
        NODE_CLASS_MAPPINGS as _INSPYRENET_NODE_CLASS_MAPPINGS,
        NODE_DISPLAY_NAME_MAPPINGS as _INSPYRENET_NODE_DISPLAY_NAME_MAPPINGS,
    )
except Exception as e:
    logging.exception(f"[yoshiaki-comfy] YoshiakiInspyrenetRembg disabled: {e} (pip install pymatting)")
    _INSPYRENET_NODE_CLASS_MAPPINGS, _INSPYRENET_NODE_DISPLAY_NAME_MAPPINGS = {}, {}

NODE_CLASS_MAPPINGS = {
    **_WILDCARD_NODE_CLASS_MAPPINGS,
    **_LLM_NODE_CLASS_MAPPINGS,
    **_LLM_TRANSLATOR_NODE_CLASS_MAPPINGS,
    **_LORACAPTION_NODE_CLASS_MAPPINGS,
    **_WD14TAGGER_NODE_CLASS_MAPPINGS,
    **_SAVE_JXL_NODE_CLASS_MAPPINGS,
    **_LOAD_JXL_NODE_CLASS_MAPPINGS,
    **_RESLATENT_NODE_CLASS_MAPPINGS,
    **_INSPYRENET_NODE_CLASS_MAPPINGS,
}
NODE_DISPLAY_NAME_MAPPINGS = {
    **_WILDCARD_NODE_DISPLAY_NAME_MAPPINGS,
    **_LLM_NODE_DISPLAY_NAME_MAPPINGS,
    **_LLM_TRANSLATOR_NODE_DISPLAY_NAME_MAPPINGS,
    **_LORACAPTION_NODE_DISPLAY_NAME_MAPPINGS,
    **_WD14TAGGER_NODE_DISPLAY_NAME_MAPPINGS,
    **_SAVE_JXL_NODE_DISPLAY_NAME_MAPPINGS,
    **_LOAD_JXL_NODE_DISPLAY_NAME_MAPPINGS,
    **_RESLATENT_NODE_DISPLAY_NAME_MAPPINGS,
    **_INSPYRENET_NODE_DISPLAY_NAME_MAPPINGS,
}

nodes.EXTENSION_WEB_DIRS["yoshiaki-comfy"] = os.path.join(os.path.dirname(os.path.realpath(__file__)), 'js')

__all__ = ['NODE_CLASS_MAPPINGS', 'NODE_DISPLAY_NAME_MAPPINGS']
