# Release notes: v1.2.2 Claude manifest cleanup and source-of-truth alignment

Release date: 2026-12-06

Patch release. No capability change on either platform. Completes the Claude
marketplace reviewer remediation started in 1.2.1 by removing the unsupported
directory-only metadata fields from the Claude manifest and realigning the generator,
validator, and documentation so the committed packages, the source of truth, and the
checks all agree.

## What changed

- Removed the directory-only fields `icon`, `privacyPolicyUrl`, `termsOfServiceUrl`,
  `supportUrl`, and `documentationUrl` from the Claude `plugin.json` source of truth.
  Claude Code's manifest schema does not recognize these fields -- `claude plugin
  validate` reports each as an unknown field -- so shipping them produced avoidable
  validation warnings. Both Claude packages now validate with zero warnings under
  `claude plugin validate` and `claude plugin validate --strict`.
- Fixed the generator (`scripts/build_plugins.py`) to stop emitting those fields, so the
  committed Claude packages match what the generator produces (the 1.2.1 remediation had
  hand-edited the generated output only, leaving build drift and a failing release check).
- Updated the release validator (`scripts/validate_release.py`): it now asserts the
  unsupported fields are absent from the Claude manifest and still confirms the icon
  asset ships inside the plugin root at `.claude-plugin/icon.png`.
- Removed the now-unused `support_url`/`documentation_url` keys from the `claude:` block
  of both `_source/manifest.yaml` files (the OpenAI render still uses its own
  `openai.support_url` and `shared_urls`). Added source comments explaining the policy.
- Updated `Docs/plugin-validation.md` to document the corrected policy: which fields the
  Claude manifest carries, that the icon ships as an in-root asset read by path
  convention, and that support/privacy/terms are conveyed through the marketplace
  manifest owner contact, the repository `SUPPORT.md`/`PRIVACY.md`/`TERMS.md`, and the
  OpenAI package's `interface` URLs (a documented per-platform schema difference, not a
  capability gap).
- Resolved an unresolved `TODO (Marvin)` note that was shipping in `PRIVACY.md`.
- Bumped Capture Team and Proposal Team to 1.2.2 across all manifest locations on both
  platforms, keeping Claude/OpenAI versions and the marketplace metadata version in
  lockstep.

## Cross-platform parity

The OpenAI/Codex package retains `interface.supportURL`, `privacyPolicyURL`, and
`termsOfServiceURL` because the Codex manifest schema recognizes them. The Claude
manifest omits the equivalents because Claude Code's schema does not. No behavioral
capability was added or removed on either surface; the capability contracts in each
team's `_source/capabilities.yaml` are unchanged and still validate on both platforms.

## Validation evidence

- `scripts/check_build_drift.py`: PASS -- zero generated-file drift and no version drift
  for both teams.
- `scripts/validate_release.py`: PASS -- marketplace manifests, package metadata,
  capability contracts, skill files, and documentation links.
- `claude plugin validate ./Plugins/<team>/claude --strict`: passed for both teams with
  zero warnings; `claude plugin validate ./.claude-plugin/marketplace.json` passed.
- `scripts/build_release_packages.py`: built and re-extracted all four v1.2.2 archives;
  extracted checksums matched the committed generated packages.
- `scripts/build_openai_zip.py --team all`: rebuilt both submission zips; `diff -rq`
  against each source `openai/` tree was silent (byte-for-byte match).
- Claude Code, isolated configuration: added the repository marketplace and installed
  Capture Team v1.2.2 and Proposal Team v1.2.2 into a clean config directory; both
  enabled. Claude discovered 4 Capture skills and 8 Proposal skills. No directory-only
  metadata warnings (the fields are now absent).
- Negative-case backstops verified present on both surfaces: Chet's no-fit-score rule,
  the capture no-send/no-CRM-write gate, Blair's approval-before-outreach rule, Chase's
  human-decides Go/No-Go framing, and Priya's no-pricing-without-config gate.

These tests validate the generated archives and direct/repository marketplace installs.
They do not establish that v1.2.2 is live in either provider's public directory.
