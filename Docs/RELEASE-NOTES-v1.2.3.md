# Release notes: v1.2.3 disclosure cleanup and runtime doc-link exception

Release date: 2026-12-06

Patch release. No capability change on either platform. Follow-up to 1.2.2, addressing
contact-email and community-link accuracy and a monetization-disclosure policy decision
made during reviewer remediation follow-up.

## What changed

- `PRIVACY.md`: policy-question contact changed from `partners@compoundleverage.com`
  (scoped to partnerships/sales) to `support@compoundleverage.com`.
- Removed the "Optional paid service" / "Optional training" sections from both teams'
  OpenAI READMEs (`_source/readme/openai.md`), and the matching "Optional paid offerings
  disclosure" paragraph from both teams' `_source/descriptions.yaml`
  (`openai_long_description`). Decision: the plugin's own GitHub README and marketplace
  listing description are not where users actually discover or evaluate the product, so
  disclosure text there was dropped rather than relocated. The marketplace manifest's
  structured `homepage` / `support_url` / `privacy_policy` / `terms_of_service` fields
  remain the canonical place for that information.
- Fixed a dead Skool community link: `skool.com/thinkschool/about` (404) replaced with
  the live group slug `skool.com/work-less-do-more-2569/about` in `SUPPORT.md`,
  `TERMS.md`, and `Docs/README.md`.
- `Plugins/_shared/directory-safe-runtime.md`: carved a narrow exception into the
  no-links-in-task-output rule — if a user asks how to use the plugin or deliver work
  with it, task output may point to the packaged **documentation** link. Publisher,
  support, privacy, and terms links remain listing/README-only; no promotional or
  third-party community links are added to task output under any circumstance.
- Version bump: both platforms, both teams, 1.2.2 -> 1.2.3 (content changed on both
  platforms for both teams after the 1.2.2 package was finalized, per
  `Docs/distribution-and-release.md`'s "increment both platform versions for each
  changed team to the same semver").

## Verification performed

- Build-drift (`scripts/build_plugins.py --check`): zero diff, both teams.
- Release validation (`scripts/validate_release.py`): PASS.
- Native validation (`claude plugin validate --strict`): PASS, both teams, zero warnings.
- Clean install (isolated `CLAUDE_CONFIG_DIR`, marketplace added from this checkout):
  both plugins install and enable at 1.2.3.
- Positive functional: all 12 installed `SKILL.md` files carry the new documentation-link
  exception language; zero shipped files contain `skool.com` or `managed-teams-plans`.
- Negative functional (authorization-gate backstop): gate language (no-fit-score,
  no-CRM-write, approval-before-outreach, Go/No-Go, etc.) still present post-regeneration.
