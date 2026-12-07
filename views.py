import csv
from datetime import datetime
import os
from flask import render_template, request, redirect, url_for, jsonify
from FlaskWebProject1 import app
import sqlite3

# Sample Q-table (replace with actual data)
Q = {'state1': {'action1': 0.1, 'action2': 0.9}, 'state2': {'action1': 0.4, 'action2': 0.6}}

# Ensure DB is initialized once when the app starts
def init_db():
    try:
        with sqlite3.connect('users1.db') as conn:
            cursor = conn.cursor()
            cursor.execute(''' 
                CREATE TABLE IF NOT EXISTS users1 (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    firstName TEXT NOT NULL UNIQUE,
                    password TEXT NOT NULL
                )
            ''')
            conn.commit()
    except sqlite3.Error as e:
        print(f"Error initializing the database: {e}")

@app.route('/')
def login():
    """Renders the login page first."""
    try:
        return render_template('login.html')  # This is the login page
    except Exception as e:
        print(f"Error loading login page: {e}")
        return render_template('error.html', error_message="An error occurred while loading the login page.")

@app.route('/register1', methods=['GET', 'POST'])
def register1():
    try:
        if request.method == 'POST':
            # Handle registration form submission (save user data to DB or in-memory structure)
            username = request.form['username']
            password = request.form['password']
            # You might want to store user credentials somewhere (e.g., a database)
            users[username] = password  # Example of adding the user
            return redirect(url_for('login'))  # Redirect to login after registration
        return render_template('register.html')  # Display registration page
    except Exception as e:
        print(f"Error during registration: {e}")
        return render_template('error.html', error_message="An error occurred during registration.")

@app.route('/register', methods=['GET', 'POST'])
def register():
    try:
        if request.method == 'POST':
            # Handle registration form submission (save user data to DB)
            username = request.form['firstName']
            password = request.form['password']
            
            # Save the user to the database
            try:
                with sqlite3.connect('users1.db') as conn:
                    cursor = conn.cursor()
                    cursor.execute(''' 
                        INSERT INTO users1 (firstName, password)
                        VALUES (?, ?)
                    ''', (username, password))
                    conn.commit()
                return redirect(url_for('login'))  # Redirect to login after registration
            except sqlite3.IntegrityError:
                return render_template('register.html', error="Username already exists")
        return render_template('register.html')  # Display registration page
    except Exception as e:
        print(f"Error during registration: {e}")
        return render_template('error.html', error_message="An error occurred while processing the registration.")

@app.route('/home')
def home():
    """Renders the home page after successful login."""
    try:
        return render_template(
            'index.html',
            title='Hanamant',
            year=datetime.now().year,
        )
    except Exception as e:
        print(f"Error loading home page: {e}")
        return render_template('error.html', error_message="An error occurred while loading the home page.")

@app.route('/login', methods=['POST'])
def login_post():
    """Handles login POST request."""
    try:
        username = request.form['username']
        password = request.form['password']

        # Connect to the database and check credentials
        with sqlite3.connect('users1.db') as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT password FROM users1 WHERE firstName = ?', (username,))
            stored_password = cursor.fetchone()

            if stored_password and stored_password[0] == password:
                # Redirect to home page if login is successful
                return redirect(url_for('home'))
            else:
                # Show error message if login fails
                error_message = "Invalid username or password"
                return render_template('login.html', error=error_message)
    except sqlite3.Error as e:
        print(f"Database error during login: {e}")
        return render_template('login.html', error="An error occurred while processing your login.")
    except Exception as e:
        print(f"Error during login: {e}")
        return render_template('login.html', error="An error occurred during login.")

@app.route('/contact')
def contact_us():
    """Renders the contact page."""
    try:
        return render_template(
            'contact.html',
            title='Contact',
            year=datetime.now().year,
            message='Your contact page.'
        )
    except Exception as e:
        print(f"Error loading contact page: {e}")
        return render_template('error.html', error_message="An error occurred while loading the contact page.")

@app.route('/device-details')
def device_details():
    """Display device details based on query parameters."""
    try:
        device_name = request.args.get('device')
        if device_name:
            return render_template('simulation-results.html', device_name=device_name)
        return 'No device selected.'
    except Exception as e:
        print(f"Error loading device details: {e}")
        return render_template('error.html', error_message="An error occurred while loading the device details.")

@app.route('/aboutus')
def about_us():
    try:
        return render_template('aboutus.html')
    except Exception as e:
        print(f"Error loading about us page: {e}")
        return render_template('error.html', error_message="An error occurred while loading the about us page.")

@app.route('/qtable')
def get_qtable():
    """Serve the Q-table as JSON."""
    try:
        return jsonify(Q)
    except Exception as e:
        print(f"Error serving Q-table: {e}")
        return jsonify(error="An error occurred while retrieving the Q-table.")

@app.route('/simulation-results')
def simulation_results():
    try:
        device_name = request.args.get('device_name', '').strip()  # Capture query parameter
        
        # List to hold matching devices
        matching_devices = []

        # Absolute path to the CSV file using app's root path
        file_path = os.path.join(app.root_path, 'static', 'expanded_electronic_components_list.csv')

        try:
            # Open the CSV file
            with open(file_path, mode='r') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    # Exact match
                    if device_name.lower() == row['Component_Name'].lower():
                        matching_devices = [row]  # Replace with exact match
                        break  # Stop searching

                    # Partial match
                    elif device_name.lower() in row['Component_Name'].lower():
                        matching_devices.append(row)
                        break # Collect partial matches
        
        except FileNotFoundError:
            print(f"File not found: {file_path}")
            return "Device not recognized. Data file not found.", 404
        
        if matching_devices:
            # Pass matching devices to the template
            return render_template('simulation-results.html', device_name=device_name, devices=matching_devices)
        
        # If no match is found
        error_message = f"Device not recognized: {device_name}" if device_name else "No device name provided."
        return error_message, 404

    except Exception as e:
        print(f"Error during simulation results: {e}")
        return "An error occurred while processing simulation results.", 500


if __name__ == '__main__':
    try:
        init_db()  # Initialize the database at the start of the application
        app.run(debug=True)
    except Exception as e:
        print(f"Error starting the app: {e}")
