# 星棉猫 Starplush for DeepSeek Harness

一套柔粉 / 淡紫的 DSH 外观装饰。包含：

- 日间 / 夜间两套主题（浅色暖粉、深色梅紫；各 61 个 token）
- 118 个原创 16 × 16 像素产品图标，regular / medium 共 236 个替换
- 侧栏与空白首页的带星粉紫爱心品牌，侧栏 DeepSeek Harness 字标变粉
- 对话区左上的浅粉像素小猫：固定不动，头顶弹出一个说话气泡，像打字一样依次出现 爱心 和三个点

适配 **DeepSeek Harness Desktop 0.4.0-rc.1（macOS 实测）**；同一份代码在 0.3.0-rc.4 上也运行过。安装后可进 **Plugins → 星棉猫 Starplush** 查看详情页和预览。

## 安装

看 [INSTALL.md](INSTALL.md)。简要版：解压 → 在 DSH 的 **Plugins → 添加插件 → 安装第三方插件** 里填解压后文件夹的绝对路径 → 打开开关。

## 使用

1. 在 Plugins 页启用 **星棉猫 Starplush**。
2. 插件会按当前浅色 / 深色状态，自动选用日间或夜间配色。
3. 设置 → 通用设置 → 外观：「浅色」固定日间版，「深色」固定夜间版，「跟随系统」随系统外观切换。启用自定义主题时三张卡不显示选中态，这是 DSH 的卡片行为。
4. 通用设置里会出现 星棉猫 Starplush 状态行，显示当前是日间版还是夜间版。
5. 打开一段**有内容的对话**（空白首页不显示）：左上角有 45% 不透明度的静态粉猫。头顶会弹出一个白色圆角对话气泡（浅粉描边，和猫一样 45% 不透明度），里面像打字一样依次出现：爱心 → 第一个点 → 第二个点 → 第三个点，停顿后气泡淡出，5.2 秒一轮循环。
6. 窗口窄于 1100px、嵌入式对话时自动隐藏；系统开启「减少动效」时气泡静态显示完整内容。
7. 在 Plugins 页停用插件即可恢复内置主题与默认图标，并还原停用前的内置外观选择。

## 兼容与限制

- 覆盖全部 118 个 `ICON_SYMBOLS` 产品图标；文件类型与第三方插件图标保持默认。
- 「退出登录」是 DSH 内的内联 SVG，不在图标表里；用只匹配它自身 path 的 CSS 换成了像素箭头。DSH 升级如果改了这段 SVG，这一个图标可能会回到原样。
- 自定义主题走 `ctx.theme` 的运行期注册，不写入内置 `ui-theme` 设置。
- 插件的部分位置依赖 DSH 内部 slot 与 `[data-slot]` / `svg[viewBox]` 选择器；DSH 大版本升级后可能需要适配。`package.json` 里的 `engines.dsh` 是声明的兼容范围。

## 自己改 / 再生成

- 配色：`client.js` 的 `dayTokens` / `nightTokens`，包括 `--dsw-starplush-*` 图标用色。
- 图标：改 `build_icons.py` 里的 16 × 16 字符网格，运行 `python3 build_icons.py`，它会重写 `client.js` 的 `ICONS` 表。
- 猫和爱心：改 `build_cat.py` 的 `CAT_ROWS` / `HEART_ROWS`，运行 `python3 build_cat.py`。
- 动效：`client.js` 的 `@keyframes starplush-bubble-life`（气泡弹出 / 淡出）与 `@keyframes starplush-bubble-type`（用 `clip-path` 每次多露一个字）。
- 改完在 DSH 里用 `plugin_manager set_plugin` 对 `include:starplush` 触发一次重新组合。

改之前建议先备份 `client.js`。详细排查看 [DEBUG-PROMPT.md](DEBUG-PROMPT.md)：里面有可直接复制给 AI 的排查 Prompt、症状对照表和人工检查顺序。

## 文件

- `client.js` — 两套主题 token、118 个图标的替换表、日 / 夜切换、小猫与爱心样式。
- `build_icons.py` — 图标网格源码与生成脚本（重写 `ICONS`）。
- `build_cat.py` — 参考图小猫与独立爱心的生成脚本（重写 `CAT_SPRITE` / `HEART_SPRITE`）。
- `locale/*.json` — 插件页标题、说明与详情图路径。
- `docs/` — 插件详情页图片（preview.gif）。
- `icon.svg` — 插件图标。
- `README.md` / `INSTALL.md` / `DEBUG-PROMPT.md` — 说明、安装、自检。
