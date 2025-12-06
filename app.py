from flask import Flask, render_template, redirect, url_for, flash, request, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from datetime import datetime, date, timedelta
from models import db, User, FoodEntry, WeightEntry
from forms import RegistrationForm, LoginForm, FoodEntryForm, WeightEntryForm, CalorieTargetForm
import os
from sqlalchemy import func

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///nutritrack.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html', form=form)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            next_page = request.args.get('next')
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(next_page) if next_page else redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'danger')

    return render_template('login.html', form=form)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))


@app.route('/dashboard')
@login_required
def dashboard():
    selected_date = request.args.get('date')
    if selected_date:
        try:
            selected_date = datetime.strptime(selected_date, '%Y-%m-%d').date()
        except:
            selected_date = date.today()
    else:
        selected_date = date.today()

    # Get food entries for the selected date
    food_entries = FoodEntry.query.filter_by(
        user_id=current_user.id,
        date=selected_date
    ).order_by(FoodEntry.meal_type, FoodEntry.created_at).all()

    # Group by meal type
    meals = {
        'Breakfast': [],
        'Lunch': [],
        'Dinner': [],
        'Snacks': []
    }

    for entry in food_entries:
        meals[entry.meal_type].append(entry)

    # Calculate totals
    total_calories = sum(entry.calories for entry in food_entries)
    total_protein = sum(entry.protein for entry in food_entries)
    total_carbs = sum(entry.carbs for entry in food_entries)
    total_fat = sum(entry.fat for entry in food_entries)

    # Get weight entry for the day
    weight_entry = WeightEntry.query.filter_by(
        user_id=current_user.id,
        date=selected_date
    ).first()

    return render_template('dashboard.html',
                         meals=meals,
                         selected_date=selected_date,
                         total_calories=total_calories,
                         total_protein=total_protein,
                         total_carbs=total_carbs,
                         total_fat=total_fat,
                         weight_entry=weight_entry,
                         calorie_target=current_user.daily_calorie_target)


@app.route('/add_food', methods=['GET', 'POST'])
@login_required
def add_food():
    form = FoodEntryForm()
    form.date.data = form.date.data or date.today()

    if form.validate_on_submit():
        food_entry = FoodEntry(
            user_id=current_user.id,
            date=form.date.data,
            meal_type=form.meal_type.data,
            food_name=form.food_name.data,
            calories=form.calories.data,
            protein=form.protein.data or 0,
            carbs=form.carbs.data or 0,
            fat=form.fat.data or 0,
            serving_size=form.serving_size.data or '1 serving'
        )
        db.session.add(food_entry)
        db.session.commit()
        flash(f'{food_entry.food_name} added to {food_entry.meal_type}!', 'success')
        return redirect(url_for('dashboard', date=form.date.data.strftime('%Y-%m-%d')))

    return render_template('add_food.html', form=form)


@app.route('/delete_food/<int:food_id>', methods=['POST'])
@login_required
def delete_food(food_id):
    food_entry = FoodEntry.query.get_or_404(food_id)
    if food_entry.user_id != current_user.id:
        flash('Unauthorized action.', 'danger')
        return redirect(url_for('dashboard'))

    entry_date = food_entry.date
    db.session.delete(food_entry)
    db.session.commit()
    flash('Food entry deleted.', 'info')
    return redirect(url_for('dashboard', date=entry_date.strftime('%Y-%m-%d')))


@app.route('/add_weight', methods=['GET', 'POST'])
@login_required
def add_weight():
    form = WeightEntryForm()
    form.date.data = form.date.data or date.today()

    if form.validate_on_submit():
        # Check if weight entry already exists for this date
        existing_entry = WeightEntry.query.filter_by(
            user_id=current_user.id,
            date=form.date.data
        ).first()

        if existing_entry:
            # Update existing entry
            existing_entry.weight = form.weight.data
            existing_entry.unit = form.unit.data
            flash('Weight updated!', 'success')
        else:
            # Create new entry
            weight_entry = WeightEntry(
                user_id=current_user.id,
                date=form.date.data,
                weight=form.weight.data,
                unit=form.unit.data
            )
            db.session.add(weight_entry)
            flash('Weight recorded!', 'success')

        db.session.commit()
        return redirect(url_for('dashboard', date=form.date.data.strftime('%Y-%m-%d')))

    return render_template('add_weight.html', form=form)


@app.route('/weight_history')
@login_required
def weight_history():
    # Get all weight entries for the user, ordered by date
    weight_entries = WeightEntry.query.filter_by(
        user_id=current_user.id
    ).order_by(WeightEntry.date).all()

    return render_template('weight_history.html', weight_entries=weight_entries)


@app.route('/api/weight_data')
@login_required
def api_weight_data():
    # Get weight data for chart
    weight_entries = WeightEntry.query.filter_by(
        user_id=current_user.id
    ).order_by(WeightEntry.date).all()

    data = {
        'dates': [entry.date.strftime('%Y-%m-%d') for entry in weight_entries],
        'weights': [float(entry.weight) for entry in weight_entries],
        'unit': weight_entries[0].unit if weight_entries else 'lbs'
    }

    return jsonify(data)


@app.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    form = CalorieTargetForm()

    if form.validate_on_submit():
        current_user.daily_calorie_target = form.daily_calorie_target.data
        db.session.commit()
        flash('Calorie target updated!', 'success')
        return redirect(url_for('dashboard'))

    # Pre-populate form with current value
    form.daily_calorie_target.data = current_user.daily_calorie_target

    return render_template('settings.html', form=form)


# Create tables
with app.app_context():
    db.create_all()


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
