from flask_wtf import FlaskForm
from wtforms import StringField,PasswordField,SubmitField,FloatField,SelectField
from wtforms.validators import DataRequired,Length,Email,EqualTo,NumberRange
class RegisterForm(FlaskForm):
    username=StringField("Username",validators=[DataRequired(),Length(min=5,max=20)])
    email= StringField("Email",validators=[DataRequired(),Email()])
    password=PasswordField("Password", validators=[DataRequired(),Length(min=6)])
    confirm_password=PasswordField("Confirm Password",validators=[DataRequired(),EqualTo("password",message="Passwors must Match")])
    submit=SubmitField("Register")

class LoginForm(FlaskForm):
    email=StringField("Email",validators=[DataRequired(),Email()])
    password=PasswordField("Password", validators=[DataRequired()])
    submit=SubmitField("Login")

class AddExpense(FlaskForm):
    description=StringField("Description",validators=[DataRequired(),Length(max=25)])
    amount=FloatField("Amount",validators=[DataRequired(),NumberRange(min=0.01,message="Amount mustebe greater than 0.01")])
    ch=[
        ("Food","Food"),
        ("Travel","Travel"),
        ("Shopping","Shopping"),
        ("Health","Health"),
        ("Entertainment","Entertainment"),
        ("Bills","Bills"),
        ("Others","Others")
    ]
    category=SelectField("Category",choices=ch,validators=[DataRequired()])
    submit=SubmitField("Add Expense")