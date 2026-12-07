# Zhenning Shi 研究主页

个人学术主页，展示扩散模型、整流流和真实图像复原方向的研究。网站使用 Jekyll 构建，部署在 GitHub Pages。[访问主页](https://yukinoshitalove.github.io/) · [English README](../README.md)

## 修改主页

- 在 [index.html](../index.html) 更新研究简介、新闻、成果转化与个人经历。作者链接、邮箱和站点描述在 [_config.yml](../_config.yml)。
- 在 [_data/publications.yml](../_data/publications.yml) 新增论文或调整顺序，每篇使用唯一的 `key`。论文标题指向 `links` 中的第一个链接。将 `figure` 指向选定的完整对比原图，在 `width` 和 `height` 中填写原图的像素尺寸，在 `image_alt` 中描述图中对比的内容。将论文在 Google Scholar 的完整 `citation_for_view` 值填入 `scholar_id`，即可关联逐篇引用数。
- 首页交互对比图的输入图和复原图存放于 [images/viewer](../images/viewer)，图注与原文出处在 [_includes/restoration-viewer.html](../_includes/restoration-viewer.html)。

## 引用数据

作者总引用数和各篇论文的引用数都来自同一份 **Google Scholar** 档案，页面标明采集日期。Jekyll 将内置快照写入 HTML。页面打开后，浏览器检查 `google-scholar-stats` 分支的 `gs_data.json`，有更新且通过验证的 Scholar 快照时载入。[Google Scholar 内置快照](../_data/citations.json)

**Update Google Scholar citations** 每周一北京时间 16:37（08:37 UTC）在 GitHub 托管的服务器上运行。向 `main` 提交 Scholar 更新程序或配置的相关修改也会触发运行。需要立即刷新时，在 **Actions → Update Google Scholar citations → Run workflow** 中选择 `main`。任务默认使用云端 Chrome 打开公开 Scholar 档案，成功后发布 `gs_data.json` 与兼容徽章文件 `gs_data_shieldsio.json`。如果 Google 返回 HTTP 403 或采集结果未通过校验，本次运行会显示失败，已发布的引用数和采集日期都保留上次成功的值。[Scholar 工作流](../.github/workflows/google_scholar_crawler.yaml)

如需通过 SerpApi 更新 Scholar，将该账户的密钥保存为 Actions 仓库机密 `SERPAPI_KEY` 即可启用。配置此密钥即授权任务使用该账户的搜索额度，通过 `google_scholar_author` 查询同一位作者和同一批论文在 Google Scholar 中的引用数。未配置时，任务不向 SerpApi 发请求。[SerpApi 接口说明](https://serpapi.com/google-scholar-author-api) · [仓库 Actions 机密设置](https://github.com/YukinoshitaLove/YukinoshitaLove.github.io/settings/secrets/actions)

## 本地预览

安装 Ruby 3.3 和 Bundler 2.5.11 后，在仓库根目录运行以下命令，然后打开[本地预览](http://127.0.0.1:4000/)。

```sh
bundle install
bundle exec jekyll serve
```

## 来源与许可

原始 AcadHomepage 模板由 Yi Ren 开发，采用 MIT 许可证，并借鉴了同样采用 MIT 许可证的 Minimal Mistakes 和 Academic Pages。[AcadHomepage](https://github.com/RayeRen/acad-homepage.github.io) · [许可证](../LICENSE) · [Minimal Mistakes](https://github.com/mmistakes/minimal-mistakes) · [Academic Pages](https://github.com/academicpages/academicpages.github.io)

主页标题使用 Barlow 的 SemiBold 和 Bold 字重，正文使用 DM Sans。两款字体均由本站提供，采用 SIL Open Font License 1.1。[Barlow 许可](../assets/fonts/research/barlow-OFL.txt) · [DM Sans 许可](../assets/fonts/research/dmsans-OFL.txt)

模板附带的 Font Awesome 字体和代码分别采用 SIL Open Font License 和 MIT 许可证。
