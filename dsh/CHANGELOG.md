# Changelog

## 0.2.4 — 2026-12-29

- 修复新会话空白首页漏出气泡的问题：`hero` 状态下 `data-starplush-cat-frame="home"` 里渲染了未应用气泡样式的文字节点，页面左侧显示成「♥ ...」。现在 `home` 状态隐藏整个气泡，空白首页只剩原有的官方鲸鱼。
- 开始进入有内容的对话后（`data-starplush-cat-frame="chat"`）才显示粉猫和打字气泡。

## 0.2.3 — 2026-12-29

- 产品改名：**星棉猫 Starplush**。包名 `@local/starplush`，bundle 行 id `starplush`，主题 id `starplush-day` / `starplush-night`，图标用色 token 改为 `--dsw-starplush-*`，页面标记改为 `data-starplush-*`；说明、版本号和 zip 同步更新。
- 气泡最终样式沿用上一版圆角形状，白底、`#d78ab5` 浅粉描边、整体 45% 透明度（和猫一致）；内部按打字节奏依次显示 爱心、点、点、点。

## 0.2.2 — 2026-12-29

- 猫的动效改成头顶一个对白气泡，像打字一样依次显示：爱心 → 点 → 点 → 点；气泡弹出、停顿、淡出，5.2s 循环。猫本身仍然固定不动。
- 移除上一版的 `HEART_SPRITE` 缩放动画（`starplush-heart-grow` / `[data-starplush-cat-heart]`）；新节点是 `[data-starplush-cat-bubble]` 和 `[data-starplush-cat-bubble-text]`。

## 0.2.1 — 2026-12-29

- 小猫改用参考像素猫的 28 × 31 轮廓，重新上色为浅粉身体、粉玫瑰描边和深莓紫眼睛。
- 猫固定为一张图；动效拆成独立的一颗爱心：固定位置，只做 `transform: scale()` + 透明度，从无到有、从小到大，3.2s 循环。
- 覆盖补到全部 118 / 118 个 DSH 产品图标（236 个 regular / medium 替换）；补上 feedback、dislike、sign out 等。
- 侧栏与空白首页品牌标志换成粉紫爱心，侧栏品牌字标变粉。
- 增加 `INSTALL.md`、`DEBUG-PROMPT.md` 和 `docs/` 详情页预览；`package.json` 增加 `engines.dsh` 与 `license: UNLICENSED`。

## 0.2.0 — 2026-12-29

- 图标覆盖 35 → 118 / 118；新增设置页状态行，浅色 / 深色固定日 / 夜版、跟随系统随 OS；停用还原内置选择。
- 加入 61 个 token 的日 / 夜主题、品牌爱心和像素猫背景层。

## 0.1.0 — 2026-12-29

- 初版：粉紫日 / 夜主题、35 个原创像素图标、主题注册与启停。
