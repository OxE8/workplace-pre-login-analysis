#!/usr/bin/env python3
# language: Python 3.8+
# endpoint: graph.workplace.com/at_work/pre_login_info
# purpose:  Pre-login identifier resolution — SSO, company info, password reset URL
# captured: via MITM proxy after libcoldstart.so TLS pinning bypass

import requests
import json

# ── endpoint ──────────────────────────────────────────────────────────────────
URL = "https://graph.workplace.com/at_work/pre_login_info"

# ── payload fields ────────────────────────────────────────────────────────────
# supports_sso_registration      → tells server client can handle SSO registration flow
# supports_non_business_email    → client accepts non-corporate email (gmail etc)
# supports_needs_password_reset_url → server returns password reset deeplink if needed
# device_id                      → per-device UUID (stable across sessions)
# identifier                     → email or phone being looked up
# identifier_type                → "email" | "phone"
# pre_login_flow_type            → "SIGNUP" | "LOGIN" — changes server response shape
# locale                         → UI locale
# client_country_code            → ISO 3166-1 alpha-2 — affects regional routing
# fb_api_req_friendly_name       → internal analytics tag for this request type
# fb_api_caller_class            → Java class that made this call (WorkPreLoginInfoManager)
# access_token                   → app-level token: appid|appsecret_hash
#                                  format: "1442593136019356|b10f10a8f07b7eb4fe37065fc16cce1b"
#                                  NOT a user token — this is the Workplace app's own token

payload = {
    "supports_sso_registration":        "true",
    "supports_non_business_email":      "true",
    "supports_needs_password_reset_url":"true",
    "device_id":                        "627f6d55-f14c-4199-bffe-1624c28f6c67",
    "identifier":                       "target@company.com",   # ← change this
    "identifier_type":                  "email",
    "pre_login_flow_type":              "SIGNUP",               # or "LOGIN"
    "locale":                           "en_US",
    "client_country_code":              "BD",
    "fb_api_req_friendly_name":         "at_work_pre_login_info",
    "fb_api_caller_class":              "WorkPreLoginInfoManager",
    "access_token":                     "1442593136019356|b10f10a8f07b7eb4fe37065fc16cce1b",
}

# ── headers ───────────────────────────────────────────────────────────────────
# User-Agent (FBAN string breakdown):
#   FBAN/AtWorkForAndroid     → app identifier
#   FBAV/585.0.0.43.54        → app version
#   FBBV/1100628297           → build version (monotonic)
#   FBDM/{density=2.0,...}    → display metrics
#   FBLC/en_US                → locale
#   FBCR/Banglalink           → carrier name
#   FBMF/Xiaomi FBBD/Redmi   → manufacturer / device
#   FBPN/com.facebook.work   → package name
#   FBDV/220333QAG            → device model
#   FBSV/13                   → Android API level
#   FBCA/arm64-v8a            → ABI

# authorization: "OAuth null"
#   null token = pre-auth request, server accepts app-level token from payload instead

# x-meta-zca2    → CDN/zero-rating routing token (device+session bound, expires)
# x-zero-eh      → zero-rating endpoint hash
# x-fb-rmd       → "state=NO_MATCH" = not on a zero-rated network
# x-zero-f-device-id → family device ID for cross-app identity (FB+IG+WA+Work)
# app-scope-id-header → matches device_id in payload
# x-fb-net-hni / x-fb-sim-hni → 47003 = Banglalink Bangladesh MCC+MNC
# x-fb-device-group  → device capability bucket (affects feature flags in response)
# x-fb-http-engine   → Tigon/Liger = Facebook's internal HTTP/2 stack
# x-fb-conn-uuid-client → per-connection UUID (base64)

headers = {
    "User-Agent": (
        "[FBAN/AtWorkForAndroid;FBAV/585.0.0.43.54;FBBV/1100628297;"
        "FBDM/{density=2.0,width=720,height=1601};FBLC/en_US;FBRV/0;"
        "FBCR/Banglalink;FBMF/Xiaomi;FBBD/Redmi;FBPN/com.facebook.work;"
        "FBDV/220333QAG;FBSV/13;FBOP/1;FBCA/arm64-v8a:;]"
    ),
    "Accept-Encoding":              "gzip, deflate",
    "x-fb-request-analytics-tags": json.dumps({
        "network_tags": {
            "product":       "1442593136019356",
            "purpose":       "none",
            "retry_attempt": "0"
        },
        "application_tags": "unknown"
    }),
    "priority":                 "u=3, i",
    "authorization":            "OAuth null",
    "x-fb-rmd":                 "state=NO_MATCH",
    "x-fb-connection-quality":  "EXCELLENT",
    "x-fb-friendly-name":       "at_work_pre_login_info",
    "x-zero-f-device-id":       "47ae5366-aa65-445d-8e05-b3b119ea63c7",
    "x-fb-net-hni":             "47003",
    "x-fb-sim-hni":             "47003",
    "x-meta-zca2":              "AkO44wwBfEmXw1cHDj0_uFVXp3c6SwO_n1prcYHpyLBnBA7XApePzySj15_tnIuFdy71Rrwm_04TGekm1kgL4GzR1X-tZVGDhhK-380gO38qEVSAfg",
    "content-encoding":         "gzip",
    "x-zero-eh":                "664c0faaac849cb891d0a261fbb72a12",
    "app-scope-id-header":      "627f6d55-f14c-4199-bffe-1624c28f6c67",
    "x-fb-connection-type":     "WIFI",
    "x-meta-zca":               "empty_token",
    "x-fb-device-group":        "1432",
    "x-tigon-is-retry":         "False",
    "x-fb-http-engine":         "Tigon/Liger",
    "x-fb-client-ip":           "True",
    "x-fb-server-cluster":      "True",
    "x-fb-conn-uuid-client":    "VF7ioVPKfuY3Fh2/AJWAJg==",
}

