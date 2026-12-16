# OHIS governance and versioning

## 1. Status

OHIS 0.1.0 is an **open public draft**. It has no affiliation with ISO, IEC, IEEE, ANSI, Khronos, the VRM Consortium, NVIDIA, ROS/Open Robotics or any robot vendor, and no such body has endorsed it. The project may later submit a version of this specification to a standards body; until that happens, no approval is implied.

The project is initially maintained under the collective name “OHIS Contributors”. It intends to establish an independent maintainer group and an open governance home. New maintainers should be added for sustained contributions across specification, schemas, reference implementations and community work.

## 2. Roles

- **Contributors** — anyone who opens an issue, proposes a change, adds mappings/tests/examples or improves documentation.
- **Reviewers** — contributors with a record of careful review who may approve changes in their area of expertise (schemas, kinematics, robot profiles, security, etc.).
- **Maintainers** — people who merge changes, manage releases and represent the project. Maintainers make final decisions after public discussion and must disclose conflicts of interest.

## 3. Decision process

1. Discuss the problem in a public issue.
2. For normative changes, propose a short design record and conformance-impact statement in a pull request.
3. Review against the specification, schemas, tests, examples and compatibility.
4. Maintainers merge by lazy consensus unless an objection requires a recorded decision. A maintainer may call for a review vote; decisions and dissenting views are recorded.
5. Releases are tagged; release notes state normative and non-normative changes.

The project does not require a copyright assignment or a contributor license agreement. Contributions are accepted under Apache-2.0 with Developer Certificate of Origin–style sign-off (see `CONTRIBUTING.md`).

## 4. Versioning

- The specification version declared in the payload `ohis` field is independent of a robot profile's own semantic version.
- `0.x.y` releases are public drafts. Breaking changes are allowed; implementers must pin the `ohis` version.
- `1.0.0` is reserved for a stable release. As a project goal (not a guarantee), it should require at least two independent implementations and at least three public robot profiles in distinct embodiments.
- Extensions use reverse-DNS names and are versioned by their owners.
- The English specification is normative; translations are informative and must link to the English version.

## 5. Conformance, claims and marks

- Conformance is **self-declared**. There is no certification body, audit or mark of approval in 0.1.0.
- The exact level names (`profile-valid`, `motion-valid`, `bridge-conformant`) and self-declared wording must be used. `dynamic-verified` is reserved and must not be claimed.
- Do not use “certified”, “approved”, “licensed”, “official” or “international standard” for OHIS.
- Conformance is not a safety certification and does not prove dynamic feasibility.
- Projects may say they implement OHIS 0.1.0 if they meet the specification; they must not imply endorsement by the OHIS project.

## 6. Changes to conformance and compatibility

- Schema changes can break documents; bump the specification version and document the migration.
- Adding optional fields is allowed in a minor version when they do not change required semantics.
- New core slots would require a major version bump and a public compatibility analysis.
- Security or privacy fixes may be expedited with a documented rationale.

## 7. Standards liaison

The project welcomes review from humanoid-robot vendors, avatar/platform projects, ROS and simulation communities, and standards professionals. Proposals to submit OHIS to a formal standards process must be discussed publicly and must not reduce the specification's open license. This document does not create an obligation to join any particular standards body.

## 8. Safety and public interest

The project prioritizes clear safety boundaries over ambiguous claims. Changes that could make OHIS appear to certify safety, or that remove safety disclaimers, are out of scope.
