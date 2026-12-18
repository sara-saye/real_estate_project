from odoo import http
from odoo.http import request
from werkzeug.urls import url_quote
from odoo.addons.portal.controllers.portal import CustomerPortal


class TenantController(http.Controller):

    @http.route('/tenants/search', type='http', auth='public', website=True)
    def search_tenants(self):
        tenants = request.env['real_estate.tenant'].sudo().search([], limit=20)

        results = []
        for tenant in tenants:
            has_active_lease = any(
                lease.state not in ('expired', 'cancelled')
                for lease in tenant.lease_ids
            )
            results.append({
                'tenant': tenant,
                'active': tenant.active and has_active_lease,
            })

        return request.render('real_estate.tenant_search_results', {
            'results': results,
        })

    @http.route('/tenants', type='http', auth='public', website=True)
    def tenants_listing(self, **kw):
        """
        Main listing page - shows all active tenants
        Real-world: This is your public-facing tenant search
        """
        # Get filter parameters from URL query string
        property_type = kw.get('property_type')
        name = kw.get('name')
        email = kw.get('email')
        city = kw.get('city')

        # Build search domain
        domain = [('active', '=', True)]

        if property_type:
            domain.append(('property_type', '=', property_type))
        if name:
            domain.append(('name', 'ilike', name))
        if email:
            domain.append(('email', 'ilike', email))
        if city:
            domain.append(('city', 'ilike', city))

        # Fetch tenants (sudo for public access)
        Tenant = request.env['real_estate.tenant'].sudo()
        tenants = Tenant.search(domain, order='create_date desc', limit=20)

        # Get filter options for dropdowns
        property_types_selection = Tenant._fields['property_type'].selection
        property_types = [{'id': k, 'name': v} for k, v in property_types_selection]

        return request.render('real_estate.tenant_listing_page', {
            'tenants': tenants,
            'property_types': property_types,
            'search_filters': kw,  # Pass back for selected state
        })

    @http.route([
        '/tenant/<int:tenant_id>',
        '/tenant/<int:tenant_id>/<slug>',
    ], type='http', auth='public', website=True)
    def tenant_detail(self, tenant_id, slug=None, **kw):
        """
        Single tenant detail page
        Real-world: Where users see tenant info, leases count, and submit an inquiry
        """
        Tenant = request.env['real_estate.tenant'].sudo()
        tenant_obj = Tenant.browse(tenant_id)

        if not tenant_obj.exists() or not tenant_obj.active:
            return request.redirect('/tenants')

        # Generate correct slug
        base_name = tenant_obj.name or f'tenant-{tenant_id}'
        correct_slug = url_quote(base_name.lower().replace(' ', '-'))

        # Redirect if slug is missing or wrong
        if slug != correct_slug:
            return request.redirect(f'/tenant/{tenant_id}/{correct_slug}')

        # Get similar tenants (same preferred property type)
        similar_domain = [
            ('id', '!=', tenant_id),
            ('active', '=', True),
        ]
        if tenant_obj.property_type:
            similar_domain.append(('property_type', '=', tenant_obj.property_type))
        similar_tenants = Tenant.search(similar_domain, limit=4)

        return request.render('real_estate.tenant_detail_page', {
            'tenant': tenant_obj,
            'similar_tenants': similar_tenants,
        })

    @http.route(
        '/tenant/<int:tenant_id>/request-contact',
        type='json', auth='public', methods=['POST'], csrf=False
    )
    def request_contact(self, tenant_id, **kw):
        """
        AJAX endpoint for tenant inquiry / contact form
        Real-world: Captures leads without page reload
        """
        try:
            name = kw.get('name')
            email = kw.get('email')
            phone = kw.get('phone')
            preferred_date = kw.get('preferred_date')
            message = kw.get('message', '')

            if not all([name, email, phone]):
                return {'success': False, 'error': 'Missing required fields'}

            tenant_obj = request.env['real_estate.tenant'].sudo().browse(tenant_id)

            # Create lead in CRM (if module installed)
            if request.env['ir.module.module'].sudo().search([
                ('name', '=', 'crm'), ('state', '=', 'installed')
            ]):
                request.env['crm.lead'].sudo().create({
                    'name': f'Tenant Inquiry - {tenant_id}',
                    'type': 'opportunity',
                    'partner_name': name,
                    'email_from': email,
                    'phone': phone,
                    'phone_number': phone,
                    'property_type': tenant_obj.property_type or 'apartment',
                    'description': f"""
                        Preferred Date: {preferred_date}
                        Message: {message}
                        Tenant ID: {tenant_id}
                    """,
                })

            # Send notification email if template exists
            template = request.env.ref(
                'real_estate.email_template_tenant_contact',
                raise_if_not_found=False,
            )
            if template and tenant_obj.exists():
                template.sudo().send_mail(tenant_id, force_send=True)

            return {'success': True, 'message': 'Request submitted successfully'}

        except Exception as e:
            return {'success': False, 'error': str(e)}
