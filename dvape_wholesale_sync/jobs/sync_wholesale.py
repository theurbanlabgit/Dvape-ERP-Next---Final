import frappe
import requests

WHOLESALE_PL = "Wholesale"

def _get_woo_server():
    # NOTE: fieldnames may need adjusting to match your WooCommerce Server DocType
    server = frappe.get_all(
        "WooCommerce Server",
        filters={"name": "dvapedistro.co.za"},
        fields=["name", "woocommerce_server_url", "api_consumer_key", "api_consumer_secret"],
        limit=1
    )
    if not server:
        frappe.throw("WooCommerce Server not found: dvapedistro.co.za")
    return server[0]

def _get_wholesale_rate(item_code: str) -> float:
    rate = frappe.db.get_value(
        "Item Price",
        {"item_code": item_code, "price_list": WHOLESALE_PL},
        "price_list_rate"
    )
    return float(rate or 0)

def sync_item_wholesale_to_woo(item_code: str):
    item_code = (item_code or "").strip()
    if not item_code:
        return

    server = _get_woo_server()
    base_url = (server.get("woocommerce_server_url") or "").strip().rstrip("/")
    ck = (server.get("api_consumer_key") or "").strip()
    cs = (server.get("api_consumer_secret") or "").strip()

    if not base_url or not ck or not cs:
        frappe.throw("WooCommerce Server missing URL or API keys.")

    price = _get_wholesale_rate(item_code)

    endpoint = f"{base_url}/wp-json/dvape/v1/wholesale-price"
    params = {"consumer_key": ck, "consumer_secret": cs}
    payload = {"sku": item_code, "price": f"{price:.6f}"}

    try:
        r = requests.post(endpoint, params=params, json=payload, timeout=25)
        if r.status_code >= 400:
            _mark_failed(item_code, f"{r.status_code} {r.text[:250]}")
            return

        data = r.json()
        if not data.get("ok"):
            _mark_failed(item_code, f"Unexpected response: {str(data)[:250]}")
            return

        frappe.db.set_value("Item", item_code, {
            "wholesale_last_sync_status": "Success",
            "wholesale_last_synced_rate": price,
            "wholesale_last_synced_on": frappe.utils.now_datetime(),
            "wholesale_last_sync_message": "Synced to Woo"
        }, update_modified=False)

    except Exception as e:
        _mark_failed(item_code, str(e)[:250])

def _mark_failed(item_code: str, message: str):
    frappe.db.set_value("Item", item_code, {
        "wholesale_last_sync_status": "Failed",
        "wholesale_last_synced_on": frappe.utils.now_datetime(),
        "wholesale_last_sync_message": message
    }, update_modified=False)
