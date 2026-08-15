from odoo import models, fields, api
from odoo.exceptions import UserError


class RestaurantOrder(models.Model):
    _name = 'restaurant.order'
    _description = 'Restaurant Order'
    _order = 'id desc'

    name = fields.Char(string='Order No', required=True, copy=False, readonly=True, default='New')
    table_id = fields.Many2one('restaurant.table', string='Table', required=True)
    customer_name = fields.Char(string='Customer Name')
    order_date = fields.Datetime(string='Order Date', default=fields.Datetime.now)
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('confirmed', 'Confirmed'),
            ('served', 'Served'),
            ('paid', 'Paid'),
            ('cancelled', 'Cancelled'),
        ],
        string='Status',
        default='draft',
        required=True,
    )
    order_line_ids = fields.One2many('restaurant.order.line', 'order_id', string='Order Lines')
    total_amount = fields.Float(string='Total Amount', compute='_compute_total_amount', store=True)
    notes = fields.Text(string='Notes')

    _order_name_unique = models.Constraint(
        'unique(name)',
        'Order Number must be unique!',
    )

    @api.depends('order_line_ids.subtotal')
    def _compute_total_amount(self):
        for order in self:
            order.total_amount = sum(order.order_line_ids.mapped('subtotal'))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('restaurant.order') or 'New'
        return super().create(vals_list)

    def action_confirm(self):
        for order in self:
            if order.table_id.status == 'occupied':
                raise UserError(
                    f"Table {order.table_id.name} is already occupied by another order. "
                    f"Please serve/pay that order first, or choose a different table."
                )
            order.state = 'confirmed'
            order.table_id.status = 'occupied'

    def action_serve(self):
        self.write({'state': 'served'})

    def action_pay(self):
        for order in self:
            order.state = 'paid'
            order.table_id.status = 'available'

    def action_cancel(self):
        for order in self:
            order.state = 'cancelled'
            order.table_id.status = 'available'

    def action_reset_to_draft(self):
        self.write({'state': 'draft'})


class RestaurantOrderLine(models.Model):
    _name = 'restaurant.order.line'
    _description = 'Restaurant Order Line'

    order_id = fields.Many2one('restaurant.order', string='Order', required=True, ondelete='cascade')
    menu_item_id = fields.Many2one('restaurant.menu.item', string='Menu Item', required=True)
    quantity = fields.Integer(string='Quantity', default=1, required=True)
    price_unit = fields.Float(string='Unit Price')
    subtotal = fields.Float(string='Subtotal', compute='_compute_subtotal', store=True)

    _quantity_positive = models.Constraint(
        'CHECK(quantity > 0)',
        'Quantity must be greater than 0!',
    )

    @api.onchange('menu_item_id')
    def _onchange_menu_item_id(self):
        if self.menu_item_id:
            self.price_unit = self.menu_item_id.price

    @api.depends('quantity', 'price_unit')
    def _compute_subtotal(self):
        for line in self:
            line.subtotal = line.quantity * line.price_unit