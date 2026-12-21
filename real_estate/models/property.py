from datetime import timedelta

from odoo import models, fields, api
from odoo.exceptions import UserError

class Property(models.Model):
    _name = 'real_estate.property'
    _description = 'Real Estate Property'

    name = fields.Char(string='Property Name', required=True, index=True)
    description = fields.Text(string='Description')
    price = fields.Float(string='Monthly Rent', required=True)    
    bedrooms = fields.Integer(string='Bedrooms', required=True)
    available = fields.Boolean(string='Available', default=True, index=True) 
    square_feet = fields.Float(string='Square Feet', digits=(10, 2))
    agent_id = fields.Many2one('res.users', string='Agent')
    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type', required=True)

    image_1920 = fields.Image(string="Property Image", max_width=1920, max_height=1920)
    bathrooms = fields.Integer(string='Bathrooms')
    created_date = fields.Date(string='Created Date', default=fields.Date.today, readonly=True)
    available_from = fields.Date(string='Available From')
    deposit_required = fields.Float(string='Security Deposit')
    lease_ids = fields.One2many('real_estate.lease', 'property_id', string='Leases') 
    #New Task   
    leases_count = fields.Integer(string='Lease Count', compute= '_compute_lease_count')
    monthly_revenue = fields.Float(
        string="Monthly Revenue",
        compute='_compute_monthly_revenue'
    )
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)
    def action_print_property_summary(self):
        self.ensure_one()
        return self.env.ref('real_estate.action_report_property_summary').report_action(self)
    @api.depends('lease_ids.state', 'lease_ids.monthly_rent')
    def _compute_monthly_revenue(self):
        for record in self:
            # This filters and sums - reads related records
            active_leases = record.lease_ids.filtered(
                lambda l: l.state != 'expired' and l.state != 'cancelled'
            )
            record.monthly_revenue = sum(active_leases.mapped('monthly_rent'))
             
    def mark_as_available(self):
        """Mark property as available"""
        if not self.env.user.has_group('real_estate.group_property_manager'):
            raise UserError("Only Property Managers can mark properties as available.")
        for record in self:
            record.write({'available': True})
            
    def mark_as_unavailable(self):
        """Mark property as unavailable"""
        for record in self:
            record.write({'available': False, 'description': record.name})


    def get_available_properties(self):
        available_properties =  self.search([('available', '=', True)])  
        for record in self:    
            record.write({'description': available_properties.mapped('name')})

    def copy(self, default=None):
        default = dict(default or {})
        default.update({
            'price': 0.0,
        })
        return super().copy(default)

    #New Task
    def _compute_lease_count(self):
        for rec in self:
            rec.leases_count = len(rec.lease_ids)

    def action_view_leases(self):
            self.ensure_one()
            return {
                'name': 'Leases',
                'type': 'ir.actions.act_window',
                'res_model': 'real_estate.lease',
                'view_mode': 'tree,form',
                'domain': [('property_id', '=', self.id)],
                'context': {'default_property_id': self.id},
            }

    def _cron_update_property_price(self):
        properties = self.search([])
        for property in properties:
            property.write({'price' : property.price * 1.1 }) 


    @api.constrains('price')
    def _check_price(self):
        for record in self:
            if record.price <= 0:
                raise UserError("Price cannot be zero or negative.")

    @api.constrains('bedrooms')
    def _check_bedrooms(self):
        for record in self:
            if record.bedrooms < 5:
                raise UserError("Number of bedrooms cannot be less than 5.")


    @api.constrains('available_from')
    def _check_available_from(self):
        for record in self:
            if record.available_from and record.available_from < fields.Date.today():
                raise UserError("Available From date cannot be in the past.")


    