# -*- coding: utf-8 -*-
from odoo import api, models
from datetime import datetime, timedelta

class TenantReport(models.AbstractModel):
    _name = 'report.real_estate.report_tenant'
    _description = 'Tenant Report'

    @api.model
    def _get_report_values(self, docids, data=None):
        """
        Override to add custom data to report context
        """
        tenant = self.env['real_estate.tenant'].browse(docids)
        
        return {
            'doc_ids': docids,
            'doc_model': 'real_estate.tenant',
            'docs': tenant,
            'report_date': datetime.now(),
        }