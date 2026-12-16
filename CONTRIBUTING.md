# Contributing to OHIS

OHIS 0.1.0 is a public draft. The [English specification](spec/ohis-0.1.0.md)
defines the requirements. Contributions are accepted under [Apache-2.0](LICENSE).
Sign off each commit with `git commit -s` (Developer Certificate of Origin).

**中文入口**　可从[中文导读](spec/ohis-0.1.0.zh-CN.md)开始，提交问题时请注明对应的英文规范章节。
首次贡献可以复现一个校验问题、补充[机器人档案](#adding-a-robot-profile)或[校对译文](#translations)。

## Where to start

- **Bug or ambiguous wording?** Use the [reproduction template](.github/ISSUE_TEMPLATE/bug_or_ambiguity.md).
  A small change to a bundled example and the expected versus observed result are often enough.
- **New robot or adapter?** Describe the source, license and mapping in the
  [profile or adapter template](.github/ISSUE_TEMPLATE/profile_or_adapter.md).
  For an adapter, show a T-pose and a known single-axis rotation (§5.2), including how you handle handedness.
- **Documentation or tests?** A corrected translation, accessible explanation,
  primary-source citation or regression test is a useful first contribution.
  Use a blank issue for topics outside the templates.

Follow the [Code of Conduct](CODE_OF_CONDUCT.md). Use synthetic inputs or
data you have permission to share. Remove identifying information and secrets.
Keep vendor-specific features in extensions and discovery metadata factual.
Do not include hidden instructions, unlicensed assets or claims of approval,
safety certification or dynamic verification (§§10, 13).

## Running the checks

Run these commands from the repository root with Python 3.10+.
The development requirements include the runtime validator.

```bash
python -m pip install -r requirements-dev.txt
python tools/build_site.py
python -m unittest discover -s tests -v
python -m ohis validate-examples
python tools/build_site.py --check
```

Edit Markdown, templates and build inputs. Regenerate the site and discovery
files with the build command above and include the resulting changes.
The final `--check` verifies that generated files are current.

`validate-examples` recursively finds `*.ohis-profile.json` in `examples/robots/`,
`*.ohis.json` in `examples/motions/` and `*.ohis-report.json` in `examples/reports/`.
It checks robot motion bindings and matches non-bridge report subjects to
examples by type, ID, version and SHA-256. Add `--json` for one object containing
`valid`, the `failed` count and per-file results in `documents`.
Standalone `validate-report` checks the report itself. It does not rerun the
reported tests or verify the subject file.

## Adding a robot profile

1. Start from [Toy 12](examples/robots/toy12/toy12.ohis-profile.json) and the [profile schema](schemas/robot-profile.schema.json).
   Place `<name>.ohis-profile.json` and a redistributable URDF, MJCF or USD source
   together in `examples/robots/<name>/`. Use the source filename for `source.uri`.
   Record the source license and attribution separately from the profile license.
   If redistribution is restricted, link to the upstream source in the issue.
   The validator cannot verify a remote URL.
2. Choose a stable lowercase ID and profile version. Keep `ohis` pinned to
   `"0.1.0"`. Declare the root frame, units, joint axes, limits, `dof` and
   `joint_order` (§§5.4, 7.1–7.3). Document any required source normalization in
   `extensions`. For URDF, include every non-fixed joint exactly once.
3. Map all 15 core slots (§§6–7), using `ignore` for unused slots and reserving
   `root` for `hips`. Declare `contacts`, even if empty. Verify the frames and
   root-to-tip order of any chains against the source.
4. Compute the hashes below and run `validate-profile` with your path.
   For a bundled robot motion, use `--profile` with `validate-motion`.
   For a `profile-valid` claim, include a [self-declared report](examples/reports/toy12_profile-valid.ohis-report.json)
   recording the checks you actually ran (§10.2).

```bash
python -m ohis validate-profile examples/robots/toy12/toy12.ohis-profile.json
python -m ohis validate-motion examples/motions/toy12_demo.ohis.json --profile examples/robots/toy12/toy12.ohis-profile.json
```

## Line endings and hash integrity

Save text as UTF-8 with LF before hashing, including on Windows. Hash the exact
file bytes, including the final newline. Change the path in this command for
each step.

```bash
python -c "import hashlib, pathlib, sys; print(hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest())" examples/robots/toy12/toy12.urdf
```

1. Hash the source file and update the profile's `source.sha256`.
2. Hash the saved profile. Set every dependent motion's `robot_profile` to
   the profile's ID, version and hash.
3. Hash each changed motion. Update each affected report's `subject` with
   the type, ID, version and hash of the **profile or motion it describes**.
4. Rebuild and run the checks above. For a negative test, isolate the intended
   failure so a stale hash cannot mask a bad joint mapping.

## Translations

Edit the corresponding Markdown, for example [FAQ.zh-CN.md](FAQ.zh-CN.md).
For a new language, open an issue naming the language and source revision.
Start with one section in a sibling file such as `spec/ohis-0.1.0.fr.md`.
Mark it informative and link to the English specification. Preserve JSON keys,
slot names, conformance levels and the force of normative terms. Flag uncertain
wording for a bilingual reviewer. Coordinate new site navigation with maintainers.

## Specification and schema changes

Discuss the affected sections in an issue. For a normative change, include a
short design record in the pull request covering alternatives, the chosen rule,
affected conformance claims and migration. Follow [governance §§3–6](GOVERNANCE.md)
for versioning. Use RFC 2119/8174 terms as defined in §1.

Update the English text, relevant informative guides, changelog, schemas,
tests and examples together. Include a passing example and a targeted failure.
Keep schemas self-contained, avoid remote `$ref` URLs and keep JSON free of
executable code. If the bridge contract changes, update the
[bridge cases](conformance/bridge/testset.json). Bridge conformance remains self-attested.

## Review

Link the issue in a focused pull request and summarize checks run and gaps.
Reviewers check the evidence in their area of expertise. Maintainers resolve
objections, decide merges and manage tagged releases under [governance](GOVERNANCE.md).
