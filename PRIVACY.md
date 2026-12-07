# Privacy Policy — THINK School

Canonical version: [compoundleverage.com/privacy](https://www.compoundleverage.com/privacy/).

The notes below describe how THINK School plugins handle data — bring-your-own-data,
third-party MCP connectors you authorize yourself, and no server-side collection. They
govern plugin distribution through this repository; where the canonical website policy
and these notes differ on plugin-distribution specifics, these notes describe the
plugins' actual behavior.

_Repository review updated: 2026-12-06. Verify data-handling statements against platform and connector behavior before updating the canonical website policy._

THINK School plugins are **bring-your-own-data**: each plugin runs inside your own
Claude Code, Codex, or ChatGPT session and connects only to services and accounts
you configure yourself (for example, your own Notion workspace, your own Hunter.io
key, your own email send-from account).

## Distribution and platform boundaries

Direct GitHub installation and official marketplace distribution are separate channels. The repository packages do not themselves provide a Compound Leverage-hosted collection endpoint. AI platforms, GitHub, marketplaces, and user-authorized connectors may independently process data under their own terms and privacy notices. This policy does not claim third-party platforms collect no data.

## What Compound Leverage collects

**Nothing server-side.** THINK School has no backend, no hosted database, and no
analytics pipeline of its own. The plugins are Markdown instructions and manifest
files distributed through this repository; they do not phone home, log your data,
or transmit anything to Compound Leverage.

## What the plugins can access

When you run a THINK School plugin, it acts through the AI assistant session you're
already using (Claude Code, Codex, or ChatGPT) and any MCP connectors you have
authorized in that session (e.g. Notion, Google Drive, Hunter.io, GitHub). Those
connectors are governed by **your** agreement with **their** providers, not by
Compound Leverage. Review each connector's own privacy terms before authorizing it.

## Your data stays yours

- No proprietary Compound Leverage data, client data, or methodology ships in
  these public plugins.
- Nothing you enter into `customization/` config files, or any data your
  connected accounts return, is collected or retained by Compound Leverage.

## Contact

Questions about this policy: [partners@compoundleverage.com](mailto:partners@compoundleverage.com).
