from odoo import models, fields, api

class LeaseBulkChangeStatusWizard(models.TransientModel):
    _name = 'lease.bulk.change.status.wizard'
    _description = 'Bulk Change Lease Status'

    lease_ids = fields.Many2many('real_estate.lease', string='Leases')
    new_status = fields.Selection([
       ('draft', 'Draft'),
               ('active', 'Active'),
               ('at_risk', 'At Risk'),
               ('expired', 'Expired'),
               ('cancelled', 'Cancelled'),
    ], string='New Status', required=True)
    scheduled_date = fields.Date()
    
    def action_assign(self):
        self.ensure_one()
        if not self.lease_ids:
            return {'type': 'ir.actions.act_window_close'}

        self.lease_ids.write({
            'state': self.new_status
            
        })

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Assignments Complete',
                'message': f'Status updated for {len(self.lease_ids)} leases as {self.new_status}.',
                'type': 'success',
                'next': {'type': 'ir.actions.act_window_close'},
            }
        }
