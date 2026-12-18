from odoo import models, fields, api


class LeasePaymentWizard(models.TransientModel):
    _name = 'lease.payment_wizard'
    _description = 'Lease Payment Wizard'
    _order = 'due_date desc, id desc'
    
    name = fields.Char(string='Lease Reference', required=True, readonly=True, default='New')
    lease_id = fields.Many2one('real_estate.lease', domain= "[('state','=',['active'])]",string='Lease', required=True, ondelete='cascade')
    due_date = fields.Date(string='Due Date', required=True, tracking=True)
    amount = fields.Float(string='Amount Due', required=True, tracking=True)
    payment_date = fields.Date(string='Payment Date', tracking=True)
    payment_method_id = fields.Many2one('payment.methods', string='Payment Methods',)
    notes = fields.Text(string='Notes')

    def action_submit_payment(self):
        self.ensure_one()
            
        lease_payment = self.env['lease.payment'].create({
                'name':self.name,
                'lease_id': self.lease_id.id,
                'due_date': self.due_date,
                'amount': self.amount,
                'payment_date':self.payment_date,
                'payment_method_id': self.payment_method_id.id,
                'notes': self.notes,
        })
    
        return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Payment Submitted',
                    'message': 'Your Payment has been submitted successfully and the manager has been notified.',
                    'type': 'success',
                    'sticky': False,
                    'next': {'type': 'ir.actions.act_window_close'},
                },
            }
            # 4. Opening a Created Record
            #    return {
            #    'type': 'ir.actions.act_window',
            #    'res_model': 'maintenance.request',
            #    'res_id': maintenance_request.id,
            #    'views': [(False, 'form')],
            #    'target': 'current',
            #}



