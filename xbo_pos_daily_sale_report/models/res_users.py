# -*- coding: utf-8 -*-

from odoo import models



class ResUsers(models.Model):
    _inherit = "res.users"

    def has_daily_sale_report_group(self):
        self.ensure_one()
        return self.has_group(
            "xbo_pos_daily_sale_report.group_pos_daily_sale_report_button_hide"
        )