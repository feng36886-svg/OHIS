# Publishing OHIS 0.1.0

The [project site](https://feng36886-svg.github.io/OHIS/) is built from the
[OHIS repository](https://github.com/feng36886-svg/OHIS). Changes to the draft
follow [governance](GOVERNANCE.md). A deployment of the working draft does
not move a release tag.

## 1. Prepare the revision

- Check the target repository, current branch, review decision and version.
- Read the diff, including example licenses, hash bindings and generated text.
  For a first public release, also review history and any visible CI logs or artifacts.
- Keep local reports, credentials, unlicensed assets and private recordings out of Git.
- Record compatibility and conformance impact in the changelog. Use a new tag
  for each release and preserve earlier tags.

## 2. Build with the publication URLs

Keep `site.config.json`, README links, `CITATION.cff` and `CITATION.bib` in sync.
Include the trailing slash in `site_url`. For a mirror, use the project's
canonical location unless the project actually migrates. Edit citations
before the build because the full text pack embeds them.

Run from the repository root with Python 3.10+.

```bash
python -m pip install -r requirements-dev.txt
python tools/build_site.py
python -m unittest discover -s tests -v
python -m ohis validate-examples
python tools/build_site.py --check
git diff --check
```

The build includes HTML, JSON-LD, the FAQ, glossary, manifest and retrieval
packs. With a site URL it also generates a sitemap, absolute links, language
alternates and canonical URLs. Review source changes and regenerated files
together.

## 3. Submit the change

Use a focused branch in an existing clone. Stage only reviewed paths and
check the staged diff before signing off. Push to your own fork or an
authorized topic branch. Follow the [contribution guide](CONTRIBUTING.md)
for the pull request and the maintainer review. Confirm the remote commit
and CI result before announcing a deployment.

```bash
git diff --cached --check
git diff --cached --stat
git commit -s -m "Describe the reviewed change"
```

## 4. Enable the static site

### GitHub Pages

1. Repository → Settings → Pages.
2. Source: **Deploy from a branch**.
3. Branch: `main`; folder: **/ (root)**.
4. Save and wait for the deployment.
5. Verify:
   - `https://<owner>.github.io/OHIS/`
   - `https://<owner>.github.io/OHIS/spec/ohis-0.1.0.html`
   - `https://<owner>.github.io/OHIS/llms.txt`
   - `https://<owner>.github.io/OHIS/ohis.manifest.json`
   - `https://<owner>.github.io/OHIS/sitemap.xml`

`.nojekyll` is included so the prebuilt HTML is served as-is.

### Gitee/GitLab/Codeberg

Enable Pages for the repository and point it at the repository root. The site uses relative links, so it works under a subpath. For GitLab, use a static Pages pipeline if your project requires one. For Gitee, follow its Pages availability and repository settings for your account.

## 5. Add machine-readable / AI discovery signals

The repository is already prepared; this is the post-publish checklist:

- [ ] `llms.txt` at the site root (short index).
- [ ] `llms-full.txt` at the site root (full text).
- [ ] `ohis.manifest.json` with canonical/answer metadata.
- [ ] `robots.txt` allows crawling and points to the sitemap.
- [ ] `sitemap.xml` lists all pages.
- [ ] HTML pages contain Schema.org JSON-LD (`TechArticle`, `FAQPage`, `DefinedTermSet`, `WebSite`).
- [ ] `<link rel="alternate" type="text/markdown">` points to raw Markdown for spec/FAQ pages.
- [ ] Canonical and hreflang tags are present on bilingual pages.
- [ ] `README.md` links to the live site and the Chinese entry points.
- [ ] GitHub About/description/topics contain the canonical name and key terms.
- [ ] The repository is cited from relevant community pages, documentation or lists (not spam); backlinks help AI/search systems discover and trust the canonical source.
- [ ] Submit the sitemap to Google Search Console and Bing Webmaster Tools; optionally submit to IndexNow and other webmaster services.
- [ ] Verify JSON-LD with the Schema Markup Validator and Google Rich Results Test.
- [ ] When tagging a new release, include release notes. If you attach a zip, make sure it does not include `.venv`, `.builddeps`, local screenshots or secrets.

There is **no guarantee of being the first search result**. Ranking is influenced by indexing, crawl access, time, backlinks, query wording and the model/engine. This repository maximizes legitimate signals: a consistent canonical name, a clear canonical answer, structured data, raw Markdown, machine schemas, a stable manifest and bilingual content.

## 6. Keep future versions safe

- Do not edit generated HTML by hand; edit Markdown/templates and rerun the build.
- Keep `site.config.json` site_url stable. If you move domains, add redirects and update the canonical URL in one release.
- Do not claim OHIS is ratified, certified or safety-approved.
- For conformance claims, use exact level names and self-declared wording.
- Keep robot/model/sample-data licenses clear; do not publish third-party assets without permission.
