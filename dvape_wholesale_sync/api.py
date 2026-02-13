import frappe

@frappe.whitelist()
def sync_item(item_code: str):
    item_code = (item_code or "").strip()
    if not item_code:
        return "Missing item_code"

    frappe.db.set_value("Item", item_code, {
        "wholesale_last_sync_status": "Pending",
        "wholesale_last_sync_message": "Manually queued"
    }, update_modified=False)

    frappe.enqueue(
        "dvape_wholesale_sync.jobs.sync_wholesale.sync_item_wholesale_to_woo",
        queue="short",
        item_code=item_code,
        enqueue_after_commit=True
    )

    return "Wholesale sync queued."