# ── request ───────────────────────────────────────────────────────────────────
def pre_login_info(identifier: str, flow: str = "LOGIN") -> dict:
    payload["identifier"]           = identifier
    payload["pre_login_flow_type"]  = flow

    response = requests.post(URL, data=payload, headers=headers)

    print(f"[*] Status  : {response.status_code}")
    print(f"[*] Response:")

    try:
        data = response.json()
        print(json.dumps(data, indent=2))
        return data
    except Exception:
        print(response.text)
        return {}

# ── response fields (what server returns) ─────────────────────────────────────
# login_type        → "SSO" | "PASSWORD" | "SAML" | "OIDC"
# sso_url           → redirect URL if SSO
# company_name      → workspace name tied to email domain
# workplace_subdomain → <company>.workplace.com
# needs_password_reset → bool — if true, password_reset_url is populated
# password_reset_url  → deeplink for reset flow
# identifier_exists   → bool — whether email is registered
# can_register        → bool — available for SIGNUP flow

if __name__ == "__main__":
    import sys
    target = sys.argv[1] if len(sys.argv) > 1 else input("Email/identifier: ").strip()
    flow   = sys.argv[2] if len(sys.argv) > 2 else "LOGIN"
    pre_login_info(target, flow)



"""
import requests

url = "https://graph.workplace.com/at_work/pre_login_info"

payload = {
  'supports_sso_registration': "true",
  'supports_non_business_email': "true",
  'supports_needs_password_reset_url': "true",
  'device_id': "627f6d55-f14c-4199-bffe-1624c28f6c67",
  'identifier': "OxE8@gmail.com",
  'identifier_type': "email",
  'pre_login_flow_type': "SIGNUP",
  'locale': "en_US",
  'client_country_code': "BD",
  'fb_api_req_friendly_name': "at_work_pre_login_info",
  'fb_api_caller_class': "WorkPreLoginInfoManager",
  'access_token': "1442593136019356|b10f10a8f07b7eb4fe37065fc16cce1b"
}

headers = {
  'User-Agent': "[FBAN/AtWorkForAndroid;FBAV/585.0.0.43.54;FBBV/1100628297;FBDM/{density=2.0,width=720,height=1601};FBLC/en_US;FBRV/0;FBCR/Banglalink;FBMF/Xiaomi;FBBD/Redmi;FBPN/com.facebook.work;FBDV/220333QAG;FBSV/13;FBOP/1;FBCA/arm64-v8a:;]",
  'Accept-Encoding': "gzip, deflate",
  'x-fb-request-analytics-tags': "{\"network_tags\":{\"product\":\"1442593136019356\",\"purpose\":\"none\",\"retry_attempt\":\"0\"},\"application_tags\":\"unknown\"}",
  'priority': "u=3, i",
  'authorization': "OAuth null",
  'x-fb-rmd': "state=NO_MATCH",
  'x-fb-connection-quality': "EXCELLENT",
  'x-fb-friendly-name': "at_work_pre_login_info",
  'x-zero-f-device-id': "47ae5366-aa65-445d-8e05-b3b119ea63c7",
  'x-fb-net-hni': "47003",
  'x-fb-sim-hni': "47003",
  'x-meta-zca2': "AkO44wwBfEmXw1cHDj0_uFVXp3c6SwO_n1prcYHpyLBnBA7XApePzySj15_tnIuFdy71Rrwm_04TGekm1kgL4GzR1X-tZVGDhhK-380gO38qEVSAfg",
  'content-encoding': "gzip",
  'x-zero-eh': "664c0faaac849cb891d0a261fbb72a12",
  'app-scope-id-header': "627f6d55-f14c-4199-bffe-1624c28f6c67",
  'x-fb-connection-type': "WIFI",
  'x-meta-zca': "empty_token",
  'x-fb-device-group': "1432",
  'x-tigon-is-retry': "False",
  'x-fb-http-engine': "Tigon/Liger",
  'x-fb-client-ip': "True",
  'x-fb-server-cluster': "True",
  'x-fb-conn-uuid-client': "VF7ioVPKfuY3Fh2/AJWAJg=="
}

response = requests.post(url, data=payload, headers=headers)

print(response.text)
"""
