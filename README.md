# Zhenning Shi

Research homepage for diffusion models, rectified flow and real-world image restoration. Built with Jekyll and published on GitHub Pages. [Homepage](https://yukinoshitalove.github.io/) · [中文维护说明](docs/README-zh.md)

## Edit the homepage

- Edit the introduction, news, technology transfer and experience in [index.html](index.html). Author links, email and site metadata are in [_config.yml](_config.yml).
- Add or reorder selected papers in [_data/publications.yml](_data/publications.yml). Copy an existing entry and give it a unique `key`. The first item under `links` is the title link. Supply a thumbnail, its alt text and the full figure. For citation counts, copy the full `citation_for_view` value from the paper’s Google Scholar URL into `scholar_id`.
- The homepage comparison uses a matched input and restored image in [images/viewer](images/viewer). Its caption and figure source are in [_includes/restoration-viewer.html](_includes/restoration-viewer.html).

## Refresh citation counts

Jekyll renders the author total, per-paper counts and observation date from [_data/citations.json](_data/citations.json). The browser checks `gs_data.json` on the `google-scholar-stats` branch for a newer, complete snapshot from the same profile. The bundled figures remain visible if the request fails.

**Get Citation Data** refreshes the statistics branch on Mondays at 08:17 UTC. Changes to the crawler, workflow or bundled snapshot on `main` also trigger it. For an immediate update, use **Actions → Get Citation Data → Run workflow**. A failed fetch or validation leaves the previous published snapshot in place. [Workflow](.github/workflows/google_scholar_crawler.yaml)

To refresh the bundled snapshot, run these commands from the repository root using Python 3.12.

```sh
python -m pip install -r google_scholar_crawler/requirements.txt
python google_scholar_crawler/main.py --output-dir google_scholar_crawler/results
```

After a successful run, copy `google_scholar_crawler/results/gs_data.json` to `_data/citations.json`. Include a fresh snapshot when adding a paper that has just appeared on Scholar.

## Preview locally

From the repository root, with Ruby 3.3 and Bundler 2.5.11 installed, run the following commands and open [the local preview](http://127.0.0.1:4000/).

```sh
bundle install
bundle exec jekyll serve
```

## Credits

The original AcadHomepage template by Yi Ren uses the MIT license and credits Minimal Mistakes and Academic Pages, both MIT-licensed. [AcadHomepage](https://github.com/RayeRen/acad-homepage.github.io) · [License](LICENSE) · [Minimal Mistakes](https://github.com/mmistakes/minimal-mistakes) · [Academic Pages](https://github.com/academicpages/academicpages.github.io)

The template includes Font Awesome fonts and code under the SIL Open Font License and MIT license, respectively. The bundled DM Sans and Instrument Serif fonts include their SIL Open Font License notices. [Font licenses](assets/fonts/research)
