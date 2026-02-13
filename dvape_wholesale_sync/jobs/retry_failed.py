import frappe

def retry_recent_failed():
    items = frappe.get_all(
        "Item",
        filters={"wholesale_last_sync_status": "Failed"},
        fields=["name"],
        limit=200
    )

    for it in items:
        frappe.enqueue(
            "dvape_wholesale_sync.jobs.sync_wholesale.sync_item_wholesale_to_woo",
            queue="short",
            item_code=it["name"],
            enqueue_after_commit=True
        )
