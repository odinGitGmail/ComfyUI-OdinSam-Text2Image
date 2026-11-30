<div align="center">
  <h1>Text2Image（文生图整合）</h1>
  <p>
    <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-yellow.svg"></a>
    <a href="pyproject.toml"><img alt="Version" src="https://img.shields.io/badge/version-0.2.0-blue.svg"></a>
    <a href="https://github.com/comfyanonymous/ComfyUI"><img alt="ComfyUI" src="https://img.shields.io/badge/ComfyUI-Custom%20Node-00b894.svg"></a>
    <a href="https://www.python.org/"><img alt="Python" src="https://img.shields.io/badge/Python-%3E%3D3.9-3776AB.svg"></a>
    <a href="https://registry.comfy.org"><img alt="Registry" src="https://img.shields.io/badge/Registry-odinsam--text2image-6c5ce7.svg"></a>
  </p>
  <p>
    <a href="README.md">English</a> ·
    <a href="README.zh-CN.md">中文</a>
  </p>
  <p>
    ComfyUI <b>文生图整合节点</b>：内部加载 CLIP，支持文本 / Qwen 视觉 / Z-Image 视觉编码，
    外接 <code>MODEL</code> + <code>VAE</code>，输出 <code>IMAGE</code>（接预览即可）。
  </p>
  <p>
    <b>节点：</b> <code>Text2Image</code> /
    文生图整合 (OdinSam)<br>
    <b>分类：</b> <code>OdinSam/Text2Image</code> ·
    <b>Registry：</b> <code>odinsam-text2image</code>
  </p>
  <p>
    <img src="docs/images/node.png" alt="文生图整合节点外观" width="420">
  </p>
</div>

## 功能

| 能力 | 说明 |
|------|------|
| 内部 CLIP | `clip_name` + `clip_type`（对齐官方加载 CLIP） |
| 处理类型 | `文本`（默认）/ `Qwen视觉` / `ZImage视觉` / `Flux视觉`（尚未内置，请外接条件） |
| 提示词 | 正向 / 负向；可外接字符串 |
| 图像口 | 可选；`Qwen视觉` 至少 `image`；`ZImage视觉` 最多 `image`/`image2`/`image3`，可选 `CLIP_VISION` |
| Z-Image 文生图 | `clip_type=lumina2` + 处理类型`文本` + `sd3_qwen`；**AuraFlow 请外接**后再接入 `model` |
| 外接条件 | `positive_conditioning` / `negative_conditioning` 接上则跳过对应内部编码 |
| 采样 | KSampler Advanced 同类参数；默认 4 步 / cfg 1 / euler / simple |
| Latent | `sd3_qwen`（16 通道，默认）或 `sd`（4 通道） |
| 输出 | `图像` → 预览节点 |
| OdinSamKit | 可选：分区折叠、中文标签、接线口显隐 |

## 与 OdinSamKit

**业务逻辑不依赖 KIT。** 未安装时节点仍可运行。

| 项 | 要求 |
|----|------|
| **最低 KIT 版本** | **OdinSamKit ≥ 0.2.0** |
| 探测 | 浏览器控制台：`window.OdinSamKit.version` |
| 关系 | **弱依赖 / 可选增强** |

不要求跟到每一个 KIT 小版本。嵌入配置含 `labels`、分区（`CLIP` / `提示词` / `模型`）、以及非文本时显示图像相关口。

## 安装

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/odinGitGmail/ComfyUI-OdinSam-Text2Image.git Text2Image
# 可选 UI 增强
git clone <OdinSamKit 地址> OdinSamKit
```

或把 `Text2Image`（以及可选的 `OdinSamKit`）放到 `custom_nodes` 后重启 ComfyUI。

也可通过 Registry / Manager 安装： **`odinsam-text2image`**。

节点菜单：**文生图整合 (OdinSam)**（分类 `OdinSam/Text2Image`）。

## 最小连线（文本）

```text
[加载 Diffusion 模型] → model
[加载 VAE]           → vae
节点内选择 CLIP 名称/类型，处理类型=文本，填写提示词
节点输出 图像 → [预览图像]
```

Qwen 文生图请使用匹配的 UNet / VAE，并将 `clip_type` 设为 `qwen_image`，`latent_kind` 用 `sd3_qwen`。

## 许可证

MIT
