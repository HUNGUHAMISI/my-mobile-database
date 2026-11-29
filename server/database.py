import os
import uuid
from datetime import datetime, timezone

from ZODB import DB
from ZODB.FileStorage import FileStorage
from persistent.mapping import PersistentMapping


class StudentStore:
    """ZODB repository for student records and student login accounts."""

    def __init__(self, filename):
        self.filename = os.path.abspath(filename)
        os.makedirs(os.path.dirname(self.filename), exist_ok=True)
        self.storage = FileStorage(self.filename)
        self.db = DB(self.storage)
        self.connection = self.db.open()
        self.transaction_manager = self.connection.transaction_manager

        root = self.connection.root()
        changed = False
        if "students" not in root:
            root["students"] = PersistentMapping()
            changed = True
        if "users" not in root:
            root["users"] = PersistentMapping()
            changed = True
        if changed:
            self.transaction_manager.commit()

    def all_students(self):
        records = [dict(item) for item in self.connection.root()["students"].values()]
        return sorted(records, key=lambda x: x.get("full_name", "").casefold())

    def get_student(self, student_id):
        record = self.connection.root()["students"].get(student_id)
        return dict(record) if record else None

    def get_student_by_number(self, student_no):
        number = student_no.strip().casefold()
        for record in self.connection.root()["students"].values():
            if record.get("student_no", "").strip().casefold() == number:
                return dict(record)
        return None

    def add_student(self, data):
        students = self.connection.root()["students"]
        number = data["student_no"].strip().casefold()
        for record in students.values():
            if record.get("student_no", "").strip().casefold() == number:
                raise ValueError("That student number already exists.")
        student_id = str(uuid.uuid4())
        record = dict(data)
        record.update({
            "id": student_id,
            "created_at": datetime.now(timezone.utc).isoformat()
        })
        students[student_id] = PersistentMapping(record)
        self.transaction_manager.commit()
        return student_id

    def update_student(self, student_id, data):
        root = self.connection.root()
        students = root["students"]
        users = root["users"]
        if student_id not in students:
            raise ValueError("Student record no longer exists.")

        new_number = data["student_no"].strip()
        new_key = new_number.casefold()
        old_record = students[student_id]
        old_number = old_record.get("student_no", "").strip()
        old_key = old_number.casefold()

        for key, item in students.items():
            if key != student_id and item.get("student_no", "").strip().casefold() == new_key:
                raise ValueError("That student number already exists.")

        old_account = users.get(old_key)
        new_account = users.get(new_key)
        if old_key != new_key and old_account and new_account:
            raise ValueError("The new student number is already linked to another account.")

        for key, value in data.items():
            old_record[key] = value

        if old_account:
            if old_key != new_key:
                users.pop(old_key, None)
                users[new_key] = old_account
            users[new_key]["student_no"] = new_number
            users[new_key]["email"] = data.get("email", "").strip().lower()

        self.transaction_manager.commit()

    def delete_student(self, student_id):
        root = self.connection.root()
        student = root["students"].pop(student_id, None)
        if student:
            number = student.get("student_no", "").strip().casefold()
            root["users"].pop(number, None)
        self.transaction_manager.commit()

    def register_student_account(self, student_no, email, password_hash):
        student_no = student_no.strip()
        email = email.strip().lower()
        account_key = student_no.casefold()
        root = self.connection.root()
        students = root["students"]
        users = root["users"]

        student = None
        for record in students.values():
            if record.get("student_no", "").strip().casefold() == account_key:
                student = record
                break
        if not student:
            raise ValueError("Student number was not found. Contact the administrator.")

        registered_email = student.get("email", "").strip().lower()
        if not registered_email:
            raise ValueError("Your student email has not been registered by the administrator.")
        if registered_email != email:
            raise ValueError("Email does not match the student record.")
        if account_key in users:
            raise ValueError("An account already exists for this student number.")
        for account in users.values():
            if account.get("email", "").strip().lower() == email:
                raise ValueError("This email is already registered.")

        users[account_key] = PersistentMapping({
            "id": str(uuid.uuid4()),
            "student_no": student_no,
            "email": email,
            "password_hash": password_hash,
            "role": "student",
            "created_at": datetime.now(timezone.utc).isoformat()
        })
        self.transaction_manager.commit()

    def get_user_by_login(self, login_value):
        value = login_value.strip().casefold()
        for account in self.connection.root()["users"].values():
            number = account.get("student_no", "").strip().casefold()
            email = account.get("email", "").strip().casefold()
            if value == number or value == email:
                return dict(account)
        return None

    def get_user_by_student_number(self, student_no):
        account = self.connection.root()["users"].get(student_no.strip().casefold())
        return dict(account) if account else None

    def close(self):
        if self.connection is not None:
            self.connection.close()
        if self.db is not None:
            self.db.close()
        if self.storage is not None:
            self.storage.close()
