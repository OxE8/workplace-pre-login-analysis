# workplace-pre-login-analysis

> **Reverse-engineered documentation of Meta Workplace Android's `pre_login_info` endpoint — identifier resolution, SSO detection, payload structure & header analysis.**

```
    Workplace - Version : 585.0.0.43.54
```
## Proof link or Assets
```
 
https://raw.githubusercontent.com/OxE8/workplace-pre-login-analysis/main/assets/5_6107140781322019392.mp4
 
```

---

## Overview

Before a user enters their password, Meta Workplace Android calls `graph.workplace.com/at_work/pre_login_info` to resolve the identifier (email/phone) against registered Workplace organizations. This endpoint reveals:

- Whether the email is registered in any Workplace org
- Login method — Password / SSO / SAML / OIDC
- SSO redirect URL
- Company/workspace name and subdomain
- Whether password reset is required

This request was captured via MITM proxy after bypassing TLS certificate pinning in `libcoldstart.so`.

---

## Endpoint

```
POST https://graph.workplace.com/at_work/pre_login_info
```

No user authentication required — app-level token only.

---

## Payload Fields

| Field | Value | Purpose |
|---|---|---|
| `identifier` | email or phone | Target identifier to resolve |
| `identifier_type` | `email` \| `phone` | Identifier format |
| `pre_login_flow_type` | `LOGIN` \| `SIGNUP` | Changes response shape |
| `device_id` | UUID v4 | Per-device stable identifier |
| `access_token` | `appid\|appsecret_hash` | App-level token — NOT user token |
| `supports_sso_registration` | `true` | Client can handle SSO flow |
| `supports_non_business_email` | `true` | Accept non-corporate emails |
| `supports_needs_password_reset_url` | `true` | Server returns reset deeplink if needed |
| `locale` | `en_US` | UI locale |
| `client_country_code` | ISO 3166-1 | Regional routing |
| `fb_api_req_friendly_name` | `at_work_pre_login_info` | Internal analytics tag |
| `fb_api_caller_class` | `WorkPreLoginInfoManager` | Originating Java class |

---

## Access Token Format

```
1442593136019356|b10f10a8f07b7eb4fe37065fc16cce1b
      ↑                      ↑
   app_id            appsecret_proof hash
```

This is the **Workplace Android app's own token** — static, not tied to any user session. It authenticates the app, not the user.

---

## Headers

| Header | Purpose |
|---|---|
| `User-Agent` | FBAN string — app version, device, OS, carrier |
| `authorization` | `OAuth null` — pre-auth, server uses payload token |
| `x-meta-zca2` | CDN / zero-rating routing token (session-bound) |
| `x-zero-f-device-id` | Cross-app family device ID (FB + IG + WA + Work) |
| `app-scope-id-header` | Matches `device_id` in payload |
| `x-fb-net-hni` / `x-fb-sim-hni` | MCC+MNC carrier code (47003 = Banglalink BD) |
| `x-fb-rmd` | `state=NO_MATCH` = not on zero-rated network |
| `x-fb-device-group` | Device capability bucket — affects feature flags |
| `x-fb-http-engine` | `Tigon/Liger` = Facebook's internal HTTP/2 stack |
| `x-fb-conn-uuid-client` | Per-connection UUID (base64) |
| `x-tigon-is-retry` | Retry flag for the HTTP engine |

### FBAN User-Agent breakdown

```
FBAN/AtWorkForAndroid   → app identifier
FBAV/585.0.0.43.54      → app version
FBBV/1100628297         → build version (monotonic)
FBDM/{density=2.0,...}  → display metrics
FBLC/en_US              → locale
FBCR/Banglalink         → carrier name
FBMF/Xiaomi             → manufacturer
FBBD/Redmi              → device board
FBPN/com.facebook.work  → package name
FBDV/220333QAG          → device model codename
FBSV/13                 → Android API level
FBCA/arm64-v8a          → ABI
```

---

## Response Fields

```json
{
  "login_type": "SSO",
  "sso_url": "https://sso.company.com/saml/...",
  "company_name": "Acme Corp",
  "workplace_subdomain": "acme",
  "identifier_exists": true,
  "can_register": false,
  "needs_password_reset": false,
  "password_reset_url": null
}
```

| Field | Purpose |
|---|---|
| `login_type` | `PASSWORD` \| `SSO` \| `SAML` \| `OIDC` |
| `sso_url` | Redirect URL for SSO login |
| `company_name` | Org name tied to email domain |
| `workplace_subdomain` | `<company>.workplace.com` |
| `identifier_exists` | Whether email is registered |
| `can_register` | Available for SIGNUP flow |
| `needs_password_reset` | If true, `password_reset_url` populated |

---

## Usage

```bash
pip install requests
python3 wp_pre_login_info.py target@company.com LOGIN
```

Or interactive:
```bash
python3 wp_pre_login_info.py
# Email/identifier: target@company.com
```

---

## Relationship to TLS Patcher

This request was captured using [`workplace-tls-patcher`](https://github.com/YOUR_USERNAME/workplace-tls-patcher) — which disables certificate pinning in `libcoldstart.so` to allow MITM interception of Workplace traffic.

**Capture setup:**
```
Android device (rooted)
   └── libcoldstart.so patched (TLS pinning disabled)
   └── WiFi proxy → Burp Suite / mitmproxy
         └── graph.workplace.com/at_work/pre_login_info  ← captured here
```

---

## Methodology

| Step | Tool |
|---|---|
| TLS pinning bypass | `libcoldstart.so` binary patch (see linked repo) |
| Traffic capture | Burp Suite — intercept POST to `graph.workplace.com` |
| Payload decode | Manual — `application/x-www-form-urlencoded` |
| Header analysis | Per-field cross-reference with FBAN spec & BoringSSL source |
| Token analysis | App-level token format — `appid\|appsecret_proof` |
| Response mapping | Live requests with varied identifiers |

---

## Related Repos

| Repo | Purpose |
|---|---|
| `workplace-tls-patcher` | Disable TLS pinning in libcoldstart.so |
| `fb-android-bloks-login-analysis` | Full Bloks CAA login flow after pre_login_info |

---

## Disclaimer

For security research and educational purposes only. All testing performed on accounts and devices owned by the researcher. Findings related to authentication vulnerabilities should be reported via [Facebook Bug Bounty](https://www.facebook.com/whitehat).
