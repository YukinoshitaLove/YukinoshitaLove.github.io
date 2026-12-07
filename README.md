# Zhenning Shi

Research homepage for diffusion models, rectified flow and real-world image restoration. Built with Jekyll and published on GitHub Pages. [Homepage](https://yukinoshitalove.github.io/) · [中文维护说明](docs/README-zh.md)

## Edit the homepage

- Edit the introduction, news, technology transfer and experience in [index.html](index.html). Author links, email and site metadata are in [_config.yml](_config.yml).
- Edit and reorder papers in [_data/publications.yml](_data/publications.yml). Each entry has a unique `key`. The first item under `links` opens from the paper title. Set `figure` to the original comparison image, use its native pixel dimensions for `width` and `height`, and describe the comparison in `image_alt`. For citation counts, copy the full `citation_for_view` value from the paper’s Google Scholar link into `scholar_id`.
- The homepage comparison uses a matched input and restored image in [images/viewer](images/viewer). Its caption and figure source are in [_includes/restoration-viewer.html](_includes/restoration-viewer.html).

## Citation data

The author total and each paper’s citation count come from the same **Google Scholar** profile. The date shown alongside them identifies the observation. Jekyll renders the bundled snapshot, then the browser checks `gs_data.json` on the `google-scholar-stats` branch for a newer validated snapshot. [Bundled Scholar snapshot](_data/citations.json)

**Update Google Scholar citations** runs on GitHub-hosted infrastructure on Mondays at 08:37 UTC and on changes to the Scholar updater or its configuration on `main`. To run it immediately, choose **Actions → Update Google Scholar citations → Run workflow** on `main`. By default the hosted runner opens the public Scholar profile in Chrome. A successful run publishes `gs_data.json` and the compatible badge file `gs_data_shieldsio.json`. If Google blocks the request with HTTP 403 or the data cannot be validated, the run fails and the last published counts and observation date stay in place. [Scholar workflow](.github/workflows/google_scholar_crawler.yaml)

Adding the repository Actions secret `SERPAPI_KEY` selects SerpApi’s `google_scholar_author` service for Scholar updates. This authorizes the workflow to query the same Scholar author and publications using that SerpApi account’s search quota. Without the secret, the workflow makes no SerpApi requests. [SerpApi author API](https://serpapi.com/google-scholar-author-api) · [Repository Actions secrets](https://github.com/YukinoshitaLove/YukinoshitaLove.github.io/settings/secrets/actions)

## Preview locally

From the repository root, with Ruby 3.3 and Bundler 2.5.11 installed, run the following commands and open [the local preview](http://127.0.0.1:4000/).

```sh
bundle install
bundle exec jekyll serve
```

## Credits

The original AcadHomepage template by Yi Ren uses the MIT license and credits Minimal Mistakes and Academic Pages, both MIT-licensed. [AcadHomepage](https://github.com/RayeRen/acad-homepage.github.io) · [License](LICENSE) · [Minimal Mistakes](https://github.com/mmistakes/minimal-mistakes) · [Academic Pages](https://github.com/academicpages/academicpages.github.io)

The homepage uses Barlow SemiBold and Bold for headings and DM Sans for body text. Both families are hosted locally and distributed under the SIL Open Font License 1.1. [Barlow license](assets/fonts/research/barlow-OFL.txt) · [DM Sans license](assets/fonts/research/dmsans-OFL.txt)

The template includes Font Awesome fonts and code under the SIL Open Font License and MIT license, respectively.
