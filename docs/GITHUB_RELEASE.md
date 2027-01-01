# GitHub 安全发布清单 / GitHub Release Checklist

发布到公开 GitHub 仓库前，请逐项核对，确保**零版权风险**：

## ✅ 允许提交的文件
- `apply_patch.py`、`launcher.py`
- `locales/*.json`（纯文本社区翻译表）
- `templates/dgVoodoo.conf`（纯文本配置模板）
- `fonts/ZCOOLKuaiLe-Regular.ttf`（SIL OFL 1.1 开源字体）+ `fonts/README.md`
- `docs/INSTALL.md`、`docs/GITHUB_RELEASE.md`、`docs/images/*`（原创插图与流程图）
- `README.md`、`LICENSE`、`.gitignore`

## ❌ 严禁提交的文件（已写入 `.gitignore`）
- `*.iso` / `*.ISO` / `*.bin` / `*.cue`
- `RC Daredevil.exe` 及任何原版/改后 `.exe` / `.dll`（包括 `DDraw.dll`、`D3DImm.dll`）
- `Home/` 目录下的原版 `.ssm`、`.stx`、`.zon`、`.jpg`、`.bmp`、`.tga`、`.wav`、`.chm`、`.cat`
- `input/`、`output/`、`RC_Daredevil/`、`RC_Daredevil_HD_CN/`

## 推送前自检命令（PowerShell）
```powershell
cd F:\games\RCD\rc-daredevil-hd-patch
git status
# 确认没有任何 .exe / .dll / .iso / .stx / .ssm / .zon 文件出现在待提交列表中
git init
git add .
git status --short
```
