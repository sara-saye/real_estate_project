from odoo import models, fields, api
from odoo.exceptions import UserError
from datetime import datetime, timedelta

class MaintenanceRequest(models.Model):
    _name = 'maintenance.request'
    _description = 'Property Maintenance Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    
    name = fields.Char(string='Request Referance', required = True)
    property_id = fields.Many2one(related='lease_id.property_id', store=True)
    lease_id = fields.Many2one('real_estate.lease',domain= "[('state','=',['active'])]")
    tenant_id = fields.Many2one(related='lease_id.tenant_id', store=True)
    
    issue_type = fields.Selection([
        ('plumbing', 'Plumbing'),
        ('electrical', 'Electrical'),
        ('air_condition', 'Air Condition'),
        ('appliance', 'Appliance'),
        ('other', 'Other')
    ], required=True)
    description = fields.Text(required=True, tracking=True)
    urgency = fields.Selection([
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('emergency', 'Emergency')
    ], default='medium', required=True)
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('done', 'Completed'),
        ('cancelled', 'Cancelled')
    ], default='draft', tracking=True)
    
    assigned_to = fields.Many2one('res.users', string='Assigned To')
    scheduled_date = fields.Date(string='Scheduled Date')
    completion_date = fields.Date(string='Completion Date')
    actual_cost = fields.Float()
    total_cost = fields.Float(compute='_compute_total_cost', string='Total Cost')
    preferred_date = fields.Date(string='Preferred Maintenance Date')
    tenant_phone = fields.Char(string='Tenant Contact Phone')
    notes = fields.Char(string='Notes')

    is_email_sent = fields.Boolean(string='Is Email Sent', default=False, readonly=True)

    @api.depends('actual_cost')
    def _compute_total_cost(self):
        for rec in self:
            rec.total_cost = rec.actual_cost * 1.3

    # @api.onchange('scheduled_date')
    # def _onchange_scheduled_date(self):
    #     for rec in self:
    #         if rec.scheduled_date <= fields.Date.today():
    #             raise UserError("Choose Date after today")


    # def write(self, vals):
    #     for rec in self:
    #         if fields.Date.to_date(vals['scheduled_date']) <= fields.Date.today():
    #             raise UserError("Choose Date after today")

    #     return super(MaintenanceRequest, self).write(vals)

    @api.model
    def create(self, vals):   
        vals['name'] = self.env['ir.sequence'].next_by_code('real_estate.maintenance_request')
        return super(MaintenanceRequest, self).create(vals)


    def _cron_update_request_state(self):
        requests = self.search([])
        for main in requests:
            if main.scheduled_date:
                if main.scheduled_date <= fields.Date.today():
                    main.state = 'done'
            else:
                main.state = 'assigned'
                main.scheduled_date = fields.Date.today()+timedelta(days=1)


    def _cron_send_maintenance_requests_email(self):
        template_xml_id = 'real_estate.email_template_maintenance_requests'
        if not template_xml_id:
            return

        template = self.env.ref(template_xml_id, raise_if_not_found=False)
        if not template:
            return

        tomorrow = fields.Date.today() + timedelta(days=1)
        requests = self.search([
            ('assigned_to', '!=', False),
            ('is_email_sent', '=', False),
            ('scheduled_date', '=', tomorrow),
        ])
        for request in requests:
            if not request.assigned_to.email:
                request.message_post(body="Could not send email: Assigned user has no email.")
                continue
            template.send_mail(request.id, force_send=True)
            request.is_email_sent = True
            
