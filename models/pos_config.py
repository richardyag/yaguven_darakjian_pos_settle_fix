# -*- coding: utf-8 -*-
from odoo import models


class PosConfig(models.Model):
    _inherit = "pos.config"

    def _load_pos_data_fields(self, config):
        """pos_settle_due (Enterprise) adds settle_invoice_product_id and
        settle_due_product_id to this model but never adds them here, so the
        front-end never receives them even when both are correctly set on
        the config. Without them, this.config.settle_invoice_product_id /
        settle_due_product_id is undefined in the browser, and the "Settle
        Invoices" / "Settle Due" buttons crash reading .sale_line_warn_msg
        off of undefined. Purely additive: appends the two fields if the
        base implementation has not already included them."""
        fields_ = super()._load_pos_data_fields(config)
        for field in ("settle_invoice_product_id", "settle_due_product_id"):
            if field not in fields_:
                fields_ = list(fields_) + [field]
        return fields_
