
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

    warehouse_from_id = fields.Many2one(
        'stock.warehouse',
        string='Warehouse From',
        required=True,
    )

    warehouse_to_id = fields.Many2one(
        'stock.warehouse',
        string='Warehouse To',
        required=True,
    )

    def action_print_report(self):
        self.ensure_one()

        if self.date_from > self.date_to:
            raise UserError(
                _('Date From cannot be greater than Date To.')
            )

        if self.warehouse_from_id == self.warehouse_to_id:
            raise UserError(
                _('Warehouse From and Warehouse To must be different.')
            )

        if not self.warehouse_from_id.lot_stock_id:
            raise UserError(
                _('Default stock location is not configured for Warehouse From.')
            )

        if not self.warehouse_to_id.lot_stock_id:
            raise UserError(
                _('Default stock location is not configured for Warehouse To.')
            )

        return self.env.ref(
            'ssol_ws_reporting.action_transfer_order_report'
        ).report_action(self)
