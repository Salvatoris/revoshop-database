from app.extensions import db

order_items = db.Table(
    "order_items",
    db.Column("order_id", db.Integer,
              db.ForeignKey("orders.id", ondelete="CASCADE"),
              primary_key=True),
    db.Column("product_id", db.Integer,
              db.ForeignKey("products.id", ondelete="RESTRICT"),
              primary_key=True),
    db.Column("quantity", db.Integer, nullable=False),
    db.Column("unit_price", db.Numeric(12, 2), nullable=False),
    db.CheckConstraint("quantity > 0", name="ck_order_items_quantity"),
    db.CheckConstraint("unit_price >= 0", name="ck_order_items_unit_price"),
)

class Order(db.Model):
    __tablename__ = "orders"
    __table_args__ = (
        db.CheckConstraint(
            "status IN ('pending','paid','shipped','completed','cancelled')",
            name="ck_orders_status"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer,
                        db.ForeignKey("users.id", ondelete="RESTRICT"),
                        nullable=False)
    status = db.Column(db.String(20), nullable=False, server_default="pending")
    ordered_at = db.Column(db.DateTime(timezone=True), nullable=False,
                           server_default=db.func.now())

    user = db.relationship("User", back_populates="orders")
    products = db.relationship("Product", secondary=order_items,
                               back_populates="orders")

    def to_dict(self):
        total = db.session.execute(
            db.select(db.func.sum(order_items.c.quantity * order_items.c.unit_price ))
            .where(order_items.c.order_id == self.id ) 
        ).scalar() or 0

        return {
            "id": self.id,
            "customer_name": self.user.username if self.user else None,
            "total": float(total),
            "status": self.status,
        }   