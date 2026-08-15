from odoo import models, fields


class RestaurantMenuItem(models.Model):
    _name = 'restaurant.menu.item'
    _description = 'Restaurant Menu Item'
    _order = 'category_id, name'

    name = fields.Char(string='Item Name', required=True)
    category_id = fields.Many2one('restaurant.menu.category', string='Category', required=True)
    price = fields.Float(string='Price', required=True)
    is_available = fields.Boolean(string='Available', default=True)
