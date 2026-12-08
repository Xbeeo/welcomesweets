# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import datetime, timedelta, date
from odoo.tools import DEFAULT_SERVER_DATE_FORMAT
import io
import logging

_logger = logging.getLogger(__name__)
try:
    import xlsxwriter
except ImportError:
    _logger.debug('Cannot `import xlsxwriter`.')
try:
    import base64
except ImportError:
    _logger.debug('Cannot `import base64`.')



class PosAnalyticReport(models.TransientModel):
    _name = "pos.analytic.report"
    _description = "Pos Order Report"


    date_from = fields.Datetime(string="Date From", default=date.today())
    date_to = fields.Datetime(string="Date To", default=date.today())
    product_ids = fields.Many2many("product.product", string="Product")
    account_analytic_id = fields.Many2one('account.analytic.account', string='Department')
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company.id)
    generate_xls_file = fields.Binary("Generated file",
                                      help="Technical field used to temporarily hold the generated XLS file before its downloaded.")

    def print_excel_report(self):
        self.ensure_one()
        if self.date_from > self.date_to:
            raise ValidationError('Date From cannot be greater than Date To.')

        self.ensure_one()
        file_data = io.BytesIO()
        workbook = xlsxwriter.Workbook(file_data)
        sheet = workbook.add_worksheet("POS Profit & Loss Report")

        # Set column widths
        sheet.set_column('A:A', 22)  # Name
        sheet.set_column('B:B', 15)  # Qty Produced
        sheet.set_column('C:C', 15)  # Production Cost
        sheet.set_column('D:D', 15)  # Qty Sold
        sheet.set_column('E:E', 15)  # Qty Sold/Cost
        sheet.set_column('F:F', 15)  # Sale Amount
        sheet.set_column('G:G', 15)  # Discount
        sheet.set_column('H:H', 15)  # Tax
        sheet.set_column('I:I', 15)  # Margin


        # Formatting
        date_format = workbook.add_format({'num_format': 'mm-dd-yyyy', "align": "center"})
        body_data_left = workbook.add_format({'font_size': 11, "bold": False, "align": "left"})
        body_data_center = workbook.add_format({'font_size': 11, "bold": False, "align": "center"})
        header_line_left = workbook.add_format({'font_size': 11, "bold": True, "align": "left"})
        header_line_center = workbook.add_format({'font_size': 11, "bold": True, "align": "center"})
        header_format = workbook.add_format({'font_size': 13, "bold": True, 'bg_color': '#ffc404', "align": "center"})
        total_format = workbook.add_format({'bold': True, 'font_size': 11, 'align': 'center', 'bg_color': '#D9D9D9'})
        total_left_format = workbook.add_format({'bold': True, 'font_size': 11, 'align': 'left', 'bg_color': '#D9D9D9'})

        local_date_from = fields.Datetime.context_timestamp(self, self.date_from)
        local_date_to = fields.Datetime.context_timestamp(self, self.date_to)
        # Report Header
        if self.account_analytic_id:
            date_merge_department = 'Pos Profit & Loss Report' + ' ' 'for' + ' ' + '"' + str(self.account_analytic_id.name) + '"'  + ' ' + 'From' + ' ' + str(self.date_from) + ' ' + 'to' + ' ' + str(self.date_to)
            sheet.merge_range('A1:I1', date_merge_department, header_format)
        else:
            date_merge = f'Pos Profit & Loss Report from {local_date_from.strftime("%Y-%m-%d %H:%M:%S")} to {local_date_to.strftime("%Y-%m-%d %H:%M:%S")}'
            sheet.merge_range('A1:I1', date_merge, header_format)



        # Table Headers
        row = 2
        headers = ["Name", "Qty Produced", "Production Cost", "Qty Sold", "Qty Sold/Cost", "Sale Amount", "Discount",  "Tax", "Margin"]

        col_no = 1
        for col, header in enumerate(headers):
            if col_no == 1:
                sheet.write(row, col, header, header_line_left)
            else:
                sheet.write(row, col, header, header_line_center)
            col_no += 1

        # Domain Apply
        domain = [('create_date', '>=', self.date_from), ('create_date', '<=', self.date_to)]
        if self.product_ids:
            domain.append(('product_id', 'in', self.product_ids.ids))

        if self.account_analytic_id:
            domain.append(('product_id.account_analytic_id', '=', self.account_analytic_id.id))

        # Validation if there's no any selected product has selected department
        if self.product_ids and self.account_analytic_id:
            # Check if at least one product has the selected analytic account
            matching_products = self.product_ids.filtered(
                lambda p: p.account_analytic_id.id == self.account_analytic_id.id
            )
            if not matching_products:
                raise ValidationError("Your Selected Product not Available in this Department!")

        # Search Orders
        orders = self.env['pos.order.line'].search(domain)

        # Assign variables
        row += 1
        total_qty_produced = total_production_cost = total_qty_sold  = total_qty_sold_cost = total_sale_amount = total_discount = total_tax = total_margin = 0

        products = []  # List for stoping duplicate product iteration
        for order in orders:
            if order.product_id.id not in products:
                sheet.write(row, 0, order.product_id.name or "N/A", body_data_left)

                # FOR NASHTA POINT PRODUCED QUANTITY WILL BE FETCH FROM MRP DONE ORDER
                if self.company_id.name == 'Welcome Nashta Point':
                    mrp_orders = self.env['mrp.production'].search([
                        ('create_date', '>=', self.date_from),
                        ('create_date', '<=', self.date_to),
                        ('product_id', '=', order.product_id.id),
                        ('state', '=', 'done'),
                    ])

                    print('mrp_orders..', mrp_orders)

                    sum_production_qty = sum(order.actual_production for order in mrp_orders)
                    sheet.write(row, 1, sum_production_qty or 0, body_data_center)
                    total_qty_produced += sum_production_qty

                    sum_production_cost = order.product_id.standard_price * sum_production_qty
                    sheet.write(row, 2, sum_production_cost or 0, body_data_center)
                    total_production_cost += sum_production_cost

                else:
                    # COST PART Welcome Sweets & Bakers Company
                    move_lines = self.env['stock.move.line'].search([
                        ('create_date', '>=', self.date_from),
                        ('create_date', '<=', self.date_to),
                        ('product_id', '=', order.product_id.id),
                        ('location_usage', '=', 'production'),
                    ])

                    sum_production_qty = sum(move_line.quantity for move_line in move_lines)
                    sheet.write(row, 1, sum_production_qty or 0, body_data_center)
                    total_qty_produced += sum_production_qty

                    sum_production_cost = order.product_id.standard_price * sum_production_qty
                    sheet.write(row, 2, sum_production_cost or 0, body_data_center)
                    total_production_cost += sum_production_cost


                # SALE PART
                sale_line = self.env['pos.order.line'].search([
                    ('create_date', '>=', self.date_from),
                    ('create_date', '<=', self.date_to),
                    ('product_id', '=', order.product_id.id),
                ])

                # FOR NASHATA POINT PRODUCED QUANTITY WILL BE
                # SOLD QUANTITY # AND PRODUCTION COST WILL BE SOLD COST
                if self.company_id.name == 'Welcome Nashta Point':
                    sum_sold_qty = sum_production_qty
                    sheet.write(row, 3, sum_sold_qty or 0, body_data_center)
                    total_qty_sold += sum_sold_qty
                    if not order.product_id.route_ids.filtered(lambda r: r.name == 'Manufacture'):
                        sum_sold_qty_cost = order.product_id.standard_price * sum_sold_qty
                        sheet.write(row, 4, sum_sold_qty_cost or 0, body_data_center)
                        total_qty_sold_cost += sum_sold_qty_cost
                    else:
                        sum_sold_qty_cost = sum_production_cost
                        sheet.write(row, 4, sum_sold_qty_cost or 0, body_data_center)
                        total_qty_sold_cost += sum_sold_qty_cost

                else:
                    sum_sold_qty = sum(line.qty for line in sale_line)
                    sheet.write(row, 3, sum_sold_qty or 0, body_data_center)
                    total_qty_sold += sum_sold_qty

                    if not order.product_id.route_ids.filtered(lambda r: r.name == 'Manufacture'):
                        sum_sold_qty_cost = order.product_id.standard_price * sum_sold_qty
                        sheet.write(row, 4, sum_sold_qty_cost or 0, body_data_center)
                        total_qty_sold_cost += sum_sold_qty_cost
                    else:
                        sum_sold_qty_cost = sum(line.total_cost for line in sale_line)
                        sheet.write(row, 4, sum_sold_qty_cost or 0, body_data_center)
                        total_qty_sold_cost += sum_sold_qty_cost


                sum_sold_qty_sale = sum(line.price_subtotal_incl for line in sale_line)
                sheet.write(row, 5, sum_sold_qty_sale or 0, body_data_center)
                total_sale_amount += sum_sold_qty_sale

                sum_sold_qty_discount = sum((line.price_unit * line.qty) - line.price_subtotal for line in sale_line)
                sheet.write(row, 6, sum_sold_qty_discount or 0, body_data_center)
                total_discount += sum_sold_qty_discount

                sum_sold_qty_tax = sum(line.price_subtotal_incl - line.price_subtotal for line in sale_line)
                sheet.write(row, 7, sum_sold_qty_tax or 0, body_data_center)
                total_tax += sum_sold_qty_tax

                # sum_sold_qty_margin = sum(line.price_subtotal_incl - (line.) for line in sale_line)
                sum_sold_qty_margin = sum_sold_qty_sale - (sum_sold_qty_cost + sum_sold_qty_discount + sum_sold_qty_tax)
                sheet.write(row, 8, sum_sold_qty_margin or 0, body_data_center)
                total_margin += sum_sold_qty_margin

                row += 1
                products.append(order.product_id.id)


        # Totals Part
        sheet.write(row, 0, "Total", total_left_format)  # "Total"
        sheet.write(row, 1, total_qty_produced or 0, total_format)  # Total Qty Produced
        sheet.write(row, 2, total_production_cost or 0, total_format)  # Total Production Cost
        sheet.write(row, 3, total_qty_sold or 0, total_format)  # Total Qty Sold
        sheet.write(row, 4, total_qty_sold_cost or 0, total_format)  # Total Qty Sold/Cost
        sheet.write(row, 5, total_sale_amount or 0, total_format)  # Total Sale Amount
        sheet.write(row, 6, total_discount or 0, total_format)  # Total Discount
        sheet.write(row, 7, total_tax or 0, total_format)  # Total Tax
        sheet.write(row, 8, round(total_margin, 4), total_format)  # Total Margin


        workbook.close()
        file_data.seek(0)
        self.generate_xls_file = base64.b64encode(file_data.read())
        file_url = "/web/content?model={}&id={}&field=generate_xls_file&filename=Pos_Profit_&_Loss_Report.xlsx&download=true".format(
            self._name, self.id)
        return {
            "type": "ir.actions.act_url",
            "url": file_url,
            "target": "self",
            "context": dict(self.env.context, close_dialog=True),
        }