# ShopEasy Security Scan Record

This file is a template. Run Trivy against the exact image tags you intend to publish, then fill in real results. No scan has been run as part of generating this starter project.

## Scan metadata

- Scan date:
- Trivy version:
- Docker host / OS:
- Scanner database update time:

## Image findings

| Image | Tag / digest | Critical | High | Medium | Low | Unfixed | Action / status |
|---|---|---:|---:|---:|---:|---:|---|
| ShopEasy frontend | | | | | | | |
| ShopEasy backend | | | | | | | |
| MySQL | | | | | | | |
| Redis | | | | | | | |

## Remaining vulnerabilities

For each remaining finding, document:

- Vulnerability ID and package:
- Severity and CVSS (as reported):
- Installed version:
- Fixed version (or none available):
- Whether the image is affected at runtime:
- Mitigation / reason it remains:
- Owner and review date:

## Remediation workflow

1. Update the affected base image or dependency to a supported fixed version.
2. Rebuild the image without relying on stale layers: `docker compose build --no-cache`.
3. Rerun Trivy and compare results.
4. Keep the scan output with the release evidence.
5. Do not suppress findings without documenting the reason and approval.

## Important

Do not enter guessed vulnerability counts. Findings change as upstream packages and Trivy's vulnerability database change. This report must be completed from actual scan output.
