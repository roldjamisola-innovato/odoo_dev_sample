{
    'name': 'Library App',
    'version': '19.0.3.0.0',
    'summary': 'Manage library operations and book inventory',
    'author': 'Harold Jamisola',
    'depends': ['base', 'mail'],
    'data': [
        'security/library_security.xml',
        'security/ir.model.access.csv',
        'wizard/library_checkout_wizard_view.xml',
        'report/library_checkout_report.xml',
        'views/book.xml',
        'views/author.xml',
        'views/student.xml',
        'views/librarian.xml',
        'views/checkout.xml',

        'views/menu_items.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}