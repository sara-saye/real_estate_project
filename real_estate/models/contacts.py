from odoo import models, fields


class Contact(models.Model):
    _inherit = 'res.partner'

    is_tenant = fields.Boolean(string='Is Tenant', default=False)

    def toggle_active(self):
        res = super().toggle_active()
        for rec in self:
            rec.message_post(body="Active status changed")
        return res