from odoo import models, fields, api
from odoo.exceptions import UserError

class LeasePayment(models.Model):
    _name = 'lease.payment'
    _description = 'Lease Payment'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'due_date desc, id desc'
    
    name = fields.Char(string='Lease Reference' , required= True)
    lease_id = fields.Many2one('real_estate.lease', domain= "[('state','=',['active'])]",string='Lease', required=True, ondelete='cascade')
    due_date = fields.Date(string='Due Date', required=True, tracking=True)
    amount = fields.Float(string='Amount Due', required=True, tracking=True)
    payment_date = fields.Date(string='Payment Date', tracking=True)
    payment_method_id = fields.Many2one('payment.methods', string='Payment Methods',)
    notes = fields.Text(string='Notes')

    @api.constrains('lease_id.tenant_id.preferred_payment_method_id', 'payment_method_id')
    def _check_payment_method(self):
        for record in self:
            preferred_method = record.lease_id.tenant_id.preferred_payment_method_id
            if preferred_method and record.payment_method_id.id != preferred_method.id:
                raise UserError(f"The payment method must match the tenant's named {record.lease_id.tenant_id.name} preferred payment method: {preferred_method.name}")


    @api.model
    def create(self, vals):   
        vals['name'] = self.env['ir.sequence'].next_by_code('real_estate.lease_payment')
        return super(LeasePayment, self).create(vals)