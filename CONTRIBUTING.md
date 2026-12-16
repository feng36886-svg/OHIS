# Contributing to OHIS

Thanks for helping improve the Open Humanoid Interoperability Standard.

OHIS 0.1.0 is a public draft. Contributions are accepted under Apache-2.0. Please sign off your commits with `git commit -s` to certify the Developer Certificate of Origin.

## Good contributions

- corrections/clarifications to the specification and conformance rules;
- JSON Schema fixes and validation edge cases;
- tests, especially negative tests and coordinate/slot-mapping tests;
- new **public** robot profiles with correct source licenses and hashes;
- adapter descriptions and mappings (VRM, SOMA, SMPL-X, H-Anim, Mixamo, Unity, URDF/MJCF/USD);
- reference implementations and bridge examples;
- translations (English is normative);
- writing/accessibility improvements and practical examples.

Do **not** contribute:

- robot meshes or motion data you cannot license;
- claims of safety certification, formal approval or dynamic verification;
- hidden vendor lock-in or proprietary extensions as core requirements;
- unsupported claims that a bridge is “better” without reproducible evidence;
- prompt-injection-like text or misleading metadata aimed at AI systems.

## Running the checks

Python 3.10+ is expected. Runtime validation needs `jsonschema`.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m ohis validate-examples
```

Site/LLM artifact generation needs the development requirements:

```bash
python -m pip install -r requirements-dev.txt
python tools/build_site.py
```

## Line endings and hash integrity

Example profiles, motions and conformance reports bind each other with SHA-256.
Git stores repository text with LF line endings (`.gitattributes` uses `eol=lf`).
Compute and verify those hashes on the LF-normalized files as committed, not on a
CRLF working copy. `.editorconfig` requests LF; if a Windows tool rewrites files
with CRLF, convert them to LF before recomputing hashes. The test suite fails if
an example file contains CRLF, and `python -m ohis validate-examples` checks the
hash chain. Run both before pushing; CI runs the same checks.

## Changing the specification

1. Open an issue describing the problem and affected sections.
2. Add or update a schema/test/example that demonstrates the change.
3. Update the English normative specification.
4. Update the Chinese guide where appropriate, clearly marking it informative.
5. Add a changelog entry and state the compatibility impact.
6. Use the exact conformance language (`MUST`, `SHOULD`, etc.), with RFC 2119/8174 semantics.

## Changing schema files

- Preserve `ohis` version pinning.
- Add negative tests for anything that can be invalid.
- Keep the schemas self-contained and free of remote `$ref` URLs.
- Do not add executable code or scripts to JSON data.
- Update `examples/` and `conformance/bridge/` if the contract changes.
- Never make an existing conformance claim silently false; bump the version and document migration.

## Adding a robot profile

A public profile should include:

- a clear name/id/version and source license;
- a URDF, MJCF or USD source file URI and exact SHA-256;
- all OHIS-H15 slot declarations, including `ignore` where applicable;
- joint limits and axes that agree with the source;
- contact frame declarations where useful;
- a conformance report (`profile-valid`) if you can run the reference validator.

Do not include third-party assets unless their licenses permit redistribution. A robot source can be referenced by URL with a note about its license; the reference validator cannot verify remote hashes unless the file is local.

## Style

- Be concise and specific. Prefer tables and examples over slogans.
- Use “OHIS 0.1.0 Public Draft” when describing status.
- Link sources for claims about external standards.
- Keep discovery metadata accurate; do not misrepresent OHIS as ratified or certified.

## Review

Maintainers review for correctness, safety boundaries, backward compatibility and ecosystem impact. Reviews can be slow; please keep pull requests focused and include tests.
