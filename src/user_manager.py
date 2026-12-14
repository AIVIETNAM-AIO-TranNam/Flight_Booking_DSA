import csv
import os
from src.models import HashTable


class UserManagerModule:
    def __init__(self, filepath="data/users.csv"):
        self.users_table = HashTable(capacity=1009)
        self.current_user = None
        self.filepath = filepath

    def load_users_from_file(self, filepath=None):
        target_path = filepath or self.filepath
        try:
            with open(target_path, "r", encoding="utf-8", newline="") as f:
                reader = csv.reader(f)
                for row in reader:
                    if not row or row[0].strip().lower() == "username":
                        continue
                    if len(row) >= 3:
                        username = row[0].strip()
                        password = row[1].strip()
                        role = row[2].strip()
                        self.users_table.insert(
                            username,
                            {"password": password, "role": role}
                        )
        except FileNotFoundError:
            pass

    def register_user(self, username, password, role="customer"):
        username = username.strip()
        if not username or not password:
            return False, "Username and password cannot be empty!"
        if self.users_table.get(username):
            return False, "Username already exists!"

        self.users_table.insert(username, {"password": password, "role": role})
        file_exists = os.path.exists(self.filepath) and os.path.getsize(self.filepath) > 0
        with open(self.filepath, "a", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(["username", "password", "role"])
            writer.writerow([username, password, role])
        return True, "Registration successful!"

    def authenticate_user(self, username, password):
        username = username.strip()
        user_data = self.users_table.get(username)
        if user_data and user_data["password"] == password:
            self.current_user = {"username": username, "role": user_data["role"]}
            return True, "Login successful!"
        return False, "Invalid username or password!"