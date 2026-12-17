# -*- coding: utf-8 -*-
{
    "name": "Darakjian — POS Settle Invoices/Due fix",
    "summary": "Fixes the native 'Settle Invoices' / 'Settle Due' crash in the POS front-end.",
    "description": """
Odoo's own pos_settle_due (Enterprise) adds settle_invoice_product_id and
settle_due_product_id to pos.config, but never adds them to the list of
pos.config fields sent to the POS front-end (_load_pos_data_fields). The
fields are correctly configured in the backend, but the browser never
receives them, so this.config.settle_invoice_product_id (or
settle_due_product_id) is undefined when the "Settle Invoices" / "Settle
Due" button runs — crashing with:

    TypeError: Cannot read properties of undefined (reading
    'sale_line_warn_msg')
        at addLineToCurrentOrder
        at onClickSettleInvoices

Confirmed live (2026-12-17): both products exist and are correctly set on
pos.config ("Settle Invoice" id 5, "Settle Due" id 3), so this is purely a
missing-field-in-the-loader bug, not a data problem. Checked
yaguven_darakjian_pos_nav first — it overrides _load_pos_data_fields on
several other models (product.template, product.product, stock.location,
stock.lot, stock.quant) but never touches pos.config, so it is not the
cause.

Fix: a single, additive override of pos.config._load_pos_data_fields that
appends both fields if missing. Deliberately kept as its own module,
separate from pos_nav — if/when Odoo ships an upstream fix, this can be
uninstalled on its own without touching anything else.
""",
    "author": "Yagüven C.G.",
    "website": "https://github.com/Darakjian/yaguven_darakjian_pos_settle_fix",
    "category": "Point of Sale",
    "version": "19.0.1.0.0",
    "license": "LGPL-3",
    "depends": ["point_of_sale", "pos_settle_due"],
    "data": [],
    "installable": True,
    "application": False,
    "auto_install": False,
}
