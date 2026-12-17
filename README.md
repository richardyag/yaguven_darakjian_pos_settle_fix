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

## Known issue — DO NOT reinstall without further investigation (2026-12-17)

Installing this module breaks `pos.session.load_data` entirely (not just
Settle Invoices/Due) with:

```
File ".../point_of_sale/models/pos_load_mixin.py", line 54, in _load_pos_data_read
    fields = self._load_pos_data_fields(config)
File ".../point_of_sale/models/pos_config.py", line 307, in _load_pos_data_read
    if not record['use_pricelist']:
KeyError: 'use_pricelist'
```

Confirmed by temporarily logging the output of `super()._load_pos_data_fields(config)`
inside this module's override: it comes back as `[]` on the *second*, nested call that
`pos_load_mixin._load_pos_data_read` makes to `_load_pos_data_fields` (there are at
least two calls in the loading pipeline — one to build the original `search_read`
field list, a separate one here). Why the chain resolves to an empty list specifically
on that second call, with this module in the mix, is not yet understood — root cause
not found, not merely patched around. Uninstalling this module restores `load_data` to
working order immediately; this was verified directly against darakjian-testing (not
assumed).

Until this is understood, do not install in any environment. The crash this module
sets out to fix is real (see the description above), but the known workaround —
registering the payment directly from Accounting instead of using the POS "Settle
Invoices"/"Settle Due" buttons — remains the safe path, same as before this module
existed.
