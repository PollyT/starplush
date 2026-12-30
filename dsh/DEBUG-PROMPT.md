# 星棉猫 Starplush 自检 / 排障 Prompt

这份文档是给**你**（或你的 AI 助手）用的：当插件没生效、某个图标还是原图、或小猫动画不动时，复制下面的 Prompt 到 DSH 新会话，让一个能调用诊断工具的 Agent 按顺序查。

> 需要带 `cordis_inspect` 与 `plugin_manager` 工具的会话（例如 Standard / PTC / Creator 预设；Minimal 可能没有这些工具）。没有这些工具时，按本文件后面的「人工检查」路径走。

把下面 `---` 之间的整段复制出去，把 `<插件目录>` 换成本机解压后 `starplush/` 的绝对路径：

---

你在排查 DeepSeek Harness（DSH）的一个本地外观插件：**星棉猫 Starplush**。请先只读诊断，不要改 DSH 安装目录，也不要手改 profile 的 `package.json` / `cordis.patch.yml`。允许的修复范围只有这个插件目录：`<插件目录>`。

已知事实：

- 包名 `@local/starplush`，版本 `0.2.4`
- bundle 行 id：`starplush`，entryId：`include:starplush`
- 主题 id：`starplush-day` / `starplush-night`
- 特征 token：`--dsw-starplush-ink`（在 `dayTokens` / `nightTokens` 里）
- 对话背景层（`conversation.hero.frame`）的 id：`starplush-pixel-cat`
- 气泡节点：`[data-starplush-cat-bubble]`；气泡内文字：`[data-starplush-cat-bubble-text]`；猫容器：`[data-starplush-cat-frame="chat"]`
- 状态行：`settings.general.item` 的 `starplush-theme`（order 12）
- 品牌：`sidebar.brand.mark` 和 `conversation.hero.brand.mark` 的 `priority: -1` 占用
- 原始目标：粉紫色日/夜主题 + 118 个产品图标 + 粉爱心品牌 + 对话左上角的静态粉猫 + 头顶一个对话气泡，像打字一样依次出现爱心和三个点

请按这个顺序做，每一步都给我工具名和关键结果，不要跳到「大概如此」：

1. `plugin_manager list_plugins`，找 `include:starplush`：`enabled` 是否为 true、`fiberPhase` 是否为 active。不是则先处理这个。
2. `cordis_inspect`（platform `client`，provider `Theme`，method `listTokens`）：看返回的 token 名里有没有 `--dsw-starplush-ink` 等。没有说明 Client 半边没有跑完 `apply`（或 theme 注册失败）。
3. `cordis_inspect`（platform `client`，provider `Slots`，method `listSubTree`）依次查：
   - root `conversation.hero.frame`：有没有 `id: starplush-pixel-cat` 且 active；
   - root `sidebar.brand.mark`：`priority: -1` 的占用是否 active（原内置 0 应为 active false）；
   - root `conversation.hero.brand.mark`、root `settings.general.item`：有没有本插件的占位。
4. 让用户看一眼实际界面（你没有截图就明说）：完全没变？图标只是部分没变？小猫不见了？爱心不放大？
5. 根据症状继续查：
   - **整体没变色**：先查 1 → 2。也看 `设置 → 通用设置 → 外观` 里是否点了内置浅色/深色（我们的 `follow()` 会把内置选择映射成 `day/night`）。
   - **少数图标仍是原图**：0.2.4 的 `client.js` 里 `ICONS` 应该包含 236 个 key（118 个 glyph × regular/medium，形式 `dsw-icon-<glyph>-regular`）。确认该 glyph 是否在 `ICON_SYMBOLS` 中；如果 DSH 新版本新增了 glyph，需要补到 `build_icons.py` 并重新生成。
   - **小猫不出现**：必须是已进入内容对话（`hero=false`，空白首页不显示）、视口宽度 > 1100px、不是 embedded 对话；并且系统没有开启 Reduce Motion。页面 DOM 里找 `[data-starplush-cat-frame="chat"]`。
   - **气泡不打字**：看 CSS 是否注入（一个 `style[data-starplush]`）。`[data-starplush-cat-bubble]` 的 `animation-name` 应是 `starplush-bubble-life`（5.2s 循环）；`[data-starplush-cat-bubble-text]` 应是 `starplush-bubble-type`，用 `clip-path` 从 100% 隐藏逐步收到 0。**没有 background-position 位移**。
   - **完全没动效**：如果系统开了 Reduce Motion，CSS 会故意停下——这是预期行为，不是 bug。
   - **DSH 升级后坏掉**：先读 `package.json` 的 `engines.dsh` 和当前 `Runtime.getVersion`；再看上面的 slot 与 token 是否还在。内部槽位 / `[data-slot]` / `svg[viewBox]` CSS 可能变，修复要基于当前版本的 Slot 资料，不要猜旧选择器。
6. 如果根因明确并且需要改文件：只改 `<插件目录>` 下的文件，先备份 `client.js`。改完调用 `plugin_manager set_plugin`（target `include:starplush`，enabled true）触发重新组合；不要通过手改 profile 文件绕过插件管理器。然后再从第 1 步重新验证。
7. 最后用四行交付：**根因 / 改了哪个文件 / 验证证据 / 还没验证什么**。没有截图能力就直说，不能把「slot active」当成「用户已经看到」。

---

## 症状 → 先看什么

| 症状 | 最省的检查 |
|---|---|
| 装了但完全没变化 | `list_plugins` 的 `enabled` + `fiberPhase`；再查 `Theme.listTokens` 有无 `--dsw-starplush-ink` |
| 主题正常但某些图标是原图 | 数 `client.js` 里 `ICONS` 的 key；0.2.4 应为 236 个（118 glyph） |
| 没有猫 | 是否空白首页？窗口是否 ≤1100px？是否 embedded？是否 Reduce Motion？ |
| 猫在但气泡不打字 | 是否 Reduce Motion？看 `[data-starplush-cat-bubble]` / `[data-starplush-cat-bubble-text]` 的 `animation-name` 和 CSS 是否注入 |
| 品牌 logo 没变 | `sidebar.brand.mark` 是否有一个 `priority:-1` 的 active 占用 |
| 设置里没有状态行 | `settings.general.item` 的 occupant 列表；Client apply 是否报错 |
| 更新 DSH 后失效 | `engines.dsh` 与 `Runtime.getVersion`；internal slot/token/CSS 是否变化 |

## 人工检查（没有诊断工具时）

- 在 DSH 的 **Plugins** 页面确认 **星棉猫 Starplush** 是 On（或 enabled），并看页面有没有「异常」。
- 把 DSH 完全退出再开一次，看是否重启提示被忽略。
- 确认解压目录还在原位置且内部有 `package.json`、`client.js`、`locale/`。
- 确认系统没有开「减少动效」；窗口宽度大于 1100px；当前是进入过的正常对话而不是空白首页或 embedded 对话。
- 检查有没有另一个主题插件抢占了 `ui-theme` 的偏好，或修改了同名 slot。

## 改文件时的手动重载

1. 先备份 `client.js`（同目录复制一份改个名字即可）。
2. 修改后，在 DSH 里调用 `plugin_manager set_plugin`，`target: "include:starplush"`，`enabled: true`；这会让 profile 重新组合并热加载插件。
3. 重新看 `Theme.listTokens` 和 `Slots.listSubTree` 是否仍然是预期的占用；再用眼睛确认效果。
4. 如果改坏了：恢复备份，再 `set_plugin` 一次。
