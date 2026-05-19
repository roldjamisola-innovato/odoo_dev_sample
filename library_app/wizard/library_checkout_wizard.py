from odoo import models, fields, api
from datetime import timedelta

class LibraryCheckoutWizard(models.TransientModel):
    _name = 'library.checkout.wizard'
    _description = 'Quick Checkout Wizard'

    student_id = fields.Many2one('library_app.student', string='Student', required=True)
    book_id = fields.Many2one('library_app.book', string='Book', required=True, domain=[('state', '=', 'available')])
    checkout_date = fields.Datetime(string='Checkout Date', default=fields.Datetime.now, required=True)
    # Awtomatikong 14 days ang default Due Date
    due_date = fields.Datetime(string='Due Date', required=True, default=lambda self: fields.Datetime.now() + timedelta(days=14))

    @api.model
    def default_get(self, fields_list):
        # Awtomatikong ilalagay ang current Book na nakabukas sa screen
        res = super().default_get(fields_list)
        if self.env.context.get('active_model') == 'library_app.book':
            res['book_id'] = self.env.context.get('active_id')
        return res

    def action_confirm_checkout(self):
        # Gagawa ng bagong Checkout Record
        checkout = self.env['library_app.checkout'].create({
            'student_id': self.student_id.id,
            'book_id': self.book_id.id,
            'checkout_date': self.checkout_date,
            'due_date': self.due_date,
        })
        # Tatawagin ang action_confirm() ng Checkout model para maging 'active' at 'borrowed'
        checkout.action_confirm()

        # Magpapakita ng magandang notification success message sa gilid
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Checkout Success!',
                'message': f'Book "{self.book_id.name}" has been checked out to {self.student_id.name}.',
                'type': 'success',
                'next': {'type': 'ir.actions.act_window_close'}, # Isasara ang popup
            }
        }