
from odoo import api, models, fields, _
from odoo.exceptions import UserError
from datetime import timedelta


class TransferOrderReport(models.AbstractModel):
    _name = 'report.ssol_ws_reporting.report_transfer_order_document'
    _description = 'Transfer Order PDF Report'

    @api.model
    def _get_report_values(self, docids, data=None):

        wizard = self.env[
            'transfer.order.report.wizard'
        ].browse(docids).exists()

        if not wizard:
            raise UserError(_('Report wizard not found.'))

        wizard = wizard[0]

        date_from = fields.Datetime.to_datetime(
            wizard.date_from
        )

        date_to = fields.Datetime.to_datetime(
            wizard.date_to + timedelta(days=1)
        )

        # Get selected warehouse stock locations
        from_locations = wizard.warehouse_from_id.mapped(
            'lot_stock_id'
        )

        to_locations = wizard.warehouse_to_id.mapped(
            'lot_stock_id'
        )

        if not from_locations or not to_locations:
            raise UserError(
                _('Please select Warehouse From and Warehouse To.')
            )

        if any(not warehouse.lot_stock_id for warehouse in wizard.warehouse_from_id):
            raise UserError(
                _('Default stock location is not configured for Warehouse From.')
            )

        if any(not warehouse.lot_stock_id for warehouse in wizard.warehouse_to_id):
            raise UserError(
                _('Default stock location is not configured for Warehouse To.')
            )

        domain = [
            ('state', '=', 'done'),
            ('date', '>=', date_from),
            ('date', '<', date_to),

            # Multiple Source Warehouses
            (
                'location_id',
                'child_of',
                from_locations.ids
            ),

            # Multiple Destination Warehouses
            (
                'location_dest_id',
                'child_of',
                to_locations.ids
            ),
        ]

        # Category Filter
        if wizard.category_id:
            domain.append((
                'product_id.categ_id',
                'in',
                wizard.category_id.ids
            ))

        # Product Filter
        if wizard.product_id:
            domain.append((
                'product_id',
                'in',
                wizard.product_id.ids
            ))

        move_lines = self.env['stock.move.line'].search(
            domain,
            order='date asc, id asc'
        )

        # Group move lines by stock move

        # Group move lines by Product + From Warehouse + To Warehouse
        move_data = {}

        for line in move_lines:

            move = line.move_id

            if not move:
                continue

            # Identify source and destination warehouses
            from_warehouse = self.env['stock.warehouse'].search([
                ('lot_stock_id', 'parent_of', line.location_id.id)
            ], limit=1)

            to_warehouse = self.env['stock.warehouse'].search([
                ('lot_stock_id', 'parent_of', line.location_dest_id.id)
            ], limit=1)

            # Grouping key
            key = (
                move.product_id.id,
                from_warehouse.id,
                to_warehouse.id,
                move.product_uom.id,
            )

            if key not in move_data:
                move_data[key] = {
                    'product': move.product_id.display_name,
                    'order_qty': 0.0,
                    'delivered_qty': 0.0,
                    'uom': move.product_uom.name,
                    'price': move.product_id.standard_price,
                }

            # Sum order quantity
            move_data[key]['order_qty'] += move.product_uom_qty

            # Convert delivered quantity into move UOM
            delivered_qty = line.quantity

            if line.product_uom_id and move.product_uom:
                delivered_qty = line.product_uom_id._compute_quantity(
                    line.quantity,
                    move.product_uom,
                )

            move_data[key]['delivered_qty'] += delivered_qty

        report_lines = []

        total_order_qty = 0.0
        total_delivered_qty = 0.0
        total_amount = 0.0

        for index, values in enumerate(move_data.values(), start=1):

            amount = values['delivered_qty'] * values['price']

            report_lines.append({
                'sr': index,
                'product': values['product'],
                'order_qty': values['order_qty'],
                'delivered_qty': values['delivered_qty'],
                'uom': values['uom'],
                'price': values['price'],
                'amount': amount,
            })

            total_order_qty += values['order_qty']
            total_delivered_qty += values['delivered_qty']
            total_amount += amount


        report_lines = []

        total_order_qty = 0.0
        total_delivered_qty = 0.0
        total_amount = 0.0

        for index, values in enumerate(
            move_data.values(), start=1
        ):

            amount = (
                values['delivered_qty'] * values['price']
            )

            report_lines.append({
                'sr': index,
                'product': values['product'],
                'order_qty': values['order_qty'],
                'delivered_qty': values['delivered_qty'],
                'uom': values['uom'],
                'price': values['price'],
                'amount': amount,
            })

            total_order_qty += values['order_qty']
            total_delivered_qty += values['delivered_qty']
            total_amount += amount

        print_datetime = fields.Datetime.context_timestamp(
            self.env.user,
            fields.Datetime.now()
        )

        def format_number(value):
            return '{:,.2f}'.format(value or 0.0)

        return {
            'doc_ids': wizard.ids,
            'doc_model': 'transfer.order.report.wizard',
            'docs': wizard,
            'lines': report_lines,
            'total_order_qty': total_order_qty,
            'total_delivered_qty': total_delivered_qty,
            'total_amount': total_amount,
            'printed_by': self.env.user.name,
            'print_datetime': print_datetime.strftime(
                '%d-%m-%Y %I:%M %p'
            ),
            'format_number': format_number,
        }
