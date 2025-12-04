from collections import UserDict
from datetime import datetime, timedelta
import pickle

# ------------------ Класи для адресної книги ------------------
class Field:
    def __init__(self, value):
        self.value = value

class Name(Field):
    pass

class Phone(Field):
    def __init__(self, value):
        if not value.isdigit() or len(value) != 10:
            raise ValueError("Phone must be 10 digits")
        super().__init__(value)

class Birthday(Field):
    def __init__(self, value):
        try:
            datetime.strptime(value, "%d.%m.%Y")
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")
        super().__init__(value)

class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone):
        self.phones.append(Phone(phone))

    def change_phone(self, old_phone, new_phone):
        for i, p in enumerate(self.phones):
            if p.value == old_phone:
                self.phones[i] = Phone(new_phone)
                return
        raise ValueError("Old phone not found")

    def add_birthday(self, birthday):
        self.birthday = Birthday(birthday)

    def days_to_birthday(self):
        if not self.birthday:
            return None
        bday_date = datetime.strptime(self.birthday.value, "%d.%m.%Y").date()
        today = datetime.now().date()
        next_bday = bday_date.replace(year=today.year)
        if next_bday < today:
            next_bday = next_bday.replace(year=today.year + 1)
        return (next_bday - today).days

class AddressBook(UserDict):
    def add_record(self, record: Record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

    def get_upcoming_birthdays(self, days=7):
        today = datetime.now().date()
        upcoming = []
        for record in self.data.values():
            if not record.birthday:
                continue
            bday_date = datetime.strptime(record.birthday.value, "%d.%m.%Y").date()
            next_bday = bday_date.replace(year=today.year)
            if next_bday < today:
                next_bday = next_bday.replace(year=today.year + 1)
            delta_days = (next_bday - today).days
            if 0 <= delta_days <= days:
                # переносимо на понеділок якщо вихідний
                weekday = next_bday.weekday()
                if weekday >= 5:
                    next_bday += timedelta(days=7-weekday)
                upcoming.append({"name": record.name.value, "birthday": next_bday.strftime("%d.%m.%Y")})
        return upcoming

# ------------------ Декоратор ------------------
def input_error(func):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as ve:
            return f"Error: {ve}"
        except KeyError:
            return "Contact not found."
        except IndexError:
            return "Enter user name."
        except AttributeError:
            return "Contact not found."
    return inner

# ------------------ Команди ------------------
@input_error
def add_contact(args, book: AddressBook):
    name, phone = args[:2]
    record = book.find(name)
    message = "Contact updated."
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."
    if phone:
        record.add_phone(phone)
    return message

@input_error
def change_contact(args, book: AddressBook):
    name, old_phone, new_phone = args[:3]
    record = book.find(name)
    record.change_phone(old_phone, new_phone)
    return "Phone updated."

@input_error
def show_phone(args, book: AddressBook):
    name = args[0]
    record = book.find(name)
    if not record.phones:
        return "No phones for this contact."
    return ", ".join(p.value for p in record.phones)

@input_error
def show_all(args, book: AddressBook):
    if not book.data:
        return "No contacts yet."
    result = []
    for record in book.data.values():
        phones = ", ".join(p.value for p in record.phones) if record.phones else "No phones"
        bday = record.birthday.value if record.birthday else "No birthday"
        result.append(f"{record.name.value}: {phones}; Birthday: {bday}")
    return "\n".join(result)

@input_error
def add_birthday(args, book: AddressBook):
    name, bday = args[:2]
    record = book.find(name)
    record.add_birthday(bday)
    return f"Birthday added for {name}."

@input_error
def show_birthday(args, book: AddressBook):
    name = args[0]
    record = book.find(name)
    if record.birthday:
        return record.birthday.value
    return "No birthday set."

@input_error
def birthdays(args, book: AddressBook):
    upcoming = book.get_upcoming_birthdays()
    if not upcoming:
        return "No upcoming birthdays."
    return "\n".join(f"{item['name']}: {item['birthday']}" for item in upcoming)

# ------------------ Парсер ------------------
def parse_input(user_input):
    cmd, *args = user_input.split()
    return cmd.strip().lower(), args

# ------------------ Збереження та завантаження ------------------
def save_data(book, filename="addressbook.pkl"):
    with open(filename, "wb") as f:
        pickle.dump(book, f)

def load_data(filename="addressbook.pkl"):
    try:
        with open(filename, "rb") as f:
            return pickle.load(f)
    except FileNotFoundError:
        return AddressBook()

# ------------------ Основна функція ------------------
def main():
    book = load_data()  # Завантажуємо книгу з файлу
    print("Welcome to the assistant bot!")

    while True:
        user_input = input("Enter a command: ")
        if not user_input.strip():
            continue

        command, args = parse_input(user_input)

        if command in ["exit", "close"]:
            save_data(book)  # Зберігаємо перед виходом
            print("Good bye!")
            break
        elif command == "hello":
            print("How can I help you?")
        elif command == "add":
            print(add_contact(args, book))
        elif command == "change":
            print(change_contact(args, book))
        elif command == "phone":
            print(show_phone(args, book))
        elif command == "all":
            print(show_all(args, book))
        elif command == "add-birthday":
            print(add_birthday(args, book))
        elif command == "show-birthday":
            print(show_birthday(args, book))
        elif command == "birthdays":
            print(birthdays(args, book))
        else:
            print("Invalid command.")

if __name__ == "__main__":
    main()
