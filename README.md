# Darakjian — POS Settle Invoices/Due fix

Fixes a native Odoo Enterprise bug: the "Settle Invoices" and "Settle Due"
buttons in the POS crash with

```
TypeError: Cannot read properties of undefined (reading 'sale_line_warn_msg')
    at addLineToCurrentOrder
    at onClickSettleInvoices
```

## Root cause

`pos_settle_due` (Odoo Enterprise) adds `settle_invoice_product_id` and
`settle_due_product_id` to `pos.config`, and its front-end code reads them
from `this.config.*` when you click either button. But it never adds those
two fields to `pos.config._load_pos_data_fields`, which is what controls
which `pos.config` fields actually get sent to the browser when a POS
session opens.

Confirmed live on 2026-12-17: both products are correctly configured on
`pos.config` ("Settle Invoice" id 5, "Settle Due" id 3). The data is fine —
the browser just never receives it, so `this.config.settle_invoice_product_id`
is `undefined` and the crash follows immediately.

Also confirmed: `yaguven_darakjian_pos_nav` (our other POS customization)
overrides `_load_pos_data_fields` on several models (`product.template`,
`product.product`, `stock.location`, `stock.lot`, `stock.quant`) but never
on `pos.config` — so it is not the cause, and does not need to change.

## Fix

One additive override, `models/pos_config.py`:

```python
def _load_pos_data_fields(self, config):
    fields_ = super()._load_pos_data_fields(config)
    for field in ("settle_invoice_product_id", "settle_due_product_id"):
        if field not in fields_:
            fields_ = list(fields_) + [field]
    return fields_
```

Kept as its own standalone module, not folded into `pos_nav`: if Odoo ever
ships an upstream fix for this in `pos_settle_due`, this module can be
uninstalled on its own without touching anything else.
