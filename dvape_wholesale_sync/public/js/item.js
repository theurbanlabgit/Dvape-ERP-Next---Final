frappe.ui.form.on("Item", {
  refresh(frm) {
    frm.add_custom_button("Sync Wholesale to Woo", () => {
      frappe.call({
        method: "dvape_wholesale_sync.api.sync_item",
        args: { item_code: frm.doc.name },
        callback: (r) => {
          frappe.msgprint(r.message || "Queued for sync.");
          frm.reload_doc();
        }
      });
    });
  }
});
