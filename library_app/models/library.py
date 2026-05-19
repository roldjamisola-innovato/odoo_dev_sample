from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import timedelta


# ─────────────────────────────────────────────
#  Librarian
# ─────────────────────────────────────────────
class Librarian(models.Model):
    _name = 'library_app.librarian'
    _description = 'Librarian'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name asc'


    name = fields.Char(string='Name', required=True, tracking=True)
    image = fields.Image(string='Photo')
    email = fields.Char(string='Email', tracking=True)
    phone = fields.Char(string='Phone', tracking=True)
    employee_id = fields.Char(string='Employee ID')
    user_id = fields.Many2one('res.users', string='Related User')
    active = fields.Boolean(string='Active', default=True)


# ─────────────────────────────────────────────
#  Book
# ─────────────────────────────────────────────
class Book(models.Model):
    _name = 'library_app.book'
    _description = 'Book'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name asc'

    name = fields.Char(string='Title', required=True, tracking=True)
    author = fields.Many2one('library_app.author', string='Author', tracking=True)
    published_date = fields.Date(string='Published Date')
    isbn = fields.Char(string='ISBN')
    image = fields.Image(string='Cover Image')
    description = fields.Html(string='Description')
    category = fields.Selection([
        ('fiction', 'Fiction'),
        ('non_fiction', 'Non-Fiction'),
        ('science', 'Science'),
        ('history', 'History'),
        ('technology', 'Technology'),
        ('literature', 'Literature'),
        ('other', 'Other'),
    ], string='Category', default='other')
    librarian_id = fields.Many2one('library_app.librarian', string='Managed By')
    active = fields.Boolean(string='Active', default=True)
    state = fields.Selection([
        ('available', 'Available'),
        ('borrowed', 'Borrowed'),
        ('lost', 'Lost'),
    ], string='Status', default='available', tracking=True, required=True,
       group_expand='_expand_states')

    @api.model
    def _expand_states(self, states, domain):
        return [key for key, _val in type(self).state.selection]

    def action_set_available(self):
        for record in self:
            record.state = 'available'

    def action_set_lost(self):
        for record in self:
            record.state = 'lost'


# ─────────────────────────────────────────────
#  Author
# ─────────────────────────────────────────────
class Author(models.Model):
    _name = 'library_app.author'
    _description = 'Author'
    _order = 'name asc'

    name = fields.Char(string='Name', required=True)
    biography = fields.Text(string='Biography')
    image = fields.Image(string='Photo')
    email = fields.Char(string='Email')
    website = fields.Char(string='Website')
    nationality = fields.Char(string='Nationality')
    book_ids = fields.One2many('library_app.book', 'author', string='Books')
    book_count = fields.Integer(
        string='Book Count', compute='_compute_book_count', store=True)

    @api.depends('book_ids')
    def _compute_book_count(self):
        for author in self:
            author.book_count = len(author.book_ids)

    def action_view_books(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Books',
            'res_model': 'library_app.book',
            'view_mode': 'list,form',
            'domain': [('author', '=', self.id)],
            'context': {'default_author': self.id},
        }


# ─────────────────────────────────────────────
#  Student
# ─────────────────────────────────────────────
class Student(models.Model):
    _name = 'library_app.student'
    _description = 'Student'
    _order = 'name asc'

    name = fields.Char(string='Name', required=True)
    age = fields.Integer(string='Age')
    gender = fields.Selection([('male', 'Male'), ('female', 'Female')], string='Gender')
    image = fields.Image(string='Photo')
    email = fields.Char(string='Email')
    phone = fields.Char(string='Phone')
    student_id = fields.Char(string='Student ID')
    user_id = fields.Many2one('res.users', string='Portal User')
    checkout_ids = fields.One2many('library_app.checkout', 'student_id', string='Checkouts')
    active_checkout_count = fields.Integer(string='Active Borrows', compute='_compute_active_checkout_count', store=True)

    @api.depends('checkout_ids', 'checkout_ids.state')
    def _compute_active_checkout_count(self):
        for student in self:
            student.active_checkout_count = len(
                student.checkout_ids.filtered(lambda c: c.state == 'active')
            )

    def action_view_checkouts(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Checkouts',
            'res_model': 'library_app.checkout',
            'view_mode': 'list,form',
            'domain': [('student_id', '=', self.id)],
            'context': {'default_student_id': self.id},
        }


# ─────────────────────────────────────────────
#  Checkout  (Borrowing Transaction)
# ─────────────────────────────────────────────
class Checkout(models.Model):
    _name = 'library_app.checkout'
    _description = 'Book Checkout'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'checkout_date desc'
    _rec_name = 'name'

    name = fields.Char(
        string='Reference', required=True, copy=False, readonly=True, default='New')
    student_id = fields.Many2one(
        'library_app.student', string='Student', required=True, tracking=True)
    book_id = fields.Many2one(
        'library_app.book', string='Book', required=True, tracking=True,
        domain=[('state', '=', 'available')])
    checkout_date = fields.Datetime(
        string='Checkout Date', default=fields.Datetime.now, required=True, tracking=True)
    due_date = fields.Datetime(
        string='Due Date', required=True, tracking=True)
    return_date = fields.Datetime(
        string='Return Date', tracking=True, readonly=True)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('returned', 'Returned'),
        ('overdue', 'Overdue'),
    ], string='Status', default='draft', tracking=True, required=True)
    librarian_id = fields.Many2one('library_app.librarian', string='Librarian')
    notes = fields.Text(string='Notes')

    @api.onchange('checkout_date')
    def _onchange_checkout_date(self):
        if self.checkout_date:
            self.due_date = self.checkout_date + timedelta(days=14)

    # ── Sequence ──────────────────────────────
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = (
                    self.env['ir.sequence'].next_by_code('library_app.checkout') or 'New'
                )
        return super().create(vals_list)

    # ── Constraints ───────────────────────────
    @api.constrains('checkout_date', 'due_date')
    def _check_due_date(self):
        for record in self:
            if record.due_date and record.checkout_date:
                if record.due_date <= record.checkout_date:
                    raise ValidationError(
                        "Due Date must be strictly after the Checkout Date.")

    @api.autovacuum
    def _auto_mark_overdue_checkouts(self):
        now = fields.Datetime.now()
        overdue_checkouts = self.search([
            ('state', '=', 'active'),
            ('due_date', '<', now)
        ])
        for checkout in overdue_checkouts:
            checkout.state = 'overdue'

    # ── Button Actions ────────────────────────
    def action_confirm(self):
        for record in self:
            record.book_id.state = 'borrowed'
            record.state = 'active'

    def action_return(self):
        for record in self:
            record.book_id.state = 'available'
            record.return_date = fields.Datetime.now()
            record.state = 'returned'

    def action_mark_overdue(self):
        for record in self:
            record.state = 'overdue'

    def action_reset_draft(self):
        for record in self:
            if record.state == 'active':
                record.book_id.state = 'available'
            record.state = 'draft'