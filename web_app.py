from flask import Flask, render_template_string, request, session, redirect, url_for
import json
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key'

class User:
    def __init__(self, username, password, role):
        self.username = username
        self.password = password
        self.role = role

class Room:
    def __init__(self, room_number, room_type, price, facilities, status="Available"):
        self.room_number = room_number
        self.room_type = room_type
        self.price = price
        self.facilities = facilities
        self.status = status

class Guest:
    def __init__(self, name, contact, email, preferences, address='', nationality=''):
        self.name = name
        self.contact = contact
        self.email = email
        self.preferences = preferences  # List of preferences
        self.address = address
        self.nationality = nationality
        self.loyalty_points = 0
        self.history = []  # List of booking histories

class Feedback:
    def __init__(self, guest_name, rating, comments, date):
        self.guest_name = guest_name
        self.rating = rating
        self.comments = comments
        self.date = date

class Booking:
    def __init__(self, guest_name, room_number, check_in_date, check_out_date):
        self.guest_name = guest_name
        self.room_number = room_number
        self.check_in_date = check_in_date
        self.check_out_date = check_out_date

users = [
    User("admin", "admin123", "admin"),
    User("receptionist", "recep123", "receptionist"),
    User("staff", "staff123", "staff")
]

rooms = []
bookings = []
guests = []
feedbacks = []

def save_data():
    with open('rooms.json', 'w') as f:
        json.dump([room.__dict__ for room in rooms], f)
    with open('bookings.json', 'w') as f:
        json.dump([booking.__dict__ for booking in bookings], f)
    with open('guests.json', 'w') as f:
        json.dump([guest.__dict__ for guest in guests], f)
    with open('feedbacks.json', 'w') as f:
        json.dump([feedback.__dict__ for feedback in feedbacks], f)

def load_data():
    global rooms, bookings, guests, feedbacks
    if os.path.exists('rooms.json'):
        with open('rooms.json', 'r') as f:
            rooms_data = json.load(f)
            rooms[:] = [Room(**data) for data in rooms_data]
    if os.path.exists('bookings.json'):
        with open('bookings.json', 'r') as f:
            bookings_data = json.load(f)
            bookings[:] = [Booking(**data) for data in bookings_data]
    if os.path.exists('guests.json'):
        with open('guests.json', 'r') as f:
            guests_data = json.load(f)
            guests[:] = [Guest(**data) for data in guests_data]
    if os.path.exists('feedbacks.json'):
        with open('feedbacks.json', 'r') as f:
            feedbacks_data = json.load(f)
            feedbacks[:] = [Feedback(**data) for data in feedbacks_data]

load_data()

@app.route('/')
def home():
    return render_template_string('''
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Skyline Residency</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <style>
            body { background-color: #f8f9fa; }
            .hero { background: url('https://images.unsplash.com/photo-1566073771259-6a8506099945?ixlib=rb-4.0.3&auto=format&fit=crop&w=1350&q=80') no-repeat center center; background-size: cover; height: 100vh; display: flex; align-items: center; justify-content: center; color: white; text-shadow: 2px 2px 4px rgba(0,0,0,0.5); }
            .hero h1 { font-size: 4rem; margin-bottom: 2rem; }
            .hero .btn { font-size: 1.5rem; padding: 1rem 2rem; }
        </style>
    </head>
    <body>
        <div class="hero">
            <div class="text-center">
                <h1>Welcome to Skyline Residency</h1>
                <a href="/login" class="btn btn-primary btn-lg">Login</a>
            </div>
        </div>
        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    </body>
    </html>
    ''')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        for user in users:
            if user.username == username and user.password == password:
                session['role'] = user.role
                session['username'] = username
                return redirect(url_for('dashboard'))
        error = "Invalid credentials"
    else:
        error = None
    return render_template_string('''
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Login - Skyline Residency</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <style>
            body { background-color: #f8f9fa; }
            .login-container { max-width: 400px; margin: 5% auto; padding: 2rem; background: white; border-radius: 10px; box-shadow: 0 0 10px rgba(0,0,0,0.1); }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="login-container">
                <h2 class="text-center">Login</h2>
                {% if error %}
                <div class="alert alert-danger">{{ error }}</div>
                {% endif %}
                <form method="post">
                    <div class="mb-3">
                        <label for="username" class="form-label">Username</label>
                        <input type="text" class="form-control" id="username" name="username" required>
                    </div>
                    <div class="mb-3">
                        <label for="password" class="form-label">Password</label>
                        <input type="password" class="form-control" id="password" name="password" required>
                    </div>
                    <button type="submit" class="btn btn-primary w-100">Login</button>
                </form>
                <div class="text-center mt-3">
                    <a href="/">Back to Home</a>
                </div>
            </div>
        </div>
        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    </body>
    </html>
    ''', error=error)

@app.route('/dashboard')
def dashboard():
    if 'role' not in session:
        return redirect(url_for('login'))
    role = session['role']
    username = session['username']
    if role == 'admin':
        total_rooms = len(rooms)
        available_rooms = len([r for r in rooms if r.status == 'Available'])
        booked_rooms = total_rooms - available_rooms
        total_bookings = len(bookings)
        return render_template_string(f'''
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Admin Dashboard - Skyline Residency</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
            <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
            <style>
                body {{ background-color: #f4f7fa; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }}
                .sidebar {{ background: linear-gradient(180deg, #343a40 0%, #495057 100%); min-height: 100vh; position: fixed; width: 250px; }}
                .sidebar .nav-link {{ color: #adb5bd; padding: 15px 20px; }}
                .sidebar .nav-link:hover {{ background-color: #495057; color: white; }}
                .sidebar .nav-link.active {{ background-color: #007bff; color: white; }}
                .main-content {{ margin-left: 250px; padding: 20px; }}
                .card {{ border: none; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
                .stats-card {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; }}
                .welcome-header {{ background: url('https://images.unsplash.com/photo-1566073771259-6a8506099945?ixlib=rb-4.0.3&auto=format&fit=crop&w=1350&q=80') no-repeat center center; background-size: cover; color: white; padding: 50px 0; text-align: center; margin-bottom: 30px; }}
                .welcome-header h1 {{ font-size: 2.5rem; margin-bottom: 10px; }}
                .feature-icon {{ font-size: 3rem; margin-bottom: 15px; }}
            </style>
        </head>
        <body>
            <div class="sidebar">
                <div class="p-3">
                    <h4 class="text-white"><i class="fas fa-hotel"></i> Skyline Residency</h4>
                    <hr class="text-white">
                    <ul class="nav flex-column">
                        <li class="nav-item">
                            <a class="nav-link active" href="/dashboard"><i class="fas fa-tachometer-alt"></i> Dashboard</a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link" href="/manage_rooms"><i class="fas fa-bed"></i> Rooms</a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link" href="#"><i class="fas fa-chart-bar"></i> Reports</a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link" href="/manage_guests"><i class="fas fa-users"></i> Guests</a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link" href="/feedback"><i class="fas fa-star"></i> Feedback</a>
                        </li>
                    </ul>
                </div>
            </div>
            <div class="main-content">
                <div class="welcome-header">
                    <h1>Welcome back, {username}!</h1>
                    <p>Manage your hotel efficiently</p>
                </div>
                <div class="row mb-4">
                    <div class="col-md-3">
                        <div class="card stats-card text-white">
                            <div class="card-body text-center">
                                <i class="fas fa-bed feature-icon"></i>
                                <h3>{total_rooms}</h3>
                                <p class="mb-0">Total Rooms</p>
                            </div>
                        </div>
                    </div>
                    <div class="col-md-3">
                        <div class="card stats-card text-white">
                            <div class="card-body text-center">
                                <i class="fas fa-check-circle feature-icon"></i>
                                <h3>{available_rooms}</h3>
                                <p class="mb-0">Available</p>
                            </div>
                        </div>
                    </div>
                    <div class="col-md-3">
                        <div class="card stats-card text-white">
                            <div class="card-body text-center">
                                <i class="fas fa-calendar-check feature-icon"></i>
                                <h3>{booked_rooms}</h3>
                                <p class="mb-0">Booked</p>
                            </div>
                        </div>
                    </div>
                    <div class="col-md-3">
                        <div class="card stats-card text-white">
                            <div class="card-body text-center">
                                <i class="fas fa-users feature-icon"></i>
                                <h3>{total_bookings}</h3>
                                <p class="mb-0">Bookings</p>
                            </div>
                        </div>
                    </div>
                </div>
                <div class="row">
                    <div class="col-md-6">
                        <div class="card">
                            <div class="card-body">
                                <h5 class="card-title"><i class="fas fa-bed text-primary"></i> Room Management</h5>
                                <p class="card-text">Add, edit, and manage hotel rooms and their details.</p>
                                <a href="/manage_rooms" class="btn btn-primary">Manage Rooms</a>
                            </div>
                        </div>
                    </div>
                    <div class="col-md-6">
                        <div class="card">
                            <div class="card-body">
                                <h5 class="card-title"><i class="fas fa-chart-line text-success"></i> Analytics & Reports</h5>
                                <p class="card-text">View detailed reports on occupancy, revenue, and performance.</p>
                                <a href="#" class="btn btn-success">View Reports</a>
                            </div>
                        </div>
                    </div>
                </div>
                <div class="row mt-3">
                    <div class="col-md-6">
                        <div class="card">
                            <div class="card-body">
                                <h5 class="card-title"><i class="fas fa-user-friends text-info"></i> Guest Management</h5>
                                <p class="card-text">Handle guest information and preferences.</p>
                                <a href="/manage_guests" class="btn btn-info">Manage Guests</a>
                            </div>
                        </div>
                    </div>
                    <div class="col-md-6">
                        <div class="card">
                            <div class="card-body">
                                <h5 class="card-title"><i class="fas fa-cog text-warning"></i> Settings</h5>
                                <p class="card-text">Configure system settings and preferences.</p>
                                <a href="#" class="btn btn-warning">System Settings</a>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
        </body>
        </html>
        ''')
    elif role in ['receptionist', 'staff']:
        available_rooms_count = len([r for r in rooms if r.status == 'Available'])
        current_bookings = len(bookings)
        return render_template_string(f'''
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Receptionist Dashboard - Skyline Residency</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
            <style>
                body {{ background-color: #f8f9fa; }}
                .dashboard-card {{ transition: transform 0.2s; }}
                .dashboard-card:hover {{ transform: scale(1.05); }}
                .stats {{ background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); color: white; padding: 2rem; border-radius: 10px; margin-bottom: 2rem; }}
            </style>
        </head>
        <body>
            <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
                <div class="container">
                    <a class="navbar-brand" href="#">Skyline Residency</a>
                    <div class="navbar-nav ms-auto">
                        <span class="navbar-text me-3">Welcome, {username}</span>
                        <a class="nav-link" href="/logout">Logout</a>
                    </div>
                </div>
            </nav>
            <div class="container mt-5">
                <div class="stats">
                    <h2>Today's Overview</h2>
                    <div class="row text-center">
                        <div class="col-md-6">
                            <h3>{available_rooms_count}</h3>
                            <p>Available Rooms</p>
                        </div>
                        <div class="col-md-6">
                            <h3>{current_bookings}</h3>
                            <p>Current Bookings</p>
                        </div>
                    </div>
                </div>
                <h1 class="text-center mb-4">Receptionist Dashboard</h1>
                <div class="row">
                    <div class="col-md-4">
                        <div class="card dashboard-card">
                            <div class="card-body text-center">
                                <h5 class="card-title">Check-in Guest</h5>
                                <p class="card-text">Register new guests.</p>
                                <a href="/check_in" class="btn btn-success">Check-in</a>
                            </div>
                        </div>
                    </div>
                    <div class="col-md-4">
                        <div class="card dashboard-card">
                            <div class="card-body text-center">
                                <h5 class="card-title">Check-out Guest</h5>
                                <p class="card-text">Process guest departures.</p>
                                <a href="/check_out" class="btn btn-warning">Check-out</a>
                            </div>
                        </div>
                    </div>
                    <div class="col-md-4">
                        <div class="card dashboard-card">
                            <div class="card-body text-center">
                                <h5 class="card-title">View Bookings</h5>
                                <p class="card-text">See current bookings.</p>
                                <a href="/view_bookings" class="btn btn-info">View</a>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
        </body>
        </html>
        ''', username=username)

# ... (update other routes similarly with professional styling)

@app.route('/manage_rooms', methods=['GET', 'POST'])
def manage_rooms():
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    message = None
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            room_number = request.form['room_number']
            room_type = request.form['room_type']
            price = float(request.form['price'])
            facilities = request.form['facilities'].split(',')
            facilities = [f.strip() for f in facilities]
            room = Room(room_number, room_type, price, facilities)
            rooms.append(room)
            save_data()
            message = "Room added successfully!"
        elif action == 'update_status':
            room_number = request.form['room_number']
            status = request.form['status']
            for room in rooms:
                if room.room_number == room_number:
                    room.status = status
                    save_data()
                    message = "Status updated!"
                    break
    room_list = ''.join([f'<tr><td>{r.room_number}</td><td>{r.room_type}</td><td>${r.price}</td><td>{r.status}</td><td>{", ".join(r.facilities)}</td></tr>' for r in rooms])
    return render_template_string(f'''
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Manage Rooms - Skyline Residency</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body>
        <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
            <div class="container">
                <a class="navbar-brand" href="#">Skyline Residency</a>
                <div class="navbar-nav ms-auto">
                    <a class="nav-link" href="/dashboard">Dashboard</a>
                    <a class="nav-link" href="/logout">Logout</a>
                </div>
            </div>
        </nav>
        <div class="container mt-5">
            <h1>Manage Rooms</h1>
            {f'<div class="alert alert-success">{message}</div>' if message else ''}
            <h2>Room List</h2>
            <table class="table table-striped">
                <thead>
                    <tr>
                        <th>Number</th>
                        <th>Type</th>
                        <th>Price</th>
                        <th>Status</th>
                        <th>Facilities</th>
                    </tr>
                </thead>
                <tbody>
                    {room_list}
                </tbody>
            </table>
            <h2>Add Room</h2>
            <form method="post" class="mb-4">
                <input type="hidden" name="action" value="add">
                <div class="row">
                    <div class="col-md-3">
                        <input type="text" class="form-control" name="room_number" placeholder="Room Number" required>
                    </div>
                    <div class="col-md-3">
                        <select class="form-control" name="room_type" required>
                            <option>Single</option>
                            <option>Double</option>
                            <option>Deluxe</option>
                            <option>Suite</option>
                        </select>
                    </div>
                    <div class="col-md-3">
                        <input type="number" step="0.01" class="form-control" name="price" placeholder="Price" required>
                    </div>
                    <div class="col-md-3">
                        <input type="text" class="form-control" name="facilities" placeholder="Facilities (comma separated)" required>
                    </div>
                </div>
                <button type="submit" class="btn btn-primary mt-2">Add Room</button>
            </form>
            <h2>Update Status</h2>
            <form method="post">
                <input type="hidden" name="action" value="update_status">
                <div class="row">
                    <div class="col-md-6">
                        <input type="text" class="form-control" name="room_number" placeholder="Room Number" required>
                    </div>
                    <div class="col-md-6">
                        <select class="form-control" name="status" required>
                            <option>Available</option>
                            <option>Booked</option>
                        </select>
                    </div>
                </div>
                <button type="submit" class="btn btn-warning mt-2">Update Status</button>
            </form>
        </div>
        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    </body>
    </html>
    ''')

