# 星棉猫 Starplush · WorkBuddy 版

把 DSH 的星棉猫外观搬到 **WorkBuddy AI 桌面端**：柔粉 / 淡紫日/夜两套配色、会换成像素风的常用图标，以及只在对话页出现的粉色小猫和打字气泡。支持 macOS 与 Windows x64。

> 同项目另有一套给 **WorkBuddy 产出的 HTML 报告 / 看板** 套主题的 `workbuddy-skill`，不在本仓库；本目录是给 **WorkBuddy 应用界面本身** 换肤，两者不冲突。

![日用](docs/preview-day.png)

![夜用](docs/preview-night.png)

![对话页小猫与打字气泡局部（素材示意；实机上小猫在消息文字下方）](docs/preview-pet.png)

## macOS 快速开始

1. **先保存 WorkBuddy 里正在进行的任务。** 第一次套用会退出并重新打开 WorkBuddy。
2. 双击 **`apply.command`**。
   - 会弹出确认框；确认后 WorkBuddy 以带本机调试端口的方式重开，星棉猫自动注入。
   - 之后 WorkBuddy 内部刷新、打开新窗口会自动补上样式。
3. 恢复原生外观：双击 **`restore.command`**（同样会先确认，再退出并用正常方式重开 WorkBuddy）。
4. 只想临时停一下：双击 **`pause.command`**，不重启，只移除样式和小猫；再次双击 `apply.command` 即可套回。

也可以把 `apply.command` 拖到终端窗口，或在项目目录里运行：

```bash
bash starplushctl.sh apply
bash starplushctl.sh pause
bash starplushctl.sh restore
```

无交互模式（不弹确认框，适合脚本）：

```bash
bash starplushctl.sh apply --yes
bash starplushctl.sh restore --yes
```

> `apply.command` 在 macOS 上首次运行可能被系统拦住（“无法打开，因为无法验证开发者”之类）：在终端里执行  
> `chmod +x *.command *.sh inject.mjs`  
> 再运行 `bash apply.command`。

## Windows 快速开始

适用于 Windows x64 上的 WorkBuddy AI 5.13.4（界面主程序 `WorkBuddyAI-app.exe`）。

1. **先保存 WorkBuddy 里正在进行的任务。** 第一次套用会关闭并重新打开 WorkBuddy。
2. 双击 **`apply.cmd`**。
   - 脚本会关闭当前 WorkBuddy，带上本机调试端口重新打开，等页面就绪后注入星棉猫（最多自动重试 15 次）。
   - 之后 WorkBuddy 内部刷新、打开新窗口会自动补上样式；如果窗口收进了系统托盘，先从托盘图标打开。
3. 恢复原生外观：双击 **`restore.cmd`**（移除注入并正常重开 WorkBuddy）。
4. 只想临时停一下：双击 **`pause.cmd`**，不重启，只移除样式和小猫；再次双击 `apply.cmd` 套回。

也可以在 PowerShell 中运行：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\starplushctl.ps1 apply
powershell -NoProfile -ExecutionPolicy Bypass -File .\starplushctl.ps1 pause
powershell -NoProfile -ExecutionPolicy Bypass -File .\starplushctl.ps1 restore
powershell -NoProfile -ExecutionPolicy Bypass -File .\starplushctl.ps1 status
```

不弹确认框（脚本用）：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\starplushctl.ps1 apply -Yes
powershell -NoProfile -ExecutionPolicy Bypass -File .\starplushctl.ps1 restore -Yes
```

脚本会自己找 WorkBuddy 的版本目录，并用 WorkBuddy 自带的 Node 22+ 来跑 `inject.mjs`，不需要另装 Node。

## 它到底改了什么

- **不改 `app.asar`、不改应用签名、不覆盖 WorkBuddy 安装文件。**
- 只在本次运行中：
  1. 通过 WorkBuddy 自带的调试入口（官方环境变量 `WORKBUDDY_REMOTE_DEBUGGING_PORT`）打开一个仅监听 `127.0.0.1` 的 CDP 端口，默认 `39223`；
  2. 向 WorkBuddy 的 renderer 插入一个 `<style id="starplush-workbuddy-style">`，里面是日/夜 `--wb-*`、`--cr-*` 设计令牌和 `--sp-i-*` 像素图标；
  3. 插入一个 `#starplush-pet` 浮层。它由 CSS 的 `:has(.conversation-input__box)` 控制：空白首页不显示，进入带对话输入框的对话页才显示；样式与 DSH 版的爱心 + 三个点动画一致，`prefers-reduced-motion` 时静态显示。
