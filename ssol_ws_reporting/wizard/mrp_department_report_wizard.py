from odoo import models, fields, api

class DepartmentReport(models.TransientModel):
    _name = "department.report"
    _description = "Department Report Wizard"

    account_analytic_id = fields.Many2one('department.department', string='Department')
    date_from = fields.Date(string="Date From", required=True, )
    date_to = fields.Date(string="Date To", required=True, )
    report_type = fields.Selection(string="Report Type", selection=[('summary', 'Summary'), ('detail', 'Detail'), ], required=True, )


    def print_department_report(self):
        report_action = 'ssol_ws_reporting.action_department_detail_template' if self.report_type == 'detail' else 'ssol_ws_reporting.action_department_report_summary'
        return self.env.ref(report_action).report_action(self)