# Similarly update check_in, check_out, view_bookings with professional styling

@app.route('/check_in', methods=['GET', 'POST'])
def check_in():
    if session.get('role') not in ['receptionist', 'staff']:
        return redirect(url_for('login'))
    message = None
    if request.method == 'POST':
        guest_name = request.form['guest_name']
        room_number = request.form['room_number']
        check_in_date = request.form['check_in_date']
        check_out_date = request.form['check_out_date']
        for room in rooms:
            if room.room_number == room_number and room.status == 'Available':
                booking = Booking(guest_name, room_number, check_in_date, check_out_date)
                bookings.append(booking)
                room.status = 'Booked'
                save_data()
                message = "Guest checked in successfully!"
                break
        else:
            message = "Room not available."
    available_rooms = [r for r in rooms if r.status == 'Available']
    room_options = ''.join([f'<option value="{r.room_number}">{r.room_number} - {r.room_type} - ${r.price}</option>' for r in available_rooms])
    return render_template_string(f'''
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Check-in - Skyline Residency</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body>
        <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
            <div class="container">
                <a class="navbar-brand" href="#">Skyline Residency</a>
                <div class="navbar-nav ms-auto">
                    <a class="nav-link" href="/dashboard">Dashboard</a>
                    <a class="nav-link" href="/logout">Logout</a>
                </div>
            </div>
        </nav>
        <div class="container mt-5">
            <h1>Check-in Guest</h1>
            {f'<div class="alert alert-success">{message}</div>' if message else ''}
            <form method="post" class="row g-3">
                <div class="col-md-6">
                    <label for="guest_name" class="form-label">Guest Name</label>
                    <input type="text" class="form-control" id="guest_name" name="guest_name" required>
                </div>
                <div class="col-md-6">
                    <label for="room_number" class="form-label">Room</label>
                    <select class="form-control" id="room_number" name="room_number" required>
                        {room_options}
                    </select>
                </div>
                <div class="col-md-6">
                    <label for="check_in_date" class="form-label">Check-in Date</label>
                    <input type="date" class="form-control" id="check_in_date" name="check_in_date" required>
                </div>
                <div class="col-md-6">
                    <label for="check_out_date" class="form-label">Check-out Date</label>
                    <input type="date" class="form-control" id="check_out_date" name="check_out_date" required>
                </div>
                <div class="col-12">
                    <button type="submit" class="btn btn-success">Check-in</button>
                </div>
            </form>
        </div>
        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    </body>
    </html>
    ''')

@app.route('/check_out', methods=['GET', 'POST'])
def check_out():
    if session.get('role') not in ['receptionist', 'staff']:
        return redirect(url_for('login'))
    message = None
    if request.method == 'POST':
        room_number = request.form['room_number']
        for room in rooms:
            if room.room_number == room_number and room.status == 'Booked':
                room.status = 'Available'
                bookings[:] = [b for b in bookings if b.room_number != room_number]
                save_data()
                message = "Guest checked out successfully!"
                break
        else:
            message = "Room not found or not booked."
    booked_rooms = [r for r in rooms if r.status == 'Booked']
    room_options = ''.join([f'<option value="{r.room_number}">{r.room_number}</option>' for r in booked_rooms])
    return render_template_string(f'''
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Check-out - Skyline Residency</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body>
        <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
            <div class="container">
                <a class="navbar-brand" href="#">Skyline Residency</a>
                <div class="navbar-nav ms-auto">
                    <a class="nav-link" href="/dashboard">Dashboard</a>
                    <a class="nav-link" href="/logout">Logout</a>
                </div>
            </div>
        </nav>
        <div class="container mt-5">
            <h1>Check-out Guest</h1>
            {f'<div class="alert alert-success">{message}</div>' if message else ''}
            <form method="post">
                <div class="mb-3">
                    <label for="room_number" class="form-label">Room</label>
                    <select class="form-control" id="room_number" name="room_number" required>
                        {room_options}
                    </select>
                </div>
                <button type="submit" class="btn btn-warning">Check-out</button>
            </form>
        </div>
        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    </body>
    </html>
    ''')

@app.route('/view_bookings')
def view_bookings():
    if session.get('role') not in ['receptionist', 'staff']:
        return redirect(url_for('login'))
    booking_list = ''.join([f'<tr><td>{b.guest_name}</td><td>{b.room_number}</td><td>{b.check_in_date}</td><td>{b.check_out_date}</td></tr>' for b in bookings])
    return render_template_string(f'''
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>View Bookings - Skyline Residency</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body>
        <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
            <div class="container">
                <a class="navbar-brand" href="#">Skyline Residency</a>
                <div class="navbar-nav ms-auto">
                    <a class="nav-link" href="/dashboard">Dashboard</a>
                    <a class="nav-link" href="/logout">Logout</a>
                </div>
            </div>
        </nav>
        <div class="container mt-5">
            <h1>Current Bookings</h1>
            <table class="table table-striped">
                <thead>
                    <tr>
                        <th>Guest Name</th>
                        <th>Room Number</th>
                        <th>Check-in Date</th>
                        <th>Check-out Date</th>
                    </tr>
                </thead>
                <tbody>
                    {booking_list}
                </tbody>
            </table>
        </div>
        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    </body>
    </html>
    ''')

