# RC Daredevil HD & Multi-Language Patch

![RC Daredevil HD Hero Banner](docs/images/hero_banner.jpg)

A clean, **open-source, legally safe** HD (1920×1080 borderless) & multi-language patcher for the classic 2001 PC game *RC Daredevil*.

> **中文简介**：这是一个开源、合法的 **RC Daredevil 1080p 高清无边框 + 多国语言补丁工具**。仓库**不包含**任何原版游戏文件、exe、贴图或音视频资源；玩家自备原版 `.ISO` 或解压目录，运行启动器即可一键生成对应语言与高清配置的可玩目录。

![Workflow Diagram](docs/images/workflow_diagram.png)

---

## ✨ Features / 主要特性

- **Multi-Language JSON Packs / 多国语言包**：Built-in `en`, `zh-CN`, `zh-TW`, `ja`, `es` (easy to extend by copying `locales/en.json`).
- **1080p Borderless HD Mode / 1080p 无边框假全屏**：Patches internal `ClipCursor` / `SDXDraw` dimensions + provides a tuned `dgVoodoo.conf` template (`FullscreenAttributes = fake`, `ScalingMode = stretched_ar`, zero watermark).
- **Centered Outlined HUD Banners / 居中描边 HUD**：Regenerates all 21 `Fonts/*.tga` HUD labels & pre-game banners with crisp dark outlines so they never blend into bright sky/trees, and fixes `imgstretch` alpha-channel loss.
- **Defunct Promo Cleanup / 清理失效退出广告**：Removes the defunct 2001 `arushgames.com` exit promo screens (`InterfaceQuit2/3/4`) and clears the dead `http://www.sunstorm.net` URL.
- **System-Level Frame Pacing / 系统级帧率优化**：`launcher.py` enables Windows `timeBeginPeriod(1)` (1ms timer precision) and `HIGH_PRIORITY_CLASS` while the game runs, keeping original gameplay settings (`autolevel`, sensitivity) untouched.

![Supported Languages](docs/images/languages_card.png)

---

## 🚀 Quick Start / 快速上手

1. **Install Python dependencies / 安装依赖**：
   ```bash
   pip install pillow
   ```
2. **Launch the GUI patcher / 打开图形启动器**：
   ```bash
   python launcher.py
   ```
   Select your own `RCDAREDEVIL.ISO` (or extracted `RC_Daredevil/` folder), choose a **Language**, toggle **1080p HD Borderless**, and click **Apply & Launch Game**!
3. **Optional (Recommended for 1080p)**: Download [dgVoodoo2](http://dege.freeweb.hu/dgVoodoo2/dgVoodoo2/) (2.87+) and place `DDraw.dll` and `D3DImm.dll` into `output/RC_Daredevil_HD/`.

CLI usage / 命令行用法：
```bash
python apply_patch.py --list-langs
python apply_patch.py --input RCDAREDEVIL.ISO --lang zh-CN --hd
python apply_patch.py --input ./RC_Daredevil --output ./output/RC_Daredevil_HD --lang en --original-res
```

---

## 📚 Documentation / 详细文档

- [Installation Guide / 详细安装与排障指南](docs/INSTALL.md)
- [GitHub Publishing Checklist / GitHub 安全发布指南](docs/GITHUB_RELEASE.md)
- [Font License Note / 字体许可说明](fonts/README.md)

---

## ⚖️ Legal Notice / 版权声明

This repository contains **only** original Python scripts, configuration templates, documentation, open-source fonts (SIL OFL 1.1), and community translation JSON tables. It does **not** include or distribute any copyrighted binaries, textures, models, maps, or audio from *RC Daredevil*. All trademarks and game assets remain the property of their respective rights holders. Users must supply their own legally obtained copy of the game.

---

## 🗺️ Roadmap / 后续路线

- [x] GitHub-safe patcher & GUI language selector (`en`, `zh-CN`, `zh-TW`, `ja`, `es`)
- [x] 1080p borderless fullscreen + defunct exit page cleanup + 1ms timer launcher
- [ ] Full in-menu language switcher & additional community translations
- [ ] **Phase 2**: Modern **Godot 4** stylized cute-3D remake MVP (open-source code, original/clean-room 3D art)
