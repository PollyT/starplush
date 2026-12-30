# Changelog

## 0.2.0 — 2026-12-31

Windows x64 support for the same WorkBuddy AI 5.13.4 skin, still via its loopback CDP port without touching `app.asar`.

- Added `starplushctl.ps1` and `apply.cmd` / `pause.cmd` / `restore.cmd` for Windows. The controller finds WorkBuddy AI's versioned `WorkBuddyAI-app.exe`, uses WorkBuddy's bundled Node 22+, restarts the app with `WORKBUDDY_REMOTE_DEBUGGING_PORT` (default 39223), waits for CDP, injects with retries and starts the watcher.
- `pause` removes the style and pet without restarting; `restore` removes them, closes the debug instance and reopens WorkBuddy normally. The original macOS `.command` / `.sh` flow is unchanged.
- Windows restarts launch the visible main window; logs and state go to `%USERPROFILE%\.starplush-workbuddy\` instead of `~/.starplush-workbuddy`.
- Verified on local Windows 10 x64 with WorkBuddy AI 5.13.4: `apply -Yes`, `status`, `pause` → `未注入` → `apply -Yes` again without restarting, `restore -Yes`, debug-port open/close, watcher process and a real WorkBuddy window screenshot with the day theme and pixel icons. The Windows conversation-page cat was not separately opened in a new conversation.

## 0.1.0 — 2026-12-29

首个 WorkBuddy Desktop 适配版本，基于 `@local/starplush` 0.2.4。

- 日用 / 夜用两套 WorkBuddy 设计令牌（`--wb-*`、`--cr-*`），覆盖侧栏、首页、输入卡、弹层、代码块和常见控件。
- 33 个多色像素图标，映射到侧栏、顶栏、模式切换、输入卡和常见带 `aria-label` 的按钮；日/夜各一套颜色。
- 对话页专属的粉色像素猫 + 打字气泡动画；空白首页不显示。
- 通过本机回环 CDP 注入，不改 `app.asar`；提供 `apply.command` / `pause.command` / `restore.command` 与后台 watcher。
- 在隔离的 WorkBuddy 5.13.4 配置中验证了首页日/夜视觉、图标和气泡动画；随后在真实 WorkBuddy 主窗口（1200×800）套用并确认对话页生效。
- 实机修正：`.conversation-shell` 及其外层写死的白底改为星棉猫底色 + 光晕；小猫从固定浮层改为 `.conversation-shell` 内的背景层，位于消息文字下方，全尺寸显示、不再按窗口宽度缩小/隐藏。
- 注入器改进：启动页面未就绪时 `apply.command` 自动重试（最多 15 次）；watcher 检查小猫是否已放进对话层；主进程识别只认 Electron 主程序、不再把 sidecar 当界面；日志去掉 URL 查询参数。
