from service import db
from service import bcrypt
from service import login_manager
from flask_login import UserMixin

@login_manager.user_loader
def load_user(user_id):
    # Assuming you have a way to identify if the user is a Customer or Professional
    customer = Customer.query.get(int(user_id))
    if customer:
        return customer
    Professional = professional.query.get(int(user_id))
    if Professional:
        return Professional
    return None

class Customer(db.Model,UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(length=100), unique=True, nullable=False)
    password_hash = db.Column(db.String(length=16), nullable=False)
    fullname = db.Column(db.String, unique=True, nullable=False)
    address=db.Column(db.String(length=200),nullable=False)
    pincode=db.Column(db.Integer,nullable=False)
    orders = db.relationship('BookedOrder', backref='customer', lazy=True)
    reviews = db.relationship('Review', backref='customer', lazy=True)

    def __repr__(self):
        return f"Customer {self.fullname}"

    @property
    def password(self):
        return Exception("Password is not readable")

    @password.setter
    def password(self, plain_text_password):
        self.password_hash = bcrypt.generate_password_hash(plain_text_password).decode('utf-8')

    def check_password_correction(self, attempted_password):
        return bcrypt.check_password_hash(self.password_hash, attempted_password)



class waiting_list(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email1 = db.Column(db.String(length=100), unique=True, nullable=False)
    name= db.Column(db.String(100), nullable=False)
    password_hash1 = db.Column(db.String(length=16), nullable=False)
    date_created=db.Column(db.DateTime, nullable=False)
    description=db.Column(db.String(500), nullable=False)
    service = db.Column(db.String(100), nullable=False)
    experience=db.Column(db.Float,nullable=False)



class professional(db.Model,UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email1 = db.Column(db.String(length=100), unique=True, nullable=False)
    name= db.Column(db.String(100), nullable=False)
    password_hash1 = db.Column(db.String(length=16), nullable=False)
    date_created=db.Column(db.DateTime, nullable=False)
    description=db.Column(db.String(500), nullable=False)
    service = db.Column(db.String(100), nullable=False)
    experience=db.Column(db.Float,nullable=False)
    orders = db.relationship('BookedOrder', backref='professional', lazy=True)
    service_id = db.Column(db.Integer, db.ForeignKey('services.id'), nullable=False)  # Foreign key to services
    reviews = db.relationship('Review', backref='professional', lazy=True)


class BookedOrder(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    time = db.Column(db.Time, nullable=False)
    charge = db.Column(db.Integer, nullable=False)
    professional_id = db.Column(db.Integer, db.ForeignKey('professional.id'), nullable=False)
    customer_id = db.Column(db.Integer, db.ForeignKey('customer.id'), nullable=False)


    def __repr__(self):
        return f'<BookedOrder {self.id} - {self.date} {self.time}>'


class services(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    service = db.Column(db.String(25), nullable=False)
    base_price= db.Column(db.Integer)
    professionals = db.relationship('professional', backref='service_offered',lazy=True)  # Relationship to professionals

class ConfirmedOrder(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customer.id'), nullable=False)  # Link to Customer
    professional_id = db.Column(db.Integer, db.ForeignKey('professional.id'), nullable=False)  # Link to Professional
    customer_name = db.Column(db.String(100), nullable=False)
    professional_name = db.Column(db.String(100), nullable=False)
    service = db.Column(db.String(100), nullable=False)
    customer_address = db.Column(db.String(length=200), nullable=False)
    customer_pincode = db.Column(db.Integer, nullable=False)
    charge = db.Column(db.Integer, nullable=False)
    date = db.Column(db.Date, nullable=False)
    time = db.Column(db.Time, nullable=False)
    status = db.Column(db.String(50), default='confirmed')  # New status field

    # Relationships
    customer = db.relationship('Customer', backref='confirmed_orders')
    professional = db.relationship('professional', backref='confirmed_orders')

    def __repr__(self):
        return f'<ConfirmedOrder {self.id} - {self.customer_name} with {self.professional_name} on {self.date} at {self.time}>'


class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    rating = db.Column(db.Integer, nullable=False)
    feedback = db.Column(db.String(200), nullable=False)
    customer_id = db.Column(db.Integer, db.ForeignKey('customer.id'), nullable=False)
    professional_id = db.Column(db.Integer, db.ForeignKey('professional.id'), nullable=False)

