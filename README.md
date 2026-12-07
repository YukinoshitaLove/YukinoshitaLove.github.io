# Zhenning Shi

Research homepage for diffusion models, rectified flow and real-world image restoration. Built with Jekyll and published on GitHub Pages. [Homepage](https://yukinoshitalove.github.io/) · [中文维护说明](docs/README-zh.md)

## Edit the homepage

- Edit the introduction, news, technology transfer and experience in [index.html](index.html). Author links, email and site metadata are in [_config.yml](_config.yml).
- Add or reorder selected papers in [_data/publications.yml](_data/publications.yml). Copy an existing entry and give it a unique `key`. The first item under `links` is the title link. Supply a thumbnail, its alt text and the full figure. Set `arxiv_id` to the paper’s arXiv identifier, such as `2607.25275`, so the cloud job can match its OpenAlex record. For the Scholar count, copy the full `citation_for_view` value from the publication’s Google Scholar link into `scholar_id`.
- The homepage comparison uses a matched input and restored image in [images/viewer](images/viewer). Its caption and figure source are in [_includes/restoration-viewer.html](_includes/restoration-viewer.html).

## Citation data

**Google Scholar** is the primary citation display. The author total and each paper’s count are taken from the same Scholar profile. The date shown alongside them identifies the observation. Jekyll renders the bundled snapshot, then the browser checks `gs_data.json` on the `google-scholar-stats` branch for a newer validated snapshot. [Bundled Scholar snapshot](_data/citations.json)

**Update Google Scholar citations** runs on GitHub-hosted infrastructure on Mondays at 08:37 UTC and on changes to the Scholar updater or its configuration on `main`. To run it immediately, choose **Actions → Update Google Scholar citations → Run workflow** on `main`. By default the hosted runner opens the public Scholar profile in Chrome. A successful run publishes `gs_data.json` and the compatible badge file `gs_data_shieldsio.json`. If Google blocks the request with HTTP 403 or the data cannot be validated, the run fails and the last published counts and observation date stay in place. [Scholar workflow](.github/workflows/google_scholar_crawler.yaml)

Adding the repository Actions secret `SERPAPI_KEY` selects SerpApi’s `google_scholar_author` service for Scholar updates. This authorizes the workflow to query the same Scholar author and publications using that SerpApi account’s search quota. Without the secret, the workflow makes no SerpApi requests. [SerpApi author API](https://serpapi.com/google-scholar-author-api) · [Repository Actions secrets](https://github.com/YukinoshitaLove/YukinoshitaLove.github.io/settings/secrets/actions)

The expandable **View citations in OpenAlex** section lists the selected papers with their OpenAlex counts. The total shown for the selection adds the individual papers’ counts. A work that cites two selected papers contributes to both counts.

GitHub Actions runs **Update OpenAlex citations** on Mondays at 08:17 UTC and on relevant changes to `main`. To refresh immediately, choose **Actions → Update OpenAlex citations → Run workflow** on `main`. The job runs on GitHub-hosted infrastructure and can use the public API without a key. An optional Actions repository secret named `OPENALEX_API_KEY` supplies a key if available. [Workflow](.github/workflows/citations.yaml)

The job looks up the papers by their arXiv IDs and publishes `openalex.json` on the `google-scholar-stats` branch once the full selection validates. A lookup or validation failure preserves the previous publication. Jekyll includes a dated snapshot in the HTML. The browser reads the statistics branch directly and applies newer data for the current selection. To update the snapshot bundled with the next site build, copy the validated `openalex.json` from that branch to `_data/openalex.json` on `main`. [Bundled OpenAlex data](_data/openalex.json)

## Preview locally

From the repository root, with Ruby 3.3 and Bundler 2.5.11 installed, run the following commands and open [the local preview](http://127.0.0.1:4000/).

```sh
bundle install
bundle exec jekyll serve
```

## Credits

The original AcadHomepage template by Yi Ren uses the MIT license and credits Minimal Mistakes and Academic Pages, both MIT-licensed. [AcadHomepage](https://github.com/RayeRen/acad-homepage.github.io) · [License](LICENSE) · [Minimal Mistakes](https://github.com/mmistakes/minimal-mistakes) · [Academic Pages](https://github.com/academicpages/academicpages.github.io)

The template includes Font Awesome fonts and code under the SIL Open Font License and MIT license, respectively. The bundled DM Sans and Instrument Serif fonts include their SIL Open Font License notices. [Font licenses](assets/fonts/research)
