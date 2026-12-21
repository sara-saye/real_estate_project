# -*- coding: utf-8 -*-
from odoo import api, models
from datetime import datetime, timedelta

class LeaseReport(models.AbstractModel):
    _name = 'report.real_estate.report_lease_summary'
    _description = 'Lease Report'

    @api.model
    def _get_report_values(self, docids, data=None):
        """
        Override to add custom data to report context
        """
        lease = self.env['real_estate.lease'].browse(docids)

        return {
            'doc_ids': docids,
            'doc_model': 'real_estate.lease',
            'docs': lease,
            'report_date': datetime.now(),
        }