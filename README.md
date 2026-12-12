# LexiCheck · 全自动每日更新英文自学 PWA（GitHub Pages 免费版）

本仓库托管你的苹果原生风英文自学软件，并通过 GitHub Actions **每天早上 8:00 自动抓取 TED、TED-Ed、Kurzgesagt、Vox 的最新英文视频**写入 `videos.json`，联网自动刷新片库，断网 100% 离线可用。

## 4 步免费开启（无需 Xcode、无需电脑命令行）

1. 在 Safari 或电脑浏览器打开 `https://github.com/new` 新建一个 **Public（公开）** 仓库（例如命名为 `lexicheck`）。
2. 点 **uploading an existing file**，把解压后的所有文件（包含 `index.html`、`manifest.json`、`sw.js`、`icon.svg`、`videos.json`、`scripts` 文件夹和 `.github` 文件夹）上传并点 **Commit changes**。
3. 开启自动托管网站：进仓库顶部 **Settings → Pages** → Source 选 `Deploy from a branch`，Branch 选 `main` / `/ (root)` 点 **Save**。等 1 分钟页面顶部会出现你的永久免费网址 `https://你的用户名.github.io/lexicheck/`。
4. 立即触发一次抓新片：点仓库顶部 **Actions** → 选中 **Daily Update YouTube English Videos** → 点 **Run workflow**，几秒后就会自动抓取最新 16 集视频；以后每天早上 8:00 都会全自动更新！
