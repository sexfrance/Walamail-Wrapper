import warnings
import requests
from typing import List, Dict, Any, Optional

__version__ = "0.2.0"


class WalaMailClient:
    """
    WalaMail API Wrapper for Python.
    """

    def __init__(self, api_token: str, base_url: str = "https://walamail.com"):
        self.api_token = api_token
        self.base_url = base_url.rstrip('/')
        self.headers = {
            "Authorization": f"Bearer {api_token}",
            "Content-Type": "application/json",
            "User-Agent": f"WalaMail-Python-Client/{__version__}"
        }

    def _request(self, method: str, endpoint: str, data: Optional[Dict] = None, params: Optional[Dict] = None) -> Dict[str, Any]:
        url = f"{self.base_url}{endpoint}"
        response = requests.request(method, url, json=data, params=params, headers=self.headers)

        try:
            res_json = response.json()
        except ValueError:
            response.raise_for_status()
            return {}

        if not response.ok:
            error_msg = res_json.get('error', response.reason)
            raise Exception(f"API Error ({response.status_code}): {error_msg}")

        return res_json

    def get_balance(self) -> Dict[str, Any]:
        """Get your current balance and transaction history."""
        return self._request("GET", "/api/user/balance")

    def get_stock(self) -> List[Dict[str, Any]]:
        """List available products and their stock levels."""
        res = self._request("GET", "/api/v1/stock")
        return res.get('data', [])

    def purchase(
        self,
        product_id: int,
        quantity: int,
        format: str = "oauth",
        delimiter: str = "|",
        forward_to: Optional[str] = None,
        disable_junk: bool = False,
    ) -> Dict[str, Any]:
        """
        Purchase accounts via the v1 API.

        Args:
            product_id: The ID of the product to buy.
            quantity: Number of accounts.
            format: 'oauth' (email|pass|token|id) or 'standard' (email|pass).
            delimiter: '|', ':', or '-'.
            forward_to: Optional email address. When set, the forwarding add-on
                is enabled and every purchased account is configured to
                auto-forward its inbox to this address (+$1.00 / 1,000).
            disable_junk: When True, the junk/spam-filter-off add-on is enabled
                for every account (+$0.10 / 1,000).

        Returns a dict with the delivered order, flattened for convenience:
            {
                "tradeNo": str,
                "orderId": str,
                "productName": str,
                "quantity": int,
                "totalAmount": float,
                "credentials": [str, ...],
                "orders": [ ... raw order objects ... ],
            }

        Note: add-ons are processed asynchronously after delivery. Use
        get_orders() to poll their status (addon_forward_status /
        addon_junk_status: pending -> completed / partial / failed).
        """
        data: Dict[str, Any] = {
            "productId": product_id,
            "quantity": quantity,
            "format": format,
            "delimiter": delimiter,
        }
        if forward_to:
            data["addonForward"] = True
            data["addonForwardTarget"] = forward_to
        if disable_junk:
            data["addonJunk"] = True

        res = self._request("POST", "/api/v1/purchase", data=data)
        payload = res.get('data', {})
        orders = payload.get('orders', [])
        first = orders[0] if orders else {}
        return {
            "tradeNo": first.get("tradeNo"),
            "orderId": first.get("orderId"),
            "productName": first.get("productName"),
            "quantity": quantity,
            "totalAmount": payload.get("totalAmount"),
            "credentials": first.get("credentials", []),
            "orders": orders,
        }

    def get_orders(self, page: int = 1, limit: int = 50) -> List[Dict[str, Any]]:
        """
        List your order history (summary rows, newest first) with pagination.

        Each row includes order_id, product, quantity, total, status,
        created_at, and the add-on fields addon_forward / addon_forward_status
        and addon_junk / addon_junk_status.

        Args:
            page: 1-based page number.
            limit: Page size (1-100, default 50).
        """
        params = {"page": page, "limit": limit}
        res = self._request("GET", "/api/v1/orders", params=params)
        return res.get('data', [])

    def get_accounts(self, page: int = 1, limit: int = 50) -> Dict[str, Any]:
        """List your purchased accounts with pagination."""
        params = {"page": page, "limit": limit}
        res = self._request("GET", "/api/v1/accounts", params=params)
        return res.get('data', {})

    def get_account_details(self, account_id: str) -> Dict[str, Any]:
        """Get full details and Graph API instructions for a specific account."""
        data = {"accountId": account_id}
        res = self._request("POST", "/api/v1/accounts", data=data)
        return res.get('data', {})

    def list_mail_accounts(self) -> List[Dict[str, Any]]:
        """
        Deprecated: the /api/v1/mail endpoint no longer exists. This now returns
        the accounts list from get_accounts(). Call get_accounts() directly.
        """
        warnings.warn(
            "list_mail_accounts() is deprecated and will be removed; "
            "use get_accounts() instead.",
            DeprecationWarning,
            stacklevel=2,
        )
        return self.get_accounts().get('accounts', [])
