app_name = "dvape_wholesale_sync"
app_title = "DVape Wholesale Sync"
app_publisher = "DVape"
app_description = "Auto-sync ERPNext Wholesale price list to Woo Wholesale Suite meta"
app_email = "dev@dvape.com"
app_license = "MIT"

doc_events = {
    "Item Price": {
        "after_insert": "dvape_wholesale_sync.events.item_price.after_save_item_price",
        "on_update": "dvape_wholesale_sync.events.item_price.after_save_item_price",
    }
}

doctype_js = {
    "Item": "public/js/item.js"
}

scheduler_events = {
    "hourly": [
        "dvape_wholesale_sync.jobs.retry_failed.retry_recent_failed"
    ]
}
