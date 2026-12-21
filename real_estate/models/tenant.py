from odoo import models, fields, api
from odoo.exceptions import UserError

class Tenant(models.Model):
    _name = 'real_estate.tenant'
    _description = 'Real Estate Tenant'
    _order = 'name asc'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    
    # === CORE FIELDS ===
    name = fields.Char(string='Tenant Name', required=True, index=True)
    email = fields.Char(string='Email', index=True)
    phone = fields.Char(string='Phone Number')
    mobile = fields.Char(string='Mobile Number')
    city = fields.Char(string='City')
    date_joined = fields.Date(string='Date Joined', default=fields.Date.today, readonly=True)
    date_of_birth = fields.Date(string='Date of Birth',tracking=True, required=True)
    notes = fields.Text(string='Notes')
    active = fields.Boolean(string='Active', default=True)
    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type', required=True)

    tenant_age = fields.Integer(string='Tenant Age', compute='_compute_tenant_age', store=True)
    lease_ids = fields.One2many('real_estate.lease', 'tenant_id', string='Leases')    
    preferred_payment_method_id = fields.Many2one('payment.methods', string='Payment Methods',required="True")
    
    
    def action_print_tenant_summary(self):
        self.ensure_one()
        return self.env.ref('real_estate.action_report_tenant_summary').report_action(self)
    
    #New Task   
    leases_count = fields.Integer(string='Lease Count', compute= '_compute_lease_count')
    paid_amount = fields.Float(
        string="Paid Amount",
        compute='_compute_paid_amount'
    )
    user_id = fields.Many2one('res.users', string='Related User', index=True)
    
    _sql_constraints = [
        ('email_unique', 'UNIQUE(email)', 'Email must be unique! This email is already registered.'),
    ]



    @api.depends('lease_ids.state', 'lease_ids.monthly_rent')
    def _compute_paid_amount(self):
        for record in self:
            # This filters and sums - reads related records
            active_leases = record.lease_ids.filtered(
                lambda l: l.state != 'expired' and l.state != 'cancelled'
            )
            record.paid_amount = sum(active_leases.mapped('monthly_rent'))


    @api.onchange('property_type')
    def _onchange_property_type(self):
        self.notes = f"Property type changed to {self.property_type}."


    def show_name(self):

        if not self.env.user.has_group('real_estate.group_tenant_manager'):
            raise UserError("Only Tenant Managers can get tenant information.")
        for record in self:
            if record.active:
                record.write({'notes': 'Tenant is active.'})
            else:
                record.write({'notes': record.name})





    @api.model
    def create(self, vals):
        """Override create to generate Tenant reference"""
        # vals['tenant_age'] = self.calculate_age()
        if not vals.get('email'):
            raise UserError("Email must be provided")
        return super(Tenant, self).create(vals)

    # def write(self, vals):
    #     """Override write to update tenant_age if date_of_birth is changed"""
    #     vals['tenant_age'] = self.calculate_age()
    #     return super(Tenant, self).write(vals)

    def copy(self, default=None):
        default = dict(default or {})
        default.update({
            'name': self.name + ' (Copy)',
        })
        if self.property_type == 'villa':
            raise UserError("Cannot duplicate a tenant with property type 'villa'.")
        else:
            default.update({
                'notes': 'Not villa',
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
            'domain': [('tenant_id', '=', self.id)],
            'context': {'default_tenant_id': self.id},
        }

    @api.depends('date_of_birth')
    def _compute_tenant_age(self):
        for record in self:
            if record.date_of_birth:
                today = fields.Date.today()
                age = today.year - record.date_of_birth.year - ((today.month, today.day) < (record.date_of_birth.month, record.date_of_birth.day))
                if age < 20:
                    raise UserError("Tenant must be at least 20 years old.")
                record.tenant_age = age
            else:
                record.tenant_age = 0
            

    @api.constrains('phone', 'mobile')
    def _check_phone_mobile(self):
        for record in self:
            if record.phone == record.mobile:
                raise UserError("Phone and mobile numbers must be different.")