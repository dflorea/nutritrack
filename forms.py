from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, FloatField, SelectField, DateField, IntegerField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError, NumberRange
from models import User

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username already exists. Please choose a different one.')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already registered. Please use a different one.')


class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])


class FoodEntryForm(FlaskForm):
    food_name = StringField('Food Name', validators=[DataRequired(), Length(max=200)])
    meal_type = SelectField('Meal Type', choices=[
        ('Breakfast', 'Breakfast'),
        ('Lunch', 'Lunch'),
        ('Dinner', 'Dinner'),
        ('Snacks', 'Snacks')
    ], validators=[DataRequired()])
    calories = FloatField('Calories', validators=[DataRequired(), NumberRange(min=0)])
    protein = FloatField('Protein (g)', validators=[NumberRange(min=0)], default=0)
    carbs = FloatField('Carbs (g)', validators=[NumberRange(min=0)], default=0)
    fat = FloatField('Fat (g)', validators=[NumberRange(min=0)], default=0)
    serving_size = StringField('Serving Size', default='1 serving')
    date = DateField('Date', validators=[DataRequired()])


class WeightEntryForm(FlaskForm):
    weight = FloatField('Weight', validators=[DataRequired(), NumberRange(min=0)])
    unit = SelectField('Unit', choices=[('lbs', 'lbs'), ('kg', 'kg')], validators=[DataRequired()])
    date = DateField('Date', validators=[DataRequired()])


class CalorieTargetForm(FlaskForm):
    daily_calorie_target = IntegerField('Daily Calorie Target', validators=[DataRequired(), NumberRange(min=0)])
