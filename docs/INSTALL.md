# 安装与使用指南 / Installation Guide

## 一、环境要求
- Windows 10 / 11（64 位）
- Python 3.10+ 与 Pillow（`pip install pillow`）
- 自备原版 **RC Daredevil** 游戏文件（`RCDAREDEVIL.ISO` 或解压后的游戏文件夹，含 `RC Daredevil.exe` 与 `Home/`）
- （推荐，1080p 必须）自行下载 [dgVoodoo2](http://dege.freeweb.hu/dgVoodoo2/dgVoodoo2/) 2.87+，取出 `MS/x86/DDraw.dll` 与 `MS/x86/D3DImm.dll`

## 二、图形界面安装（推荐）
1. 在本目录运行：
   ```bash
   python launcher.py
   ```
2. 点击 **ISO...** 选择原版 `RCDAREDEVIL.ISO`，或点击 **Folder...** 选择已解压的游戏目录。
3. 在 **Language / 语言** 下拉框选择语言（`en` / `zh-CN` / `zh-TW` / `ja` / `es`）。
4. 勾选 **1080p HD Borderless**（默认开启；取消则保留原版 640×480）。
5. 点击 **Apply & Launch Game**，程序会自动输出到 `output/RC_Daredevil_HD/` 并启动游戏。
   - 若开启 1080p，首次启动前请把 `DDraw.dll` 与 `D3DImm.dll` 复制到 `output/RC_Daredevil_HD/`。

## 三、命令行安装
```bash
# 查看所有语言
python apply_patch.py --list-langs

# 直接从 ISO 生成简体中文 1080p 版
python apply_patch.py --input "D:\Games\RCDAREDEVIL.ISO" --lang zh-CN --hd

# 从解压目录生成英文原版分辨率（保留去广告与退出修复）
python apply_patch.py --input "D:\Games\RC_Daredevil" --output "output/RC_Daredevil_EN" --lang en --original-res
```

## 四、关于游戏内操控与原版设置
- 补丁默认 **保留原版 `config.cfg` 的所有操控/自动回正/灵敏度设置**。
- 游戏内按键提示：
  - **`Right Shift`**：开关自动回正（原版默认开启 `autolevel="1"`）。
  - **`Left Shift`**：快速转向（按住配合方向键可快速翻滚转向）。
- `launcher.py` 启动时自动启用 Windows **1ms 多媒体定时器精度** 与 **`HIGH_PRIORITY_CLASS`**，退出后自动恢复。

## 五、常见问题
- **提示找不到 `RC Daredevil.exe`**：请确认选择了正确的原版 ISO 或含 `RC Daredevil.exe` 的游戏根目录。
- **中文变成方块/系统黑体**：确认 `fonts/ZCOOLKuaiLe-Regular.ttf` 存在且通过 `launcher.py` 启动（启动器会自动调用 `AddFontResourceW`）。
- **切屏后黑边或闪动**：确认 `output/RC_Daredevil_HD/dgVoodoo.conf` 中 `FullscreenAttributes = fake`、`ScalingMode = stretched_ar`、`dgVoodooWatermark = false` 未被改动。
