import frappe

WHOLESALE_PL = "Wholesale"

def after_save_item_price(doc, method=None):
    if (doc.price_list or "").strip() != WHOLESALE_PL:
        return

    item_code = (doc.item_code or "").strip()
    if not item_code:
        return

    frappe.db.set_value("Item", item_code, {
        "wholesale_last_sync_status": "Pending",
        "wholesale_last_synced_rate": doc.price_list_rate or 0,
        "wholesale_last_sync_message": "Queued for sync"
    }, update_modified=False)

    frappe.enqueue(
        "dvape_wholesale_sync.jobs.sync_wholesale.sync_item_wholesale_to_woo",
        queue="short",
        item_code=item_code,
        enqueue_after_commit=True
    )
