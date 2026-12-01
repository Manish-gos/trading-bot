"""HTTPS sessions that work behind corporate proxies.

Corporate networks often re-sign HTTPS with their own root certificate,
which Windows trusts but Python does not. We merge the Windows certificate
store with certifi, so verification stays ON and still works.
"""
from __future__ import annotations

import ssl
import sys
from functools import lru_cache
from pathlib import Path

import certifi

ROOT = Path(__file__).resolve().parent.parent


@lru_cache
def ca_bundle() -> str:
    pem = [Path(certifi.where()).read_text(encoding="utf-8")]
    if sys.platform == "win32":
        for store in ("ROOT", "CA"):
            try:
                for cert, enc, _ in ssl.enum_certificates(store):
                    if enc == "x509_asn":
                        pem.append(ssl.DER_cert_to_PEM_cert(cert))
            except Exception:
                pass
    path = ROOT / "data" / ".ca_bundle.pem"
    path.parent.mkdir(exist_ok=True)
    path.write_text("\n".join(pem), encoding="utf-8")
    return str(path)


@lru_cache
def yf_session():
    """curl_cffi session for yfinance."""
    from curl_cffi import requests as creq
    return creq.Session(impersonate="chrome", verify=ca_bundle())
