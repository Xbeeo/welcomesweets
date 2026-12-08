from odoo import models, fields, api

class PerformanceReport(models.TransientModel):
    _name = "performance.report"
    _description = "Performance Report Wizard"

    employee_id = fields.Many2one(comodel_name="hr.employee", string="Employee Name", required=False, )
    department_id = fields.Many2one("hr.department", string="Department", related='employee_id.department_id', )
    date_from = fields.Date(string="Date From", required=True, )
    date_to = fields.Date(string="Date To", required=True, )



    def print_performance_report(self):
        return self.env.ref('ssol_ws_reporting.action_performance_analysis_template').report_action(self)
