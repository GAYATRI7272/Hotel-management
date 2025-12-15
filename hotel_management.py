"""
Hotel Management System - Skyline Residency
Login System for Admin and Receptionist/Staff
"""

import json
import os

class User:
    def __init__(self, username, password, role):
        self.username = username
        self.password = password
        self.role = role

class Room:
    def __init__(self, room_number, room_type, price, facilities):
        self.room_number = room_number
        self.room_type = room_type
        self.price = price
        self.facilities = facilities  # List of facilities
        self.status = "Available"  # Available or Booked

class Booking:
    def __init__(self, guest_name, room_number, check_in_date, check_out_date):
        self.guest_name = guest_name
        self.room_number = room_number
        self.check_in_date = check_in_date
        self.check_out_date = check_out_date

# Predefined users
users = [
    User("admin", "admin123", "admin"),
    User("receptionist", "recep123", "receptionist"),
    User("staff", "staff123", "staff")
]

# Lists to store rooms and bookings
rooms = []
bookings = []

def save_data():
    with open('rooms.json', 'w') as f:
        json.dump([room.__dict__ for room in rooms], f)
    with open('bookings.json', 'w') as f:
        json.dump([booking.__dict__ for booking in bookings], f)

def load_data():
    global rooms, bookings
    if os.path.exists('rooms.json'):
        with open('rooms.json', 'r') as f:
            rooms_data = json.load(f)
            rooms = [Room(**data) for data in rooms_data]
    if os.path.exists('bookings.json'):
        with open('bookings.json', 'r') as f:
            bookings_data = json.load(f)
            bookings = [Booking(**data) for data in bookings_data]

def login():
    print("Welcome to Skyline Residency")
    print("Login System")
    while True:
        username = input("Enter username (or 'exit' to quit): ")
        if username.lower() == 'exit':
            return None
        password = input("Enter password: ")

        for user in users:
            if user.username == username and user.password == password:
                print(f"Login successful! Welcome {user.role.capitalize()}")
                return user.role
        print("Invalid credentials. Please try again.")

def add_room():
    room_number = input("Enter room number: ")
    room_type = input("Enter room type (Single/Double/Deluxe/Suite): ")
    price = float(input("Enter room price: "))
    facilities_input = input("Enter facilities (comma separated, e.g., AC,WiFi,TV): ")
    facilities = [f.strip() for f in facilities_input.split(',')]
    room = Room(room_number, room_type, price, facilities)
    rooms.append(room)
    save_data()
    print("Room added successfully!")

def update_room_status():
    room_number = input("Enter room number to update: ")
    for room in rooms:
        if room.room_number == room_number:
            new_status = input("Enter new status (Available/Booked): ")
            room.status = new_status
            save_data()
            print("Room status updated!")
            return
    print("Room not found.")

def view_rooms():
    if not rooms:
        print("No rooms available.")
        return
    print("Room List:")
    for room in rooms:
        print(f"Number: {room.room_number}, Type: {room.room_type}, Price: {room.price}, Status: {room.status}, Facilities: {', '.join(room.facilities)}")

def edit_room():
    room_number = input("Enter room number to edit: ")
    for room in rooms:
        if room.room_number == room_number:
            print(f"Current details: Type: {room.room_type}, Price: {room.price}, Facilities: {', '.join(room.facilities)}")
            room_type = input("Enter new room type (or press enter to keep): ")
            if room_type:
                room.room_type = room_type
            price_input = input("Enter new price (or press enter to keep): ")
            if price_input:
                room.price = float(price_input)
            facilities_input = input("Enter new facilities (comma separated, or press enter to keep): ")
            if facilities_input:
                room.facilities = [f.strip() for f in facilities_input.split(',')]
            save_data()
            print("Room updated successfully!")
            return
    print("Room not found.")

def delete_room():
    room_number = input("Enter room number to delete: ")
    for i, room in enumerate(rooms):
        if room.room_number == room_number:
            if room.status == "Booked":
                print("Cannot delete a booked room.")
                return
            del rooms[i]
            save_data()
            print("Room deleted successfully!")
            return
    print("Room not found.")

def check_in_guest():
    guest_name = input("Enter guest name: ")
    available_rooms = [room for room in rooms if room.status == "Available"]
    if not available_rooms:
        print("No available rooms.")
        return
    print("Available Rooms:")
    for room in available_rooms:
        print(f"Number: {room.room_number}, Type: {room.room_type}, Price: {room.price}")
    room_number = input("Enter room number to book: ")
    for room in available_rooms:
        if room.room_number == room_number:
            check_in_date = input("Enter check-in date (YYYY-MM-DD): ")
            check_out_date = input("Enter check-out date (YYYY-MM-DD): ")
            booking = Booking(guest_name, room_number, check_in_date, check_out_date)
            bookings.append(booking)
            room.status = "Booked"
            save_data()
            print("Guest checked in successfully!")
            return
    print("Room not available or not found.")

def check_out_guest():
    booked_rooms = [room for room in rooms if room.status == "Booked"]
    if not booked_rooms:
        print("No booked rooms.")
        return
    print("Booked Rooms:")
    for room in booked_rooms:
        booking = next((b for b in bookings if b.room_number == room.room_number), None)
        guest = booking.guest_name if booking else "Unknown"
        print(f"Number: {room.room_number}, Guest: {guest}")
    room_number = input("Enter room number to check out: ")
    for room in booked_rooms:
        if room.room_number == room_number:
            room.status = "Available"
            bookings[:] = [b for b in bookings if b.room_number != room_number]
            save_data()
            print("Guest checked out successfully!")
            return
    print("Room not booked or not found.")

def admin_menu():
    while True:
        print("\nAdmin Menu:")
        print("1. Manage Rooms")
        print("2. View Reports")
        print("3. Logout")
        choice = input("Enter choice: ")
        if choice == "1":
            room_management()
        elif choice == "2":
            print("Reports not implemented yet.")
        elif choice == "3":
            return False
        else:
            print("Invalid choice.")
    return True

def room_management():
    while True:
        print("\nRoom Management:")
        print("1. Add Room")
        print("2. View Rooms")
        print("3. Edit Room")
        print("4. Delete Room")
        print("5. Update Room Status")
        print("6. Back to Admin Menu")
        choice = input("Enter choice: ")
        if choice == "1":
            add_room()
        elif choice == "2":
            view_rooms()
        elif choice == "3":
            edit_room()
        elif choice == "4":
            delete_room()
        elif choice == "5":
            update_room_status()
        elif choice == "6":
            break
        else:
            print("Invalid choice.")

def receptionist_menu():
    while True:
        print("\nReceptionist Menu:")
        print("1. Check-in Guest")
        print("2. Check-out Guest")
        print("3. View Bookings")
        print("4. Logout")
        choice = input("Enter choice: ")
        if choice == "1":
            check_in_guest()
        elif choice == "2":
            check_out_guest()
        elif choice == "3":
            view_bookings()
        elif choice == "4":
            return False
        else:
            print("Invalid choice.")
    return True

def view_bookings():
    if not bookings:
        print("No bookings.")
        return
    print("Current Bookings:")
    for booking in bookings:
        print(f"Guest: {booking.guest_name}, Room: {booking.room_number}, Check-in: {booking.check_in_date}, Check-out: {booking.check_out_date}")

def main():
    load_data()
    while True:
        role = login()
        if role == "exit":
            break
        elif role == "admin":
            while admin_menu():
                pass
        elif role in ["receptionist", "staff"]:
            while receptionist_menu():
                pass
        else:
            continue
        break  # Exit after logout

if __name__ == "__main__":
    main()
