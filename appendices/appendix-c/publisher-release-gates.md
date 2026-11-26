# Appendix C — Publisher Release Gates

**Status:** RELEASE NOT YET APPROVED. This is a publisher checklist, not a claim of reader availability.

| Gate | Required verification | Status |
|---|---|---|
| Learner-only distribution | Assemble filtered distribution, removing `solutions/`, all `**/solutions/`, instructor rubrics, paid text and internal artifacts | Pending |
| Reader access | Confirm the final reader URL works without private repository permissions | Pending |
| Immutable release | Record book edition, signed or otherwise trusted release tag and exact commit | Pending |
| Chapter paths | Check all 29 `chapters/chapter-NN/README.md` paths in the filtered release | Pending |
| Chapter titles | Audit official locked TOC, particularly Chapter 16, against book master | Pending |
| Checksums | Execute per-chapter hash checks against the release's trusted manifests | Pending |
| Script commands | Run documented commands with correct working directory, including expected failures | Pending |
| Diagrams | Compare figure identity and placement with corresponding manuscripts | Pending |
| Chapter 4 | Verify local live Compose run and image digests or explicitly publish unverified status | Pending |
| Chapter 29 | Publish canonical Ch26/Ch27 learner ZIPs and verify source-backed variation interface | Pending |
| Technical support | Verify reader-accessible errata or issue-report URL | Pending |

**Private-source audit finding:** the source repository contains answer-bearing files under root `solutions/` and Chapter 24's chapter-local `solutions/`. Never publish the source repository as-is. Preserve private instructor materials in the controlled source or a separate instructor-only location.

**Case designations:** Chapter 24 = Case File 001 (`VQ-RLD-CASE-024`), Chapter 25 = Case File 002 (`VQ-RLD-CASE-002`), Chapter 26 = Case File 003 (`VQ-INC-026`; no invented CASE ID), Chapter 27 = Case File 004 (`VQ-RLD-FINAL-001`). Chapter 28 and 29 are follow-on labs, not new incidents.

**Checksum examples (run from repository root):**

```bash
(cd chapters/chapter-27 && sha256sum -c evidence.sha256)
(cd chapters/chapter-15/evidence && sha256sum -c evidence.sha256)
```

A matching hash proves byte consistency with its trusted reference, not real-world log truth. Locally generated checksum baselines are not independent publisher attestations.

**Chapter 4:** Local Compose README reports static checks completed; live five-container test and image digest locking are pending. **Chapter 29:** Full source-backed tests need canonical Ch26/27 learner ZIPs; static checks alone do not validate challenge mutations.
