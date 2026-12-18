# 可问春枫 · GitHub 主页维护

仓库目标为 `JoY-423/JoY-423`。发布时只选择本文件所在目录的内容，包括隐藏的 `.github/`。外层的审阅材料留在本地。修改主页显示名不会自动修改 GitHub 账户的 Name 或账户头像。

## 改一处内容

1. 在 `profile.json` 中修改昵称、英文简介、方向、作品、标签、演示代码和合作意向。项目没有公开地址时，保留空的 `url` 并填写 `status`。当前没有显示学校、邮箱和其他社交平台。
2. 在仓库根目录运行以下命令。生成器和检查器只需要 Python 3.8 或更高版本的标准库。

```powershell
python tools/build_profile.py --preview
python tools/check_profile.py
```

3. 打开仓库上一级的 `动态预览.html`。它是独立的离线文件，可以单独分享。选择手机宽度、浅色背景或静态模式，点卡片放大。预览中的访问量和关注数仅显示说明，评分点击只展示标题。窄屏下为方便审阅，预览把两项作品堆叠显示。GitHub 会按自己的样式渲染表格和徽章。
4. 若只需要公开文件，运行 `python tools/build_profile.py`。它会覆盖 `README.md` 和八张主卡和一张项目 SVG。所有长期修改都应写回配置、插画源图或生成器。

## 文件分工

| 修改目标 | 位置 |
| --- | --- |
| 资料、项目、示例、快照 | `profile.json` |
| 主页顺序、链接、徽章和导出 | `tools/build_profile.py` |
| 公共图形、遮罩、粒子和字体 | `tools/drawing.py` |
| 页首、机器人名片、导航网络 | `tools/identity.py` |
| 日历、24 小时图、演示路线和代码编辑器 | `tools/activity.py` |
| 开源里程碑、反馈演示、夜景页脚 | `tools/closing.py` |
| 离线预览生成与控件 | `tools/preview.py`、`tools/review.html` |
| 不联网的内容检查 | `tools/check_profile.py` |
| 每周统计采集 | `tools/refresh_stats.py` |

## 插画与排版

- `assets/avatar.jpg` 是头像。换图时使用方形 JPEG。名片会按圆形裁切。
- `assets/dusk.jpg` 为 3∶1 页首，`assets/night.jpg` 为 3∶2 页脚。二者与头像均内嵌到 SVG。星光、枫叶、轨迹和波浪为独立矢量图层。替换图片后记得检查文字对比度。
- `assets/axial.jpg` 为 RoboLab 2.0 界面截图，生成器将其中的六轴机械臂放入 `assets/robolab.svg`。`assets/archive.jpg` 为《封印档案馆》项目封面。作品图建议保持约 2.7∶1。
- 中文题字使用 Noto Serif SC 字重 830 的四个字形轮廓，保存在 `tools/wordmark.json`。修改 `display_name` 后自动回退到系统字体。英文采用系统无衬线和等宽字体。
- 卡片按普通图片嵌入。不要在 SVG 里加载网络图片、脚本或字体。减少动态效果时启用可读的静态图层。

## 统计与行为

贡献动画读取 output 分支。可在仓库 Actions 页面核对下列工作流是否已启用。未启用时，主页使用已提交的公开快照和贡献动画。

- `.github/workflows/public-stats.yml` 设置为每周一北京时间 10:23，支持手动触发。采用过去 365 个完整 UTC 日，统计公开自有仓库，排除 fork 和主页仓库。在 RoboLab 默认分支最近 30 条提交中筛选归属于当前账号的提交。环图按仓库主语言和提交触及的语言分类，样本数量分别标注。采集失败时保留旧快照。
- `.github/workflows/snake.yml` 设置为每天北京时间 10:17，也可手动运行。发布后确认首次执行生成了 `output` 分支的深浅两张图。离线预览使用保存的公开日历绘制本地示意，外观与线上生成器会有区别。
- 五颗星的实际入口在 README 中，点击后打开预填标题的 GitHub Issue，仍要由访客自行提交。仓库需启用 Issues。SVG 内为演示动画。
- `phases` 的三个代码片段可以分别另存为 `sense.py`、`plan.py` 和 `verify.py`。示例另需 NumPy，运行 `python verify.py` 应看到 `Verified 14 steps`。这个右优先规则只演示当前 8×8 地图。修改地图时同步更新 `activity.py` 的 `route_panel()` 和示例说明。三段各占 4 秒，比例描述播放时间。
- 主页的统计、贪吃蛇和反馈链接在公开仓库启用相应功能后生效。源码中无需写入个人令牌。
