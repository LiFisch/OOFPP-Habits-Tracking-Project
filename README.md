# Habit Tracking Application

This project implements a habit tracking application written in Python.  
Users can create habits, check them off, and analyse their progress using a command-line interface.

The application uses object-oriented programming for habit management and functional programming for analytics.  
All data is stored in a local SQLite database.

## Features
- Create daily and weekly habits  
- Check off habits  
- View all habits  
- View habits by periodicity  
- Longest streak for one habit  
- Longest streak across all habits  
- Five predefined habits with four weeks of example completion data (fixtures)

## Installation

### Create a virtual environment

```bash
python -m venv .venv
```

### Activate the virtual environment
```bash
.venv\Scripts\activate
```

### Install dependencies
```bash
pip install -r requirements.txt
```

## Running the Application
```bash
python main.py
```

You can then:
- create a habit
- delete a habit
- check off a habit
- list all habits
- list daily or weekly habits
- compute streaks
- exit


## Predefined Test Data (Fixtures)
The folder fixtures/ contains a SQLite database with:
- 5 predefined habits
- approximately 4 weeks of example completion data

These fixtures are used in the unit tests.

To regenerate the fixture database:
```bash
python seed_predefined_db.py
```

## Running Tests
Unit tests are located in:
```bash
tests/test_project.py
```

To run all tests:
```bash
pytest .
```

## Project Structure
PythonProject/

│

├── main.py # CLI interface

├── db.py # Database layer (SQLite)

├── habit.py # DefineHabit and TimeSpan classes

├── checkhabit.py # CheckHabit helper class

├── analyze.py # Functional analytics

│

├── tests/

│ └── test_project.py # Unit tests

│

├── fixtures/

│ └── predefined_test.db # Predefined habits + 4 weeks of data

│ └── seed_predefined_db.py # Script to generate fixture DB


│

├── requirements.txt

└── README.md






