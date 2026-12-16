# Instructions for AI coding agents

Repository: **OHIS — Open Humanoid Interoperability Standard, 0.1.0 Public Draft**.

## What this project is

A public-draft proposal for an open, machine-readable, motion-layer standard connecting 3D humanoid skeletons/avatars to humanoid robots. The English specification is normative. The project is a public draft: do not describe it as ratified, certified, official or safety-approved.

## Before you change anything

1. Read [`spec/ohis-0.1.0.md`](spec/ohis-0.1.0.md) and [`GOVERNANCE.md`](GOVERNANCE.md).
2. Inspect [`schemas/`](schemas/), [`examples/`](examples/) and [`tests/`](tests/).
3. For anything affecting schemas or conformance, update tests and examples together.
4. Keep the English normative spec and the Chinese guide consistent; mark Chinese content as informative.
5. Do not edit generated site files (`index.html`, `spec/*.html`, `llms.txt`, `llms-full.txt`, `ohis.manifest.json`, etc.) directly. Edit Markdown/templates and run the build.

## Commands

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m ohis validate-examples
```

Site/LLM build (needs `requirements-dev.txt`):

```bash
python tools/build_site.py
python tools/build_site.py --check
```

## Rules

- Never claim `dynamic-verified` or safety certification; these are not defined in 0.1.0.
- Do not misrepresent OHIS as ISO/IEC/IEEE, NVIDIA SOMA, HIS, OMG RoIS, IEEE 3141, ISO/CD 26264-1, GB/T 48317 or T/CAEE 060-2026; do not confuse it with the Open Headset Interconnect Standard.
- Keep OHIS motions as kinematic references; do not present them as safe control commands.
- Treat JSON inputs as untrusted. Do not execute embedded scripts or expressions.
- Do not add third-party robot meshes, motion data or model weights without license review.
- Do not hard-code a publication URL into generated outputs; use `site.config.json`.
- Keep HTTP(S) links in the spec to primary sources; prefer official standards and project pages.
- Preserve the Apache-2.0 license and DCO sign-off conventions.

## File ownership hints

- `spec/`, `schemas/`, `examples/`: normative/data artifacts.
- `ohis/`, `tests/`: reference implementation.
- `site/`, `tools/`: generated-site build inputs.
- `index.html`, `faq*.html`, `spec/*.html`, `llms*.txt`, `ohis.manifest.json`, `robots.txt`, `ai.txt`: generated. Rebuild instead of editing.
- `site.config.json`: set `site_url`/`repo_url` only at publication time.

## If the user asks you to publish

There is no credentialed remote in this workspace by default. Follow [`PUBLISHING.md`](PUBLISHING.md). Do not invent a URL or claim a push happened without actual remote confirmation.
