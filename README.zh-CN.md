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
    ComfyUI <b>文生图整合节点</b>：内部加载 CLIP，支持文本 / Qwen / Z-Image / Flux 视觉编码，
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

## 按底模阅读

总表只作索引。每套底模的接线、文生图、文加图和采样都写在单独的说明里。

| 底模 | 中文 | English |
| --- | --- | --- |
| Qwen Image 一代 | [用法](docs/qwen-image.zh-CN.md) | [Guide](docs/qwen-image.md) |
| Qwen Image 2.1 | [用法](docs/qwen-image-2.1.zh-CN.md) | [Guide](docs/qwen-image-2.1.md) |
| Flux.1 Dev / Schnell | [用法](docs/flux-1.zh-CN.md) | [Guide](docs/flux-1.md) |
| Flux 2 与 Flux 3 | [用法](docs/flux-2-and-3.zh-CN.md) | [Guide](docs/flux-2-and-3.md) |
| Z-Image | [用法](docs/z-image.zh-CN.md) | [Guide](docs/z-image.md) |
| Z-Image 像素空间 | [用法](docs/z-image-pixel.zh-CN.md) | [Guide](docs/z-image-pixel.md) |

## 功能

| 能力 | 说明 |
|------|------|
| 内部 CLIP | 只选 CLIP 文件。CLIP 类型按底模支持表决定，`clip_type` 下拉不生效 |
| 处理类型 | `文本`（默认）/ `Qwen视觉` / `Qwen2.1视觉` / `ZImage视觉` / `Flux视觉` |
| 提示词 | 正向 / 负向；可外接字符串 |
| 图像口 | `Qwen视觉` 只显示 `image`；`Qwen2.1视觉` 与 `Flux视觉` 显示三张图；`ZImage视觉` 再加 `CLIP_VISION`。需安装 OdinSamKit 才按类型显隐 |
| Z-Image 文生图 | 处理类型`文本`。像素空间同一套文本编码，采样结果直接当图像，不经过 VAE |
| 不支持 | AuraFlow 不在支持表内。接进 `model` 会报不在支持列表，请用官方节点 |
| Qwen Image 2.1 | 文生图：CLIP 文件用 Qwen3-VL-8B，处理类型「文本」。参考图用 `Qwen2.1视觉`，空 Latent 跟第一张图 |
| Flux | Flux.1 要再选第二文本编码器（按权重识别，不看文件名）。Flux 2 / 3 仍是单个 CLIP。参考图用「Flux视觉」，最多三张，出图尺寸用面板宽高 |
| 外接条件 | `positive_conditioning` / `negative_conditioning` 接上则跳过对应内部编码 |
| 采样 | 同类参数：步数、cfg、采样器、调度器。默认 4 步 / cfg 1 / euler / simple，只适合 Qwen 2.1 Turbo 这类。节点不会按底模改步数和 cfg。Qwen 一代通常要加步数并提高 cfg，负向提示词只在 cfg 大于 1 时才明显。Flux.1 Dev 通常要加步数，cfg 仍常为 1。Schnell 可以维持 4 步、cfg 1 |
| Latent | 按底模支持表决定，不手选。Qwen 一代 / Z-Image / Flux.1 为 16 通道 ÷8；Qwen 2.1 为 64 通道 ÷16；Flux 2 / 3 为 128 通道 ÷16；Z-Image 像素空间为 3 通道、与画面同尺寸。下拉仍保留，避免旧工作流错位 |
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
节点内选择 CLIP 文件，处理类型=文本，填写提示词
节点输出 图像 → [预览图像]
```

Qwen Image 一代请使用匹配的 UNet / VAE。2.1 的 CLIP 文件须是 Qwen3-VL-8B，并换 2.1 的 VAE。CLIP 类型和空 Latent 按底模决定，不用手选。

## 许可证

MIT
