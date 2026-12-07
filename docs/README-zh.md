# Zhenning Shi 研究主页

个人学术主页，展示扩散模型、整流流和真实图像复原方向的研究。网站使用 Jekyll 构建，部署在 GitHub Pages。[访问主页](https://yukinoshitalove.github.io/) · [English README](../README.md)

## 修改主页

- 在 [index.html](../index.html) 更新研究简介、新闻、成果转化与个人经历。作者链接、邮箱和站点描述在 [_config.yml](../_config.yml)。
- 在 [_data/publications.yml](../_data/publications.yml) 新增论文或调整顺序。可以复制已有条目，指定唯一的 `key`，填入缩略图、图片说明和原图。论文标题默认指向 `links` 列表里的第一个链接。要显示引用数，从该论文的 Google Scholar 链接中复制完整的 `citation_for_view` 值到 `scholar_id`。
- 首页交互对比图的输入图和复原图存放于 [images/viewer](../images/viewer)，图注与原文出处在 [_includes/restoration-viewer.html](../_includes/restoration-viewer.html)。

## 刷新 Google Scholar 引用数

Jekyll 从 [_data/citations.json](../_data/citations.json) 读取个人总引用数、各篇论文的引用数与采集日期，将其直接写入页面。页面打开后，浏览器会读取 `google-scholar-stats` 分支的 `gs_data.json`。同一作者有更新且完整的快照时，页面更新显示。请求失败时继续显示内置快照。

**Get Citation Data** 每周一北京时间 16:17 更新统计分支。向 `main` 提交爬虫、工作流或内置快照的修改也会触发更新。需要立即更新时，可在 **Actions → Get Citation Data → Run workflow** 手动运行。抓取或校验失败时，统计分支保留上次成功的数据。[工作流配置](../.github/workflows/google_scholar_crawler.yaml)

如需更新随网页发布的快照，在仓库根目录使用 Python 3.12 运行以下命令。

```sh
python -m pip install -r google_scholar_crawler/requirements.txt
python google_scholar_crawler/main.py --output-dir google_scholar_crawler/results
```

运行成功后，将 `google_scholar_crawler/results/gs_data.json` 复制到 `_data/citations.json`。新增 Google Scholar 刚收录的论文时，一并提交新快照即可显示该论文的引用数。

## 本地预览

安装 Ruby 3.3 和 Bundler 2.5.11 后，在仓库根目录运行以下命令，然后打开[本地预览](http://127.0.0.1:4000/)。

```sh
bundle install
bundle exec jekyll serve
```

## 来源与许可

原始 AcadHomepage 模板由 Yi Ren 开发，采用 MIT 许可证，并借鉴了同样采用 MIT 许可证的 Minimal Mistakes 和 Academic Pages。[AcadHomepage](https://github.com/RayeRen/acad-homepage.github.io) · [许可证](../LICENSE) · [Minimal Mistakes](https://github.com/mmistakes/minimal-mistakes) · [Academic Pages](https://github.com/academicpages/academicpages.github.io)

模板附带的 Font Awesome 字体和代码分别采用 SIL Open Font License 和 MIT 许可证。本项目使用的 DM Sans、Instrument Serif 字体附有各自的 SIL Open Font License 声明。[字体许可](../assets/fonts/research)
