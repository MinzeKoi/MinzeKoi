# 上线与维护指南（MinzeKoi/MinzeKoi 完整版）

本仓库已包含全套 **NixOS × Niri 终端风个人主页** 与配套自动化脚本：

| 模块 | 文件 | 说明 |
| :--- | :--- | :--- |
| Hero 终端卡片 | `assets/nix-terminal-{dark,light}.svg` | 动态年龄、热力学彩蛋、4 套交互式强调色、滚动 Quote |
| 原生零裂图统计 | `assets/nix-stats-{dark,light}.svg` | GitHub 数据 + Carnot 效率条 + 语言占比（不依赖第三方 Vercel） |
| 置顶仓库卡片 | `assets/nix-repo-card-{dark,light}.svg` | `NixOS-Configuration-Public` 原生卡片 |
| Niri 桌面预览 | `assets/niri-rice-preview.svg` | 折叠展示的高还原度预览稿（可替换为真实 `assets/niri-rice.png`） |
| 仓库封面图 | `assets/social-preview-nixos-config.png` | `1280×640`，可直接上传为 `NixOS-Configuration-Public` Social Preview |
| 交互式主题/Quote | `scripts/update_theme.py` + `interact.yml` | 访客点徽章开 Issue 自动切换配色或随机换 Quote |
| 互动访客签到墙 | `scripts/update_guestbook.py` + `guestbook.yml` | `$ last -n 8` 自动记录访客、过滤注入并关闭 Issue |
| WakaTime 进度条 | `scripts/update_wakatime.py` + `wakatime.yml` | 配置 Secret 后每日自动更新 ASCII 进度条 |
| 本地完整预览 | `docs/preview.html` | 双击用浏览器打开即可切换深浅色预览全套成品 |

---

## 1. 本地先看成品

直接用浏览器打开 `docs/preview.html`，右上角可切换 **Dark / Light** 主题预览所有卡片与交互区块。

---

## 2. 创建并推送到 GitHub

新建同名 Public 仓库 **`MinzeKoi/MinzeKoi`**，然后运行：

```bash
cd /home/minze/.gemini/antigravity/scratch/MinzeKoi
git init -b main
git add .
git commit -m "feat: full NixOS x Niri terminal profile suite"
git remote add origin https://github.com/MinzeKoi/MinzeKoi.git
git push -u origin main
```

---

## 3. 开启 GitHub Actions 写入权限（必做）

打开 `https://github.com/MinzeKoi/MinzeKoi/settings/actions` → **Workflow permissions** → 选择 **Read and write permissions** → **Save**。

---

## 4. 首次手动运行的工作流

进入 **Actions** 页面：
1. **Generate NixOS Contribution Snake** → **Run workflow**（创建 `output` 分支生成 NixOS 蓝贪吃蛇）
2. **Update Native NixOS Stats SVGs** → **Run workflow**（拉取你的真实 Star / Repo / 语言占比）
3. **Update NixOS Terminal SVG** → **Run workflow**（验证每日年龄更新）

---

## 5. 配置标签 & 测试互动玩法

在 **Issues → Labels** 中新建：
- `guestbook`（颜色 `#5277C3`）
- `theme`（颜色 `#7EBAE4`）

之后即可直接测试主页的 `$ ssh guest@nixos --sign` 签到墙和 5 个主题/Quote 切换徽章。

---

## 6. 可选 Secret / Variable（接实时数据）

### WakaTime 编程时长进度条
- 在 **Settings → Secrets and variables → Actions → Secrets** 新增 `WAKATIME_API_KEY`。

### 可选 `lowlighter/metrics` 静态全景图
- `.github/workflows/metrics.yml` 已备好模板，需要配置 `METRICS_TOKEN` 后在 Actions 手动触发。

---

## 7. 上传仓库 Social Preview 封面图

1. 打开 `https://github.com/MinzeKoi/NixOS-Configuration-Public/settings`
2. 找到 **Social preview** → **Edit → Upload an image**
3. 上传本仓库的 **`assets/social-preview-nixos-config.png`**（`1280×640`）。
