from odoo import models, fields


class RestaurantTable(models.Model):
    _name = 'restaurant.table'
    _description = 'Restaurant Table'
    _rec_name = 'name'
    _order = 'name'

    name = fields.Char(string='Table Number', required=True)
    capacity = fields.Integer(string='Seating Capacity', default=4)
    status = fields.Selection(
        [
            ('available', 'Available'),
            ('occupied', 'Occupied'),
            ('reserved', 'Reserved'),
        ],
        string='Status',
        default='available',
        required=True,
    )

    _table_name_unique = models.Constraint(
        'unique(name)',
        'Table Number must be unique!',
    )
    _capacity_positive = models.Constraint(
        'CHECK(capacity > 0)',
        'Capacity must be greater than 0!',
    )