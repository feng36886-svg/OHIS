# OHIS 0.1.0 bridge test set

This directory contains the minimum contract-level test set for a bridge claiming
`OHIS 0.1.0 bridge-conformant (self-declared)`. OHIS 0.1.0 has no automated
bridge harness or auditor; the claim is a self-attestation supported by this
test set and must not be read as proof of retargeting quality, dynamics or safety.

A test case gives:

- a robot profile;
- an OHIS human motion;
- structural checks for the bridge output.

The checks do **not** measure pose fidelity, balance, dynamics, self-collision or
safety. Those are out of scope for OHIS 0.1.0. See
[`testset.json`](testset.json) for the exact cases.

## How to run a bridge

There is no normative bridge executable in 0.1.0. A bridge is any implementation
that exposes its own interface. For a manual check:

1. Run the bridge on the human motion and robot profile in a case.
2. Save the robot motion as an `*.ohis.json` document.
3. Validate the result:

```bash
python -m ohis validate-motion output.ohis.json \
  --profile ../../examples/robots/toy12/toy12.ohis-profile.json
```

The output profile binding must use the profile file's SHA-256. The validator
checks this when `--profile` is supplied.

4. Add a conformance report using `schemas/conformance-report.schema.json`, with
   `level: "bridge-conformant"`, `subject.type: "bridge"`, the test set and
   outputs listed in `tests`, a non-empty `scope`, and `implementation` metadata.
5. Include bridge name/version and input hashes in the output's `provenance`.

A bridge may support only a declared subset of profiles. The report's `scope`
must state the profile/test scope. OHIS conformance is self-declared; no
certification body is associated with OHIS 0.1.0.
