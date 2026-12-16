# OHIS 0.1.0 bridge test set

The [minimum test set](testset.json) lists human motions, robot profiles and
contract checks for [sections 9 and 10](../../spec/ohis-0.1.0.md).
Input paths in the JSON are relative to this directory.

A bridge claim is a self-attestation. Use the exact form from §10.3 and
fill in the profiles and test cases covered by the claim.

`OHIS 0.1.0 bridge-conformant (self-declared, profiles: ..., test set: ...)`

OHIS 0.1.0 provides no automated bridge harness or independent audit.
These checks do not assess pose fidelity, balance, dynamics, self-collision
or safety.

## Manual checks

Run the commands from the repository root. Repeat the checks for each case
in the declared scope. The commands below use `toy12_tpose` as an example.

1. Validate the case inputs.

   ```bash
   python -m ohis validate-profile examples/robots/toy12/toy12.ohis-profile.json
   python -m ohis validate-motion examples/motions/human_tpose.ohis.json
   ```

2. Run your bridge on those inputs and save a separate output for each
   case. Check that the output has `representation: "robot"` and validate
   it against the same profile.

   ```bash
   python -m ohis validate-motion output.ohis.json --profile examples/robots/toy12/toy12.ohis-profile.json
   ```

3. Review each case's `required_checks` against the inputs and output.
   Compare frame counts and timestamps unless you explicitly enabled and
   documented retiming. Check the declared mappings, joint order and
   diagnostics (§9.4). Verify that `provenance` identifies the bridge and
   version, input motion ID and SHA-256, profile ID, version and SHA-256,
   and generation timestamp (§9.2). Motion validation alone cannot verify
   these bridge obligations.

4. Record the evidence in a [conformance report](../../schemas/conformance-report.schema.json).
   Use `level: "bridge-conformant"` and `subject.type: "bridge"`. Identify the
   profiles and cases in a non-empty `scope` and provide `implementation`
   metadata. List the cases, outcomes and output references in `tests`.

   ```bash
   python -m ohis validate-report bridge.ohis-report.json
   ```

   A valid report can record a failed test. The command checks the report
   document and does not run the bridge or verify its evidence.
