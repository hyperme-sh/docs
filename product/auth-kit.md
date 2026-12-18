# Product auth kit

Status: proposed for the wallet door. 2026-09-01.
Decision remains: [customer-interfaces.md](customer-interfaces.md) (2026-08-27; CLI and visor login 2026-09-25). Portal humans stay Keycloak. Agents and scripts stay on API keys. Hosts stay `device_secret`. CLI and visor humans use native-app OAuth and a keychain refresh token.
Agreed: 2026-09-01. Not coded on Hypermesh yet.
Does not replace: [payments.md](../public-bundle/payments.md), [customer-interfaces.md](customer-interfaces.md)

Shared primitive kit. Audience adapters. Products pick adapters.

Updated 2026-09-27: Hypermesh launch pays in USDC on Base. The renter's SIWE-bound address is the onramp destination, paying address, and refund address; portal login stays Keycloak. [design/payments-usdc-onramp.md](design/payments-usdc-onramp.md). The earlier line "the first dollar is cards" now applies to the test plane only.

## Kit

Four primitives. Products pick adapters. They do not share a screen.

**EIP-4361 SIWE verify.** Session binds to the Ethereum address.

**Local capability key.** Gun SEA P-256 on mesh products. Separate from the Ethereum key. The wallet signs in. The capability key does the work.

**WebAuthn PRF envelope.** Optional recovery. Test after SIWE works. Envelope is ≥2 KEKs. IndexedDB. `rp.id` per origin. Liked. Hypermesh portal stays Keycloak this quarter.

**SociACL Check.** Grants later. Login stays the adapters below.

## Audience adapters

| Who | How |
|---|---|
| s3r.ch | **Wallet first:** SIWE is primary login (`FyberLabs/s3r.ch` `lib/identity/`). **OAuth backup:** same Panopticon Keycloak realm and brokers as Hypermesh (Microsoft Entra, GitHub, Google). Link `sub` ↔ checksummed address; Gun / forum owner stays the address. Not coded yet — [s3r.ch oauth-idp.md](https://github.com/FyberLabs/s3r.ch/blob/master/docs/oauth-idp.md). |
| Hypermesh portal humans | Keep Panopticon Keycloak OIDC. SIWE is the later wallet door, linked to the same user. |
| Hypermesh CLI / visor humans | Native-app OAuth against Panopticon Keycloak. Refresh token in the OS keychain. [customer-interfaces.md](customer-interfaces.md). |
| Hypermesh agents / scripts | API key. |
| Visor orchestrator → leased model | Caller key forwarded; model has no IdP. [design/agent-login-flow.md](design/agent-login-flow.md). |
| Hypermesh hosts | `device_secret`. Host path. |
| Corp (Odoo, GitLab, agent-portal NextAuth/B2C) | Entra. Out of this kit. |

Keycloak brokers for humans (portal, CLI/visor, and s3r.ch backup) stay the shared set: **microsoft**, **github**, **google**. s3r.ch does not get a second set of OAuth apps.

s3r.ch identity is a public wallet-trace graph (wallet session, not email/password or government KYC). That graph is the Hypermesh reuse candidate, not their Gun feed or RSS3 rails.

First SIWE lives in s3r.ch. Later operator productization is parked in [s3rch-panopticon-operator-install.md](s3rch-panopticon-operator-install.md). Wallet door stays parked.

## Languages

Spec + test vectors are the source of truth.

- TypeScript client for web.
- Go verifier later on host / control plane.
- Spec first; a Go verifier can read the same vectors.
