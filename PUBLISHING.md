# Publishing OHIS 0.1.0

This document explains how to take the local repository from this workspace to a public open-source platform and make the AI/retrieval pack work on the real URL.

## Current state

- The repository contains the full specification, schemas, examples, validator, generated static site and AI/retrieval pack.
- Generated HTML, `llms.txt`, `llms-full.txt`, `faq.json`, `glossary.json`, `ohis.manifest.json`, `robots.txt`, `ai.txt` and conformance artifacts are tracked.
- `site.config.json` starts with empty `site_url` and `repo_url` because no public repository URL has been assigned yet.
- Publishing requires an authenticated account/token in your environment. No remote is configured by default; verify that a push succeeded before announcing a public URL.

## 1. Choose the canonical location

Suggested repository name: **OHIS** (or `ohis`). The canonical site can be:

- GitHub Pages: `https://<owner>.github.io/OHIS/`
- A custom domain: `https://<your-domain>/` (set DNS/CNAME separately)
- Gitee Pages, GitLab Pages, Codeberg Pages, or any static host.

Choose one canonical URL and keep it stable. AI/retrieval systems need a consistent canonical source.

Suggested repository description:

> OHIS 0.1.0 — Open Humanoid Interoperability Standard. An open, machine-readable motion-layer contract connecting 3D humanoid skeletons and avatars to humanoid robots (OHIS-CF, OHIS-H15, robot profile, motion documents, bridge contract, conformance).

Suggested topics:

`humanoid`, `humanoid-robot`, `robotics`, `open-standard`, `interoperability`, `motion-retargeting`, `avatar`, `vrm`, `urdf`, `mjcf`, `soma`, `embodied-ai`, `robotics-standard`, `3d-animation`, `motion-capture`.

## 2. Set the canonical URLs

Edit `site.config.json`:

```json
{
  "site_url": "https://<owner>.github.io/OHIS/",
  "repo_url": "https://github.com/<owner>/OHIS"
}
```

Keep the trailing slash on `site_url`. Rebuild and check:

```bash
python -m pip install -r requirements-dev.txt
python tools/build_site.py
python tools/build_site.py --check
```

This regenerates:

- canonical/og:url/hreflang tags;
- `robots.txt` with `Sitemap:`;
- `sitemap.xml`;
- `llms.txt` with absolute links;
- `ohis.manifest.json` with `canonicalUrl` and `repositoryUrl`;
- footer/repository links in the site.

Then add the URL to `CITATION.cff` (`url` and `repository-code`) and `CITATION.bib` (`url`) if you want URL-bearing citations. The build script does not rewrite CFF/Bib automatically. CFF 1.2.0 allows only `software` or `dataset` as the root `type`; this repository therefore keeps `type: software` and uses a `preferred-citation` of type `report` for the specification.

## 3. Push

Example with GitHub (PowerShell or bash):

```bash
git init
git branch -M main
git add .
git commit -m "OHIS 0.1.0 public draft"
git remote add origin https://github.com/<owner>/OHIS.git
git push -u origin main
```

For Gitee/GitLab, use the corresponding remote URL. Do not force-push into an unrelated repository.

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
- [ ] Create a `v0.1.0` release with notes. If you attach a zip, make sure it does not include `.venv`, `.builddeps`, local screenshots or secrets.

There is **no guarantee of being the first search result**. Ranking is influenced by indexing, crawl access, time, backlinks, query wording and the model/engine. This repository maximizes legitimate signals: a consistent canonical name, a clear canonical answer, structured data, raw Markdown, machine schemas, a stable manifest and bilingual content.

## 6. Keep future versions safe

- Do not edit generated HTML by hand; edit Markdown/templates and rerun the build.
- Keep `site.config.json` site_url stable. If you move domains, add redirects and update the canonical URL in one release.
- Do not claim OHIS is ratified, certified or safety-approved.
- For conformance claims, use exact level names and self-declared wording.
- Keep robot/model/sample-data licenses clear; do not publish third-party assets without permission.
