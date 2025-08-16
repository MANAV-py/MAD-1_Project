from flask_wtf import FlaskForm
from wtforms import StringField,PasswordField,SubmitField,validators,SelectField,DateField,TimeField,RadioField,TextAreaField
from wtforms.validators import Length, EqualTo, Email, DataRequired, ValidationError, length
from service.models import Customer
from datetime import datetime,time as dt_time

class RegisterForm(FlaskForm):

    fullname = StringField(label='fullname',validators=[Length(min=2,max=30),DataRequired()])
    email = StringField(label='email',validators=[Email(),DataRequired()])
    password1 = PasswordField('New Password',validators=[Length(min=6),DataRequired()])
    password2= PasswordField('Repeat Password',validators=[EqualTo('password1'),DataRequired()])
    Address = StringField(label='Address',)
    pincode=StringField(label="pincode",)
    submit=SubmitField(label="Register",)


class Register_Professionl_Form(FlaskForm):

    name = StringField(label='fullname',validators=[Length(min=2,max=30),DataRequired()])
    email = StringField(label='email',validators=[Email(),DataRequired()])
    password1 = PasswordField('New Password',validators=[Length(min=6),DataRequired()])
    password2= PasswordField('Repeat Password',validators=[EqualTo('password1'),DataRequired()])
    #date_created = db.Column(db.DateTime, nullable=False)
    description = StringField(label='Address',validators=[Length(max=500),DataRequired()])
    service = SelectField('Choose a service:', choices=[], validators=[DataRequired()])
    experience = StringField(label='Address',validators=[Length(max=2),DataRequired()])
    submit = SubmitField(label="Register", )


class Loginform(FlaskForm):
    username=StringField(label="User Name:",validators=[DataRequired()])
    password=PasswordField(label="Password",validators=[DataRequired()])
    submit=SubmitField(label='login')

class AdminForm(FlaskForm):
    service_name = StringField('', validators=[DataRequired()])
    base_price =StringField("base price",validators=[DataRequired()])
    submit = SubmitField('Add Service')

class DeleteServiceForm(FlaskForm):
    service_to_delete = SelectField('', choices=[], coerce=int)
    submit = SubmitField('Delete')

class BookingForm(FlaskForm):
    date = DateField('Select Date', format='%Y-%m-%d', validators=[DataRequired()])
    time = TimeField('Select Time', format='%H:%M', validators=[DataRequired()])

    submit = SubmitField('Confirm Booking')

    def validate_date(self, date):
        if date.data < datetime.today().date():
            raise ValidationError('You cannot select a past date.')

    def validate_time(self, time_field):
        # Use time_field instead of time to avoid confusion
        if time_field.data < dt_time(8, 0) or time_field.data > dt_time(20, 0):
            raise ValidationError('Time must be between 8 AM and 8 PM.')

class DeleteCustomerForm(FlaskForm):
    Customer_to_delete = SelectField('', choices=[], coerce=int)
    submit = SubmitField('Delete')

class DeleteProfessionalForm(FlaskForm):
    Professional_to_delete = SelectField('', choices=[], coerce=int)
    submit = SubmitField('Delete')

class ReviewForm(FlaskForm):
    rating = RadioField('Star Rating', choices=[(1, '1 Star'), (2, '2 Stars'), (3, '3 Stars'), (4, '4 Stars'), (5, '5 Stars')], validators=[DataRequired()])
    feedback = TextAreaField('Feedback', validators=[DataRequired()])
    submit = SubmitField('Submit Review')

