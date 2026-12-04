# RC Candidate Reference Designation — v1.0.0-rc4

- RC version: v1.0.0-rc4
- Successor ID: OPTION-B-REFERENCE-2026-10-24
- Successor policy: docs/release/option-b-reference-successor.md
- Policy version: option-b-successor-v1
- Reference designation ID: RC4-REF-CODEX-20261204-R6
- Reference Host: Codex
- Other eligible Host: Claude Code
- Other Host role: Candidate Host, unverified disclosure retained
- Designation state: finalized-before-acceptance
- Designation date: 2026-12-04
- Finalized at: 2026-12-04T13:43:30+08:00
- Formal acceptance arms at designation: none
- Reference host version: codex-cli 0.172.0
- Identity basis: host-configuration
- Model identity: gpt-6.1-sol
- Provider identity: custom
- Endpoint identity: https://api.hanbbq.top/v1
- Configured model: gpt-6.1-sol
- Configured provider: custom
- Configured endpoint: https://api.hanbbq.top/v1
- Upstream identity limitations: Captured labels describe the configured relay. Its actual upstream model, provider and endpoint were not independently observed and remain unknown; no upstream-service certification or cross-provider comparison is claimed.
- Skill loading mode: explicit, implicit
- RC baseline commit: 35c367b8b4a2a144b19b21457f7182554f901592
- RC baseline tree: cc041f06a2f7a7e77c61487c922e3a2681596346

This record fixes the approved RC4 Reference combination before any formal
acceptance arm. It identifies the tested product baseline; the later designation
commit records that baseline without requiring a self-referencing Git hash.

The exact formal input manifest is
1eb8fc6e04222aeb94151e9bbcefc39ed3e1a88e6c83c789a5a6ed44ff20442c.
The r4 criterion is
37285cb4f783ef581bc72d1bfce1614ee123c531e7f91d93e12b83cca18915f2.
Installation Hash B is
eb7799a37d0d9b005033755bffce41520e1f49385517408d8ec51ab3a482498a.
The public signing key ID is
749b9a8c188c1e3ecb76655b8db1ab8c4cd3dea93c3cb35665d21402e08b8ced.

The formal scope is exactly LW-1, IMP-1, FL-1 and FL-1R, with new run IDs and
fresh native contexts. FL-1 completes migration/storage only. FL-1R requires the
actual predecessor Checkpoint and a disclosed one-file HANDOFF delta copied
from an actual earlier approved projection capture. No predecessor is invented.

The capture/index operator is the maintenance execution role. Signing uses a
non-exportable software key in the Windows current-user CNG store. The independent
Reviewer uses a distinct logical operator and Agent context under the same human
account/filesystem; blinding is best effort. No separate-human or hardware-key
assurance is claimed. [Preparation evidence](rc4-preflight-evidence-20261204.md)
does not constitute formal behavioral acceptance or release readiness.

RC3's exact designation, decisions and evidence remain preserved at Git commit
35c367b8b4a2a144b19b21457f7182554f901592. Its FL-1 Spec rejection and unverified
Host Acceptance remain historical. No historical evidence is promoted or rewritten.
This designation grants no push, merge, tag, release or deployment authority.
