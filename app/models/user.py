from app.extensions import db
from werkzeug.security import check_password_hash

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(225), unique=True, nullable=False)
    password_hash = db.Column(db.String(225), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False,
                           server_default=db.func.now())   
    role = db.Column(db.String(20), nullable=False, server_default="customer") 

    orders = db.relationship("Order", back_populates="user")

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "role": self.role
        }

    def check_password(self, raw_password):
        return check_password_hash(self.check_password, raw_password)