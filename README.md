<!-- SPONSOR-START -->
---

<div align="center">

### 🌐 Need Proxies? Check out my services

<a href="https://vaultproxies.com" target="_blank" rel="noopener noreferrer">
  <img src="https://i.imgur.com/TF165pP.gif" alt="VaultProxies">
</a>
<p></p>

<table>
  <tr>
    <th>Service</th>
    <th>Pricing</th>
    <th>Features</th>
  </tr>
  <tr>
    <td><b><a href="https://vaultproxies.com" target="_blank" rel="noopener noreferrer">🔮 VaultProxies</a></b></td>
    <td><code>$1.00/GB</code> residential</td>
    <td>Residential · IPv6 · Residential Unlimited · Datacenter</td>
  </tr>
  <tr>
    <td><b><a href="https://nullproxies.com" target="_blank" rel="noopener noreferrer">🌑 NullProxies</a></b></td>
    <td><code>$0.75/GB</code> residential</td>
    <td>Residential · Residential Unlimited · DC Unlimited · Mobile Proxies</td>
  </tr>
  <tr>
    <td><b><a href="https://strikeproxy.net" target="_blank" rel="noopener noreferrer">⚡ StrikeProxy</a></b></td>
    <td><code>$0.75/GB</code> residential</td>
    <td>Residential · Residential Unlimited · DC Unlimited · Mobile Proxies</td>
  </tr>
</table>
</div>

<!-- SPONSOR-END -->

# WalaMail API Wrapper

A professional Python client library for interacting with the WalaMail API. This wrapper allows you to automate account management, check balances, and handle bulk purchases with custom formatting.

---

## 🚀 Installation

You can install the wrapper directly using pip:

```bash
pip install walamail
```

*Note: Requires `requests` library (handled automatically by pip).*

---

## 🔑 Authentication

Access requires an **API Token**. You can generate or retrieve your token from the WalaMail Dashboard under **User Settings > API Keys**.

All requests are authenticated via the `Authorization: Bearer <token>` header, which the client handles automatically.

---

## 📖 Quick Start

```python
from walamail import WalaMailClient

# 1. Initialize the client
client = WalaMailClient(api_token="your_api_token")  # default base_url: https://walamail.com

# 2. Check your balance
balance_info = client.get_balance()
print(f"💰 Balance: ${balance_info['balance']}")

# 3. Check what's in stock
stock = client.get_stock()
for item in stock:
    print(f"📦 {item['name']} - Price: ${item['price']} - Available: {item['stock']}")
```

---

## 🛠️ Detailed Method Reference

### `WalaMailClient(api_token, base_url="https://walamail.com")`
Constructs the API client.
- `api_token` (str): Your secret API key.
- `base_url` (str): The root URL of your WalaMail deployment.

---

### `get_balance()`
Returns current user financial state.
*   **Returns**: `{"balance": float, "transactions": [...]}`
*   **Use Case**: Monitoring credit before running large automation batches.

---

### `get_stock()`
Lists all active products and their real-time inventory levels.
*   **Returns**: `List[{"id": int, "name": str, "price": float, "stock": int, ...}]`
*   **Use Case**: Checking if Microsoft/Outlook accounts are available before attempting a purchase.

---

### `purchase(product_id, quantity, format="oauth", delimiter="|", forward_to=None, disable_junk=False)`
Bulk purchase accounts with customizable output format. Calls `POST /api/v1/purchase`.
*   **Arguments**:
    *   `product_id` (int): The numeric ID of the product.
    *   `quantity` (int): Number of accounts to buy.
    *   `format` (str): 
        *   `oauth`: Full credentials including Refresh Token and Client ID (default).
        *   `standard`: Only `email|password`.
    *   `delimiter` (str): Delimiter character. Options: `|`, `:`, `-`.
    *   `forward_to` (str, optional): Enables the **forwarding add-on** — every purchased account is set to auto-forward its inbox to this email address (+$1.00 / 1,000).
    *   `disable_junk` (bool): Enables the **junk-filter-off add-on** — turns off the spam filter on every account (+$0.10 / 1,000).
*   **Returns**: 
    ```json
    {
      "tradeNo": "WM...",
      "orderId": "clx...",
      "productName": "Hotmail.com - Graph API",
      "quantity": 5,
      "totalAmount": 0.05,
      "credentials": [
        "email|pass|token|id",
        "email|pass|token|id"
      ],
      "orders": [ ... raw order objects ... ]
    }
    ```
*   **Note**: Add-ons run asynchronously after delivery. Poll `get_orders()` for their status (`addon_forward_status` / `addon_junk_status`: `pending` → `completed` / `partial` / `failed`). Forwarding requires accounts with a Graph-scoped OAuth token.

---

### `get_orders(page=1, limit=50)`
Lists your order history (summary rows, newest first). Calls `GET /api/v1/orders`.
*   **Arguments**:
    *   `page` (int): 1-based page number.
    *   `limit` (int): Page size (1–100, default 50).
*   **Returns**: `List[{"order_id": str, "product": str, "quantity": int, "total": float, "status": str, "created_at": str, "addon_forward": bool, "addon_forward_status": str|None, "addon_junk": bool, "addon_junk_status": str|None}]`
*   **Use Case**: Checking order status and whether the forwarding / junk add-ons finished processing.

---

### `get_accounts(page=1, limit=50)`
Retrieves your previously purchased accounts (credentials), flattened across orders.
*   **Returns**: `{"accounts": [...], "pagination": {"total", "page", "limit", "totalPages"}}`

---

### `get_account_details(account_id)`
Get technical details for a specific account, including direct instructions for Microsoft Graph API integration.
*   **Returns**: Configuration object for the specific account.

---

### `list_mail_accounts()` *(deprecated)*
**Deprecated** — the `/api/v1/mail` endpoint no longer exists. This now emits a `DeprecationWarning` and returns the accounts list from `get_accounts()`. Use `get_accounts()` instead.

---

## 🧪 Advanced Example: Automated Purchase Flow

```python
from walamail import WalaMailClient

client = WalaMailClient("YOUR_TOKEN")

# Find a specific product (e.g., 'Trusted Outlook')
stock = client.get_stock()
target_product = next((p for p in stock if "Trusted" in p["name"]), None)

if target_product and target_product["stock"] >= 5:
    # Buy 5 accounts in standard format using colon separator
    order = client.purchase(
        product_id=target_product["id"],
        quantity=5,
        format="standard",
        delimiter=":"
    )
    
    print(f"Order {order['tradeNo']} completed!")
    for account_line in order['credentials']:
        email, password = account_line.split(":")
        print(f"Purchased: {email}")
else:
    print("Stock insufficient or product not found.")
```

## ⚠️ Error Handling

The wrapper raises exceptions for API errors (4xx/5xx). It is recommended to wrap calls in try-except blocks.

```python
try:
    client.get_balance()
except Exception as e:
    print(f"Request failed: {e}")
```
