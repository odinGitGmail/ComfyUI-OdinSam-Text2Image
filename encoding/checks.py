"""加载后的规格核对：只比隐藏维和 VAE 通道，不看文件名。"""

from __future__ import annotations


def _first_linear_in(module):
    if module is None:
        return None
    in_features = getattr(module, "in_features", None)
    if isinstance(in_features, int) and in_features > 0:
        return in_features
    children = getattr(module, "children", None)
    if callable(children):
        for child in children():
            found = _first_linear_in(child)
            if found:
                return found
    return None


def expected_context_dim(model):
    """底模吃进文本条件的最后一维。认不出结构时返回 None，不做误报。"""
    getter = getattr(model, "get_model_object", None)
    if not callable(getter):
        return None
    try:
        diffusion = getter("diffusion_model")
    except Exception:
        return None
    for name in ("txt_in", "cap_embedder"):
        found = _first_linear_in(getattr(diffusion, name, None))
        if found:
            return found
    return None


def _cond_dim(conditioning):
    if not conditioning:
        return None
    tensor = conditioning[0][0]
    shape = getattr(tensor, "shape", None)
    if not shape:
        return None
    return int(shape[-1])


def check_conditioning(model, conditioning, side_label, family):
    expected = expected_context_dim(model)
    actual = _cond_dim(conditioning)
    if expected is None or actual is None or expected == actual:
        return
    raise RuntimeError(
        f"{side_label}的隐藏维是 {actual}，底模 {family.title} 需要 {expected}。"
        "请换与该底模同一代的文本编码器。CLIP 类型已按底模固定，改下拉不会生效。"
    )


def check_vae(vae, family):
    if vae is None:
        raise RuntimeError("VAE 无效：请外接 VAE。")
    parts = []
    channels = getattr(vae, "latent_channels", None)
    if isinstance(channels, int) and channels != family.channels:
        parts.append(f"通道数是 {channels}，底模需要 {family.channels}")
    ratio = None
    if hasattr(vae, "spacial_compression_encode"):
        try:
            ratio = vae.spacial_compression_encode()
        except Exception:
            ratio = None
    if isinstance(ratio, int) and ratio != family.spatial_ratio:
        parts.append(f"下采样是 {ratio}，底模需要 {family.spatial_ratio}")
    if parts:
        raise RuntimeError(
            f"VAE 与底模 {family.title} 不匹配：{'；'.join(parts)}。请换同一规格的 VAE。"
        )
