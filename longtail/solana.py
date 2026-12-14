"""Read-only Solana checks via public JSON-RPC. No keys, no signing, no trading.

Signals collected per mint:
  * mint authority still active  -> supply can be inflated by the authority
  * freeze authority still active -> holder accounts can be frozen
  * top-10 holder concentration   -> a few wallets can move/exit the market
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any, Optional

from .models import SolanaCheck

DEFAULT_RPC = "https://api.mainnet-beta.solana.com"


def concentration_pct(amounts: list[float], supply_ui: Optional[float]) -> Optional[float]:
    """Share of total supply held by `amounts`, as a percentage (pure)."""
    if not supply_ui or supply_ui <= 0 or not amounts:
        return None
    return round(100.0 * sum(amounts) / supply_ui, 2)


class SolanaClient:
    def __init__(self, rpc_url: Optional[str] = None, timeout: float = 15.0) -> None:
        self.rpc_url = rpc_url or os.environ.get("SOLANA_RPC_URL", DEFAULT_RPC)
        self.timeout = timeout

    def _call(self, method: str, params: list[Any]) -> Any:
        body = json.dumps(
            {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
        ).encode("utf-8")
        request = urllib.request.Request(
            self.rpc_url,
            data=body,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(request, timeout=self.timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
        if "error" in payload:
            raise RuntimeError(f"Solana RPC error: {payload['error']}")
        return payload.get("result")

    def check_mint(self, mint: str) -> SolanaCheck:
        """Never raises: failures come back as SolanaCheck(ok=False, error=...)."""
        check = SolanaCheck(mint=mint)
        try:
            info = self._call(
                "getAccountInfo", [mint, {"encoding": "jsonParsed"}]
            )
            parsed = ((info or {}).get("value") or {}).get("data", {}).get("parsed", {})
            if parsed.get("type") != "mint":
                check.error = "account is not a token mint"
                return check
            mint_info = parsed.get("info", {})
            check.decimals = mint_info.get("decimals")
            check.mint_authority = mint_info.get("mintAuthority")
            check.freeze_authority = mint_info.get("freezeAuthority")

            supply = self._call("getTokenSupply", [mint])
            supply_value = (supply or {}).get("value", {})
            check.supply_ui = supply_value.get("uiAmount")

            largest = self._call("getTokenLargestAccounts", [mint])
            amounts = [
                float(row["uiAmount"])
                for row in (largest or {}).get("value", [])
                if row.get("uiAmount") is not None
            ]
            check.top10_concentration_pct = concentration_pct(amounts[:10], check.supply_ui)
            check.largest_account_pct = concentration_pct(amounts[:1], check.supply_ui)
            check.ok = True
        except (urllib.error.URLError, TimeoutError, RuntimeError, ValueError) as exc:
            check.error = str(exc)
        return check