- 一个后台 watcher 会在窗口刷新/新窗口打开时重新注入；macOS 用 `starplushctl.sh`，Windows 用 `starplushctl.ps1`，两者都调用同一个 `inject.mjs`。`pause` / `restore`（Windows 对应 `pause.cmd` / `restore.cmd`）会先停掉 watcher。WorkBuddy 完全退出约 20 秒后 watcher 自行结束，下次启动要重新 `apply`。
- `pause`（或 `restore` 完成前）移除 `style`、`#starplush-pet` 和 `data-starplush` 属性即回到原生。
- Windows 脚本在重开 WorkBuddy 时会移除继承来的 `ELECTRON_RUN_AS_NODE`，避免 Electron 被当成 Node 运行；正常关闭或恢复时不会带上调试端口。

### 为什么不能像 DSH 那样做成插件直接装

WorkBuddy 的主题目录在云端，应用里没有“导入本地主题包”的入口；它的界面图标是内联 SVG，也没有 DSH 那种 `dsw-icon-*` 的稳定替换接口。所以这里沿用社区常见的本机 CDP 注入方案：**不碰安装包，可随时移除**，代价是每次应用重启后需要再运行一次 `apply.command` / `apply.cmd`（已经在调试会话里时是直接套用，不再重启）。调试端口在 WorkBuddy 打开期间保持开启；彻底关闭它就是正常退出 WorkBuddy。

## 已验证 / 待验证

本包针对 **WorkBuddy AI 5.13.4**（Electron 37.10.3 / Chrome 138）开发和验证，macOS 与 Windows 同版本。

已验证（macOS，2026-12-29）：
- 在一个隔离的临时 WorkBuddy 配置里通过 CDP 注入成功；空白首页的日用 / 夜用配色和像素图标已用实际截图核对（见上方两张预览）。
- 图标采用原版**多色像素 SVG**（不是单色遮罩），日/夜各一套；猫和打字气泡展示了爱心 → 一个点 → 两个点 → 三个点，并在约 5.2 秒后清空重播。
- **在真实 WorkBuddy AI 5.13.4 主窗口（1200×800）上套用成功**：对话页侧栏、输入卡和像素图标生效；`.conversation-shell` 及其外层原本写死的白底已改成星棉猫底色 + 淡粉（夜用淡紫）光晕。
- 对话页的小猫现在是 `.conversation-shell` 里的背景层，位于消息文字下方，不再遮挡正文、输入框或按钮；全尺寸显示，不再因窗口宽度缩小或隐藏（`z-index: 0`，消息主体 `z-index: 1`）。真实 WorkBuddy 对话页已确认能看到小猫和打字气泡。此前 `docs/preview-pet.png` 仍是在隔离实例里用临时 `.conversation-input__box` 标记拍的局部，用来展示气泡素材，不代表真实对话内容。
- `apply.command` / `pause.command` 的注入、按下 `--remove` 恢复、watcher 在样式被移除后自动补回，以及调试端口下的暂停流程都已验证。

已验证（Windows，2026-12-31，本机 Windows 10 x64 + WorkBuddy AI 5.13.4）：
- `starplushctl.ps1 apply -Yes` 关闭正在运行的 WorkBuddy，用 `WORKBUDDY_REMOTE_DEBUGGING_PORT=39223` 可见地重开；CDP 出现后 `inject.mjs` 注入成功，`status` 显示 `✓ 已注入`，watcher 在后台运行。
- 真实 WorkBuddy 主窗口截图确认：柔粉 / 淡紫首页配色、侧栏与输入卡、像素图标已经换肤。
- `pause` 会停掉 watcher 并移除样式，`status` 变为 `· 未注入`；此时再 `apply -Yes` 不重启 WorkBuddy，直接重新注入并恢复 watcher。
- `restore -Yes` 移除样式、关闭调试端口并用原生外观重开；随后再次 `apply -Yes` 可重新套用。
- 调试端口只监听 `127.0.0.1`；完全退出 WorkBuddy 后 watcher 会自动结束。

**没有实测的部分**：没有主动在真实账号里新建对话（避免产生对话记录），因此 Windows 对话页里的小猫与打字气泡只沿用了与 macOS 相同的 CSS / DOM 注入逻辑，没有在 Windows 的新对话里单独确认。首次启动时如果页面还没准备好，`apply` 会自动重试注入（最多 15 次）。

