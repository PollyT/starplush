# 星棉猫 Starplush

星棉猫 Starplush 的柔粉 / 淡紫主题、像素图标和小猫素材，分两个版本放在这个公开仓库里：**DSH 版**和 **WorkBuddy 版**。两个版本共用同一套视觉语言，但安装方式不同。

## 两个版本

### DSH 版 · `dsh/`

给 **DeepSeek Harness Desktop** 的外观插件（当前 `@local/starplush` 0.2.4）：日 / 夜两套主题 token、118 个像素产品图标、侧栏与空白首页的爱心品牌、对话区左上角的粉色像素小猫和打字气泡。

- 适用 DSH Desktop `0.4.0-rc.1`（`engines.dsh: ^0.4.0-rc.1`）。
- 安装：在 DSH Desktop 打开 **Plugins → Add plugin / 添加插件 → 安装第三方插件**，填入 `dsh/` 的绝对路径；详细步骤见 [`dsh/INSTALL.md`](dsh/INSTALL.md)。
- 可分发 zip：[`dist/starplush-v0.2.4.zip`](dist/starplush-v0.2.4.zip)，校验见 [`dist/SHA256SUMS.txt`](dist/SHA256SUMS.txt)。
- 功能与开发说明见 [`dsh/README.md`](dsh/README.md)。

### WorkBuddy 版 · `workbuddy/`

给 **WorkBuddy AI 5.13.4**（macOS 与 Windows x64）的界面皮肤（当前 0.2.0）：日 / 夜两套配色、33 个像素图标，以及只在对话页出现的粉色小猫和打字气泡。

- 通过 WorkBuddy 自带的本机调试端口注入，不改 `app.asar`、不覆盖安装文件；完整退出应用后重新打开即回到原生，下次要重新套用。
- **macOS**：双击 `workbuddy/apply.command`；`pause.command` 临时移除，`restore.command` 恢复正常外观。
- **Windows x64**：双击 `workbuddy/apply.cmd`；`pause.cmd` 临时移除，`restore.cmd` 恢复正常外观。也可以在 PowerShell 中运行 `powershell -NoProfile -ExecutionPolicy Bypass -File .\workbuddy\starplushctl.ps1 apply -Yes`。
- 第一次套用会关闭并重新打开 WorkBuddy，先保存正在进行的任务。详细说明见 [`workbuddy/README.md`](workbuddy/README.md)。
- 可分发 zip：[`dist/starplush-workbuddy-v0.2.0.zip`](dist/starplush-workbuddy-v0.2.0.zip)，校验见 [`dist/SHA256SUMS-workbuddy.txt`](dist/SHA256SUMS-workbuddy.txt)。

## 目录

```text
dsh/        DSH Desktop 外观插件（@local/starplush 0.2.4）
workbuddy/  WorkBuddy AI 皮肤（0.2.0，macOS + Windows）
dist/       两个版本当前的可分发 zip 与校验文件
```

## 开发与验证

- DSH 版源码在 `dsh/client.js`；改完在 DSH 的插件页对 **星棉猫 Starplush** 关掉再打开。
- WorkBuddy 版界面和注入器在 `workbuddy/starplush.css`、`workbuddy/icons.css`、`workbuddy/inject.mjs`；macOS 控制脚本为 `workbuddy/starplushctl.sh`，Windows 为 `workbuddy/starplushctl.ps1`。改完在 WorkBuddy 里 `pause` 再 `apply`，或 `restore` 后 `apply`。
- WorkBuddy 版已在 macOS 与 Windows 的真实 WorkBuddy AI 5.13.4 主窗口验证；Windows 验证范围包括套用、暂停、重新套用、恢复，以及首页主题与像素图标的实机截图。未主动新建真实对话，Windows 对话页小猫未单独实测。
- DSH 版的安装、外观验证和使用限制见 `dsh/README.md` 与 `dsh/INSTALL.md`。

## 许可

这个仓库公开可见，但 Starplush 目前仍为 **UNLICENSED**，并未因此授予开源、再分发或商用许可；若要允许他人安装后修改并再发布，需要另外补充 LICENSE。对外分发或上架前仍需确认参考图的商用授权与授权条款。工作台版不包含 WorkBuddy 的代码或资源。仓库公开不会改变任何上游许可义务。
