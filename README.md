# NutriTrack

A professional nutrition tracking web application that helps you monitor your dietary intake, track calories, and manage your weight over time.

## Features

- **User Authentication**: Secure registration and login system
- **Daily Food Tracking**: Log meals for Breakfast, Lunch, Dinner, and Snacks
- **Nutrition Data**: Track calories, protein, carbs, and fat for each food entry
- **Calendar View**: View and manage entries by date
- **Calorie Goals**: Set and monitor daily calorie targets
- **Weight Tracking**: Record your weight daily
- **Weight History**: Visualize weight trends with interactive charts
- **Responsive Design**: Works seamlessly on desktop and mobile devices

## Tech Stack

- **Backend**: Python 3.14 + Flask
- **Database**: SQLite (development) / PostgreSQL (production)
- **Frontend**: HTML5, CSS3, JavaScript
- **Authentication**: Flask-Login with password hashing
- **Forms**: Flask-WTF + WTForms
- **Charts**: Chart.js for data visualization
- **Deployment**: Render

## Local Development

### Prerequisites

- Python 3.14 or higher
- pip

### Installation

1. Clone the repository:
```bash
git clone https://github.com/dflorea/nutritrack.git
cd nutritrack
```

2. Create a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file (optional for local development):
```bash
cp .env.example .env
```

5. Run the application:
```bash
python app.py
```

6. Open your browser and navigate to `http://localhost:5000`

## Deployment on Render

1. Push your code to GitHub

2. Create a new account on [Render](https://render.com) if you don't have one

3. Click "New +" and select "Blueprint"

4. Connect your GitHub repository

5. Render will automatically detect the `render.yaml` file and:
   - Create a PostgreSQL database
   - Deploy the web service
   - Set up environment variables

6. Your app will be live within a few minutes!

## Usage

1. **Register**: Create a new account
2. **Log In**: Access your personal dashboard
3. **Set Calorie Target**: Configure your daily calorie goal in Settings
4. **Add Food**: Log your meals with nutrition information
5. **Track Weight**: Record your weight daily
6. **View Progress**: Monitor your nutrition intake and weight trends

## Project Structure

```
nutritrack/
├── app.py              # Main Flask application
├── models.py           # Database models
├── forms.py            # WTForms form definitions
├── templates/          # HTML templates
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── add_food.html
│   ├── add_weight.html
│   ├── weight_history.html
│   └── settings.html
├── static/
│   └── css/
│       └── style.css   # Application styles
├── requirements.txt    # Python dependencies
├── render.yaml         # Render deployment config
└── .gitignore
```

## License

This project is open source and available for personal and educational use.

## Author

Dan Florea
