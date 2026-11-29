import folder_paths
from server import PromptServer

from . import wildcards


def _select_source(kwargs):
    """Returns (text to expand, expanded_at_runtime).

    The on-prompt hook (server.py) expands wildcard_text before queueing and
    switches mode to 'reproduce'. If mode is still 'populate' here, the hook
    could not do it -- wildcard_text is linked from another node (its value
    only exists now) or a linked seed could not be resolved -- so expand the
    runtime wildcard_text instead of the stale populated_text.
    """
    if kwargs.get('mode') == 'populate':
        return kwargs['wildcard_text'], True
    return kwargs['populated_text'], False


def _send_populated_feedback(kwargs, text):
    node_id = kwargs.get('unique_id')
    if node_id is None:
        return
    PromptServer.instance.send_sync("yoshiaki-node-feedback", {"node_id": str(node_id), "widget_name": "populated_text", "type": "STRING", "value": text})


class YoshiakiWildcardProcessor:
    @classmethod
    def INPUT_TYPES(s):
        return {"required": {
            "wildcard_text": ("STRING", {"multiline": True, "dynamicPrompts": False, "tooltip": "Enter a prompt using wildcard syntax."}),
            "populated_text": ("STRING", {"multiline": True, "dynamicPrompts": False, "tooltip": "The actual value passed during the execution of 'YoshiakiWildcardProcessor' is what is shown here. The behavior varies slightly depending on the mode. Wildcard syntax can also be used in 'populated_text'."}),
            "mode": (["populate", "fixed", "reproduce"], {"default": "populate", "tooltip":
                "populate: Before running the workflow, it overwrites the existing value of 'populated_text' with the prompt processed from 'wildcard_text'. In this mode, 'populated_text' cannot be edited.\n"
                "fixed: Ignores wildcard_text and keeps 'populated_text' as is. You can edit 'populated_text' in this mode.\n"
                "reproduce: This mode operates as 'fixed' mode only once for reproduction, and then it switches to 'populate' mode."
                }),
            "seed": ("INT", {"default": 0, "min": 0, "max": 0xffffffffffffffff, "tooltip": "Determines the random seed to be used for wildcard processing."}),
            "Select to add Wildcard": (["Select the Wildcard to add to the text"],),
        },
        "hidden": {"unique_id": "UNIQUE_ID"},
        }

    CATEGORY = "yoshiaki-comfy/Prompt"

    DESCRIPTION = ("The 'YoshiakiWildcardProcessor' processes text prompts written in wildcard syntax and outputs the processed text prompt.\n\n"
                   "TIP: Before the workflow is executed, the processing result of 'wildcard_text' is displayed in 'populated_text', and the populated text is saved along with the workflow. If 'wildcard_text' is connected from another node (or the seed cannot be resolved before queueing), the expansion happens at execution time instead, and the result is shown in 'populated_text' afterwards.")

    RETURN_TYPES = ("STRING", )
    RETURN_NAMES = ("processed text",)
    FUNCTION = "doit"

    @staticmethod
    def process(**kwargs):
        return wildcards.process(**kwargs)

    def doit(self, *args, **kwargs):
        source, at_runtime = _select_source(kwargs)
        populated_text = wildcards.process(text=source, seed=kwargs['seed'])
        if at_runtime:
            _send_populated_feedback(kwargs, populated_text)
        return (populated_text, )


class YoshiakiWildcardEncode:
    @classmethod
    def INPUT_TYPES(s):
        return {"required": {
            "model": ("MODEL",),
            "clip": ("CLIP",),
            "wildcard_text": ("STRING", {"multiline": True, "dynamicPrompts": False, "tooltip": "Enter a prompt using wildcard syntax."}),
            "populated_text": ("STRING", {"multiline": True, "dynamicPrompts": False, "tooltip": "The actual value passed during the execution of 'YoshiakiWildcardEncode' is what is shown here. The behavior varies slightly depending on the mode. Wildcard syntax can also be used in 'populated_text'."}),
            "mode": (["populate", "fixed", "reproduce"], {"tooltip":
                "populate: Before running the workflow, it overwrites the existing value of 'populated_text' with the prompt processed from 'wildcard_text'. In this mode, 'populated_text' cannot be edited.\n"
                "fixed: Ignores wildcard_text and keeps 'populated_text' as is. You can edit 'populated_text' in this mode\n."
                "reproduce: This mode operates as 'fixed' mode only once for reproduction, and then it switches to 'populate' mode."}),
            "Select to add LoRA": (["Select the LoRA to add to the text"] + folder_paths.get_filename_list("loras"), ),
            "Select to add Wildcard": (["Select the Wildcard to add to the text"], ),
            "seed": ("INT", {"default": 0, "min": 0, "max": 0xffffffffffffffff, "tooltip": "Determines the random seed to be used for wildcard processing."}),
        },
        "hidden": {"unique_id": "UNIQUE_ID"},
        }

    CATEGORY = "yoshiaki-comfy/Prompt"

    DESCRIPTION = ("The 'YoshiakiWildcardEncode' node processes text prompts written in wildcard syntax and outputs them as conditioning. It also supports LoRA syntax (<lora:name>, <lora:name:weight>, <lora:name:model_weight:clip_weight>), with the applied LoRA reflected in the model's output.\n\n"
                   "TIP: Before the workflow is executed, the processing result of 'wildcard_text' is displayed in 'populated_text', and the populated text is saved along with the workflow. If 'wildcard_text' is connected from another node (or the seed cannot be resolved before queueing), the expansion happens at execution time instead, and the result is shown in 'populated_text' afterwards.")

    RETURN_TYPES = ("MODEL", "CLIP", "CONDITIONING", "STRING")
    RETURN_NAMES = ("model", "clip", "conditioning", "populated_text")
    FUNCTION = "doit"

    @staticmethod
    def process_with_loras(**kwargs):
        return wildcards.process_with_loras(**kwargs)

    @staticmethod
    def get_wildcard_list():
        return wildcards.get_wildcard_list()

    def doit(self, *args, **kwargs):
        source, at_runtime = _select_source(kwargs)
        processed = []
        model, clip, conditioning = wildcards.process_with_loras(wildcard_opt=source, model=kwargs['model'], clip=kwargs['clip'], seed=kwargs['seed'], processed=processed)
        if at_runtime:
            _send_populated_feedback(kwargs, processed[0])
        return model, clip, conditioning, processed[0]


NODE_CLASS_MAPPINGS = {
    "YoshiakiWildcardProcessor": YoshiakiWildcardProcessor,
    "YoshiakiWildcardEncode": YoshiakiWildcardEncode,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "YoshiakiWildcardProcessor": "Yoshiaki Wildcard Processor",
    "YoshiakiWildcardEncode": "Yoshiaki Wildcard Encode",
}
