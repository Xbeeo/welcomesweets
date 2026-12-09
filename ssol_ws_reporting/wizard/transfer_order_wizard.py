
from odoo import api, fields, models, _
from odoo.exceptions import UserError


class TransferOrderReportWizard(models.TransientModel):
    _name = 'transfer.order.report.wizard'
    _description = 'Transfer Order Report Wizard'

    date_from = fields.Date(
        string='Date From',
        required=True,
    )

    date_to = fields.Date(
        string='Date To',
        required=True,
    )

    warehouse_from_id = fields.Many2many(
        'stock.warehouse',
        'transfer_order_warehouse_from_rel',
        'wizard_id',
        'warehouse_id',
        string='Warehouse From',
    )

    warehouse_to_id = fields.Many2many(
        'stock.warehouse',
        'transfer_order_warehouse_to_rel',
        'wizard_id',
        'warehouse_id',
        string='Warehouse To',
    )

    category_id = fields.Many2many(
        'product.category',
        string='Product Categories',
    )

    product_id = fields.Many2many(
        'product.product',
        string='Products',
        domain="[('categ_id', 'in', category_id)] if category_id else []",
    )

    @api.onchange('category_id')
    def _onchange_category_id(self):
        if self.category_id:
            self.product_id = self.product_id.filtered(
                lambda p: p.categ_id in self.category_id
            )

    def action_print_report(self):
        self.ensure_one()

        if self.date_from > self.date_to:
            raise UserError(
                _('Date From cannot be greater than Date To.')
            )

        if self.warehouse_from_id & self.warehouse_to_id:
            raise UserError(
                _('Same warehouse cannot be selected in both fields.')
            )

        if any(not warehouse.lot_stock_id for warehouse in self.warehouse_from_id):
            raise UserError(
                _('Default stock location is not configured for Warehouse From.')
            )

        if any(not warehouse.lot_stock_id for warehouse in self.warehouse_to_id):
            raise UserError(
                _('Default stock location is not configured for Warehouse To.')
            )

        return self.env.ref(
            'ssol_ws_reporting.action_transfer_order_report'
        ).report_action(self)
