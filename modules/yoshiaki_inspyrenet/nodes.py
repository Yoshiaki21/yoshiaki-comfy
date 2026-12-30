"""YoshiakiInspyrenetRembg: background removal with InSPyReNet (SwinB)."""

import hashlib
import importlib.util
import logging
import os
import urllib.request

import comfy.model_management as mm
import comfy.model_patcher
import comfy.utils
import folder_paths
import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image

from .inspyrenet import InSPyReNet_SwinB

# numba (via pymatting) is slow to import, so only check for it here and import on first use.
if importlib.util.find_spec("pymatting") is None:
    raise ImportError("No module named 'pymatting'")

NODE_VERSION = "1.0.0"
MODEL_FOLDER = "inspyrenet"
BASE_SIZE = 1024
CKPT_NAME = "ckpt_base.pth"
CKPT_MD5 = "d692e3dd5fa1b9658949d452bebf1cda"
CKPT_URL = "https://github.com/plemeri/transparent-background/releases/download/1.2.12/ckpt_base.pth"
MEAN = (0.485, 0.456, 0.406)
STD = (0.229, 0.224, 0.225)

# Paths from extra_model_paths.yaml are registered earlier, so they stay first in the list.
folder_paths.add_model_folder_path(MODEL_FOLDER, os.path.join(folder_paths.models_dir, MODEL_FOLDER))

_patcher = None


def _md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _find_checkpoint():
    for d in folder_paths.get_folder_paths(MODEL_FOLDER):
        p = os.path.join(d, CKPT_NAME)
        if os.path.isfile(p):
            return p
    # Weights the original node already downloaded.
    home = os.environ.get("TRANSPARENT_BACKGROUND_FILE_PATH", os.path.expanduser("~"))
    p = os.path.join(home, ".transparent-background", CKPT_NAME)
    return p if os.path.isfile(p) else None


def _download_checkpoint():
    d = folder_paths.get_folder_paths(MODEL_FOLDER)[0]
    os.makedirs(d, exist_ok=True)
    dst = os.path.join(d, CKPT_NAME)
    tmp = dst + ".part"
    logging.info(f"[yoshiaki-comfy] InSPyReNet: downloading {CKPT_URL} -> {dst}")
    try:
        with urllib.request.urlopen(CKPT_URL, timeout=60) as r, open(tmp, "wb") as f:
            pbar = comfy.utils.ProgressBar(int(r.headers.get("Content-Length") or 0) or 1)
            while chunk := r.read(1 << 20):
                mm.throw_exception_if_processing_interrupted()
                f.write(chunk)
                pbar.update(len(chunk))
        if _md5(tmp) != CKPT_MD5:
            raise RuntimeError("InSPyReNet: checkpoint md5 mismatch, please try again")
        os.replace(tmp, dst)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return dst


def _get_patcher():
    global _patcher
    if _patcher is None:
        path = _find_checkpoint() or _download_checkpoint()
        model = InSPyReNet_SwinB(depth=64, pretrained=False, base_size=[BASE_SIZE, BASE_SIZE])
        model.load_state_dict(torch.load(path, map_location="cpu", weights_only=True), strict=True)
        model.eval().requires_grad_(False)
        _patcher = comfy.model_patcher.ModelPatcher(
            model, load_device=mm.get_torch_device(), offload_device=mm.unet_offload_device())
        logging.info(f"[yoshiaki-comfy] InSPyReNet: loaded {path}")
    return _patcher


def _predict_alpha(patcher, rgb):
    """rgb: HWC uint8 -> HW float32 (0-1)."""
    h, w = rgb.shape[:2]
    # PIL bilinear, like upstream. torch interpolate gives different edges.
    x = np.array(Image.fromarray(rgb).resize((BASE_SIZE, BASE_SIZE), Image.BILINEAR), dtype=np.float32)
    x = (x / 255.0 - np.array(MEAN, np.float32)) / np.array(STD, np.float32)
    x = torch.from_numpy(x.transpose(2, 0, 1)).unsqueeze(0).to(patcher.load_device, torch.float32)
    pred = F.interpolate(patcher.model(x), (h, w), mode="bilinear", align_corners=True)
    return pred[0, 0].float().cpu().numpy()


class YoshiakiInspyrenetRembg:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": ("IMAGE",),
                "use_threshold": ("BOOLEAN", {"default": False, "tooltip": "OFF: soft edges with foreground color correction. ON: hard black/white mask."}),
                "threshold": ("FLOAT", {"default": 0.5, "min": 0.0, "max": 1.0, "step": 0.01, "tooltip": "Used only when use_threshold is ON."}),
            },
        }

    RETURN_TYPES = ("IMAGE", "MASK")
    FUNCTION = "remove_background"
    CATEGORY = "yoshiaki-comfy/image"

    def remove_background(self, image, use_threshold, threshold):
        patcher = _get_patcher()
        # The model has no comfy.ops layers, so partial (lowvram) loading is not possible.
        mm.load_models_gpu([patcher], force_full_load=True)
        pbar = comfy.utils.ProgressBar(image.shape[0])
        out = []
        for img in image:
            mm.throw_exception_if_processing_interrupted()
            rgb = np.clip(255.0 * img[..., :3].cpu().float().numpy(), 0, 255).astype(np.uint8)
            alpha = _predict_alpha(patcher, rgb)
            if use_threshold:
                alpha = (alpha > threshold).astype(np.float32)
            else:
                from pymatting import estimate_foreground_ml
                fg = estimate_foreground_ml(rgb / 255.0, alpha)
                rgb = (255 * np.clip(fg, 0.0, 1.0) + 0.5).astype(np.uint8)
            rgba = np.dstack([rgb, (alpha * 255).astype(np.uint8)])
            out.append(torch.from_numpy(rgba.astype(np.float32) / 255.0))
            pbar.update(1)
        result = torch.stack(out)
        return (result, result[..., 3])


NODE_CLASS_MAPPINGS = {"YoshiakiInspyrenetRembg": YoshiakiInspyrenetRembg}
NODE_DISPLAY_NAME_MAPPINGS = {"YoshiakiInspyrenetRembg": "Yoshiaki Inspyrenet Rembg"}