其他注意：
- WorkBuddy 的不同窗口（设置、独立窗口等）会分别注入；目前只核对了主窗口。
- 如果 WorkBuddy 官方“外观”里同时选了另一个个性皮肤，请切回默认/跟随系统，避免两套样式互相覆盖。
- WorkBuddy 升级可能改动类名；如果换肤突然大面积失效，先 `restore`，把版本号告诉助手再适配。
- 左下角账号头像和推广卡片在 WorkBuddy 的 Shadow DOM 里，使用宿主自带颜色（本包没有强行穿透它们）。

## 图标范围

DSH 版有 118 个字形；WorkBuddy 的图标是内联 path，没有可按 glyph 批量替换的选择器，所以这里选用了 **33 个**映射到首页/侧栏/输入卡常见的稳定位置和常见按钮 `aria-label`：

- 侧栏顶部：收起侧栏、搜索、筛选
- 侧栏入口：New Task / Schedule / Library / Plugin
- 模式切换：Work / Code
- 顶栏：打开右侧面板
- 输入卡：更多操作（+）、模型、Group、Default、各下拉箭头
- 常见按钮：设置、关闭、复制、删除、刷新、下载、上传、分享、停止、暂停、继续、全屏、帮助、信息、置顶、取消置顶、链接、保存、编辑、警告

没有列出的图标保留 WorkBuddy 原图标，并继承主题的文字颜色。图标来自 `@local/starplush` 0.2.4 的同一套多色像素字形（`icons.css` 里是完整 data URI，不需要联网）。

## 文件

| 文件 | 作用 |
|---|---|
| `apply.command` / `pause.command` / `restore.command` | macOS 一键套用 / 临时移除 / 恢复 |
| `starplushctl.sh` | macOS 三个命令的共同实现 |
| `apply.cmd` / `pause.cmd` / `restore.cmd` | Windows 一键套用 / 临时移除 / 恢复 |
| `starplushctl.ps1` | Windows 控制脚本：查找 WorkBuddy 与自带 Node、带调试端口重开、注入、watcher、暂停与恢复 |
| `inject.mjs` | 无依赖 Node 脚本；连接本机 CDP，注入 / 查看 / 移除 / 持续监听 |
| `starplush.css` | 日/夜配色令牌、WorkBuddy 组件补丁、小猫与气泡动画 |
| `icons.css` | 33 个像素图标的日/夜 data URI 与选择器 |
| `assets/cat.svg` | 粉色像素猫（32×40） |
| `assets/heart.svg` | 气泡里的粉色爱心（11×9） |
| `docs/preview-*.png` | 首页实际截图；小猫局部用于展示素材，实机位置在消息文字下方 |
| `docs/preview-pet.gif` | 打字气泡动效预览（与 DSH 版共用） |

直接排查时可用：

```bash
node inject.mjs --port 39223 --status
node inject.mjs --port 39223 --watch --exit-when-gone
node inject.mjs --port 39223 --remove
```

Windows 也可以用 `powershell -NoProfile -ExecutionPolicy Bypass -File .\starplushctl.ps1 status`。

## 自动化里会用到的环境变量

| 变量 | 默认 | 说明 |
|---|---|---|
| `STARPLUSH_PORT` | `39223` | CDP 调试端口 |
| `STARPLUSH_WORKBUDDY_APP` | 自动查找 | macOS 为 WorkBuddy `.app` 路径；Windows 为 `WorkBuddyAI-app.exe` 完整路径 |
| `STARPLUSH_NODE` | WorkBuddy 自带 Node → `node` | 执行注入器用的 Node（需 22+） |
| `STARPLUSH_STATE_DIR` | `~/.starplush-workbuddy` | watcher pid / 日志目录 |

- macOS 日志在 `~/.starplush-workbuddy/workbuddy.log` 与 `watch.log`。
- Windows 状态与日志在 `%USERPROFILE%\.starplush-workbuddy\`：`app.pid`、`watch.pid`、`watch.log`、`watch.err.log`、`workbuddy.out.log`、`workbuddy.err.log`。

## 许可与来源

- 主题、猫、爱心和像素图标都来自同项目的 DSH 插件 `@local/starplush` 0.2.4。仓库已公开可见，但 Starplush 仍为 `UNLICENSED`，并未授予再分发或商用许可；对外分发或商用前仍需确认参考图的商用授权与授权条款。
- 猫的轮廓来自用户提供的蓝猫参考图，已重画为粉色像素猫；不在本包内附带参考原图。
- WorkBuddy 是腾讯的产品；本包与其无关联，不含 WorkBuddy 的代码或资源，仅通过它提供的本机调试环境做外观注入。