@app.route('/manage_guests', methods=['GET', 'POST'])
def manage_guests():
    if session.get('role') not in ['receptionist', 'staff']:
        return redirect(url_for('login'))
    message = None
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            name = request.form['name']
            contact = request.form['contact']
            email = request.form['email']
            preferences = request.form['preferences'].split(',')
            preferences = [p.strip() for p in preferences]
            address = request.form.get('address', '')
            nationality = request.form.get('nationality', '')
            guest = Guest(name, contact, email, preferences, address, nationality)
            guests.append(guest)
            save_data()
            message = "Guest added successfully!"
    guest_list = ''.join([f'<tr><td>{g.name}</td><td>{g.contact}</td><td>{g.email}</td><td>{", ".join(g.preferences)}</td><td>{g.address}</td><td>{g.nationality}</td><td>{g.loyalty_points}</td></tr>' for g in guests])
    return render_template_string(f'''
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Manage Guests - Skyline Residency</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body>
        <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
            <div class="container">
                <a class="navbar-brand" href="#">Skyline Residency</a>
                <div class="navbar-nav ms-auto">
                    <a class="nav-link" href="/dashboard">Dashboard</a>
                    <a class="nav-link" href="/logout">Logout</a>
                </div>
            </div>
        </nav>
        <div class="container mt-5">
            <h1>Manage Guests</h1>
            <p class="lead">Handle guest information, preferences, and loyalty programs. Add new guests, view their details, and track their stay history for better service.</p>
            {f'<div class="alert alert-success">{message}</div>' if message else ''}
            <h2>Add Guest</h2>
            <form method="post" class="mb-4">
                <input type="hidden" name="action" value="add">
                <div class="row">
                    <div class="col-md-3">
                        <input type="text" class="form-control" name="name" placeholder="Name" required>
                    </div>
                    <div class="col-md-3">
                        <input type="text" class="form-control" name="contact" placeholder="Contact" required>
                    </div>
                    <div class="col-md-3">
                        <input type="email" class="form-control" name="email" placeholder="Email" required>
                    </div>
                    <div class="col-md-3">
                        <input type="text" class="form-control" name="preferences" placeholder="Preferences (comma separated)" required>
                    </div>
                </div>
                <div class="row mt-2">
                    <div class="col-md-6">
                        <input type="text" class="form-control" name="address" placeholder="Address">
                    </div>
                    <div class="col-md-6">
                        <input type="text" class="form-control" name="nationality" placeholder="Nationality">
                    </div>
                </div>
                <button type="submit" class="btn btn-primary mt-2">Add Guest</button>
            </form>
            <h2>Guest List</h2>
            <table class="table table-striped">
                <thead>
                    <tr>
                        <th>Name</th>
                        <th>Contact</th>
                        <th>Email</th>
                        <th>Preferences</th>
                        <th>Address</th>
                        <th>Nationality</th>
                        <th>Loyalty Points</th>
                    </tr>
                </thead>
                <tbody>
                    {guest_list}
                </tbody>
            </table>
        </div>
        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    </body>
    </html>
    ''')

@app.route('/feedback', methods=['GET', 'POST'])
def feedback():
    if session.get('role') not in ['receptionist', 'staff']:
        return redirect(url_for('login'))
    message = None
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            guest_name = request.form['guest_name']
            rating = int(request.form['rating'])
            comments = request.form['comments']
            from datetime import date
            feedback = Feedback(guest_name, rating, comments, str(date.today()))
            feedbacks.append(feedback)
            save_data()
            message = "Feedback added successfully!"
    feedback_list = ''.join([f'<tr><td>{f.guest_name}</td><td>{f.rating}/5</td><td>{f.comments}</td><td>{f.date}</td></tr>' for f in feedbacks])
    return render_template_string(f'''
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Feedback - Skyline Residency</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body>
        <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
            <div class="container">
                <a class="navbar-brand" href="#">Skyline Residency</a>
                <div class="navbar-nav ms-auto">
                    <a class="nav-link" href="/dashboard">Dashboard</a>
                    <a class="nav-link" href="/logout">Logout</a>
                </div>
            </div>
        </nav>
        <div class="container mt-5">
            <h1>Guest Feedback</h1>
            {f'<div class="alert alert-success">{message}</div>' if message else ''}
            <h2>Add Feedback</h2>
            <form method="post" class="mb-4">
                <input type="hidden" name="action" value="add">
                <div class="row">
                    <div class="col-md-4">
                        <input type="text" class="form-control" name="guest_name" placeholder="Guest Name" required>
                    </div>
                    <div class="col-md-4">
                        <select class="form-control" name="rating" required>
                            <option value="1">1 Star</option>
                            <option value="2">2 Stars</option>
                            <option value="3">3 Stars</option>
                            <option value="4">4 Stars</option>
                            <option value="5">5 Stars</option>
                        </select>
                    </div>
                    <div class="col-md-4">
                        <input type="text" class="form-control" name="comments" placeholder="Comments" required>
                    </div>
                </div>
                <button type="submit" class="btn btn-primary mt-2">Add Feedback</button>
            </form>
            <h2>Feedback List</h2>
            <table class="table table-striped">
                <thead>
                    <tr>
                        <th>Guest Name</th>
                        <th>Rating</th>
                        <th>Comments</th>
                        <th>Date</th>
                    </tr>
                </thead>
                <tbody>
                    {feedback_list}
                </tbody>
            </table>
        </div>
        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    </body>
    </html>
    ''')

if __name__ == '__main__':
    app.run(debug=True)