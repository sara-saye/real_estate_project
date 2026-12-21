# -*- coding: utf-8 -*-
{
    'name': "real_estate",

    'summary': "Short (1 phrase/line) summary of the module's purpose",

    'description': """
Long description of module's purpose
    """,

    'author': "My Company",
    'website': "https://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'crm', 'mail', 'website', 'portal','base_automation'],

    # always loaded
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'data/data.xml',
        'data/email_templete_data.xml',
        'data/lease_automation.xml',
        'data/maintenance_automation.xml',
        'views/views.xml',
        'views/templates.xml',
        'wizard/mentenance_wizard.xml',
        'wizard/payment_wizard.xml',
        'wizard/bulk_assign_wizard.xml',
        'wizard/bulk_status_wizard.xml',
        'report/property_report_templete.xml',
        'report/property_report_action.xml',
        'report/tenant_report_action.xml',
        'report/tenant_report_templete.xml',
        'report/lease_report_action.xml',
        'report/lease_report_templete.xml',
        'views/property_views.xml',
        'views/portal_templates.xml',
        'views/payment_portal_templates.xml',
        'views/maintenance_portal_templates.xml',
        'views/tenant_views.xml',
        'views/lease_views.xml',
        'views/paymentmethods.xml',
        'views/payments.xml',
        'views/maintance.xml',
        'views/property_templates.xml',
        'views/tenant_templates.xml',
        'data/website_menu_data.xml',
        'views/menu.xml',
        'views/crm_custum.xml',
        'views/contacts.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
    'external_dependencies': {
        'python': ['xlsxwriter'],  # or 'openpyxl'
    }, 
}

