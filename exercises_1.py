from collections import UserDict
from datetime import datetime, timedelta
import pickle


# Базовий клас для всіх полів
class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)


# Клас для імені контакту
class Name(Field):
    pass


# Клас для номера телефону
class Phone(Field):

    def __init__(self, value):

        # Перевірка:
        # номер повинен містити тільки цифри
        # та мати довжину 10 символів
        if not value.isdigit() or len(value) != 10:
            raise ValueError("Phone number must contain 10 digits")

        # Виклик конструктора батьківського класу
        super().__init__(value)


# Клас для дня народження
class Birthday(Field):

    def __init__(self, value):

        try:
            # Перетворюємо рядок у дату
            birthday_date = datetime.strptime(value, "%d.%m.%Y").date()

            # Викликаємо конструктор батьківського класу
            super().__init__(birthday_date)

        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")


# Клас одного контакту
class Record:

    def __init__(self, name):

        # Ім'я контакту
        self.name = Name(name)

        # Список телефонів
        self.phones = []

        # День народження
        self.birthday = None

    # Додавання телефону
    def add_phone(self, phone_number):

        phone = Phone(phone_number)

        self.phones.append(phone)

    # Видалення телефону
    def remove_phone(self, phone_number):

        for phone in self.phones:

            if phone.value == phone_number:
                self.phones.remove(phone)
                return

        raise ValueError("Phone number not found")

    # Редагування телефону
    def edit_phone(self, old_number, new_number):

        # Шукаємо старий номер
        phone = self.find_phone(old_number)

        # Якщо номер знайдено
        if phone:

            # Перевіряємо новий номер
            new_phone = Phone(new_number)

            # Замінюємо значення
            phone.value = new_phone.value

        else:
            raise ValueError("Phone number not found")

    # Пошук телефону
    def find_phone(self, phone_number):

        for phone in self.phones:

            if phone.value == phone_number:
                return phone

        return None

    # Додавання дня народження
    def add_birthday(self, birthday):

        self.birthday = Birthday(birthday)

    # Виведення контакту
    def __str__(self):

        # Об'єднуємо всі телефони через ;
        phones = "; ".join(phone.value for phone in self.phones)

        # Якщо день народження є
        birthday = ""

        if self.birthday:
            birthday = (
                f", birthday: "
                f"{self.birthday.value.strftime('%d.%m.%Y')}"
            )

        return (
            f"Contact name: {self.name.value}, "
            f"phones: {phones}{birthday}"
        )


# Клас адресної книги
class AddressBook(UserDict):

    # Додавання запису
    def add_record(self, record):

        self.data[record.name.value] = record

    # Пошук запису
    def find(self, name):

        return self.data.get(name)

    # Видалення запису
    def delete(self, name):

        if name in self.data:
            del self.data[name]

    # Список днів народження на наступний тиждень
    def get_upcoming_birthdays(self):

        # Список майбутніх привітань
        upcoming_birthdays = []

        # Поточна дата
        today = datetime.today().date()

        # Дата через 7 днів
        end_date = today + timedelta(days=7)

        # Перебираємо всі контакти
        for record in self.data.values():

            # Пропускаємо контакти без дня народження
            if not record.birthday:
                continue

            # Отримуємо дату народження
            birthday = record.birthday.value

            # День народження у поточному році
            birthday_this_year = birthday.replace(year=today.year)

            # Якщо день народження вже був —
            # беремо наступний рік
            if birthday_this_year < today:
                birthday_this_year = birthday_this_year.replace(
                    year=today.year + 1
                )

            # Перевірка:
            # чи входить дата у наступні 7 днів
            if today <= birthday_this_year <= end_date:

                # Якщо день народження припадає
                # на вихідний — переносимо на понеділок
                if birthday_this_year.weekday() >= 5:

                    days_to_monday = 7 - birthday_this_year.weekday()

                    congratulation_date = (
                        birthday_this_year +
                        timedelta(days=days_to_monday)
                    )

                else:
                    congratulation_date = birthday_this_year

                # Додаємо у список
                upcoming_birthdays.append({
                    "name": record.name.value,
                    "congratulation_date":
                        congratulation_date.strftime("%d.%m.%Y")
                })

        return upcoming_birthdays

# Збереження адресної книги у файл
def save_data(book, filename="addressbook.pkl"):

    # Відкриваємо файл у режимі запису байтів
    with open(filename, "wb") as file:

        # Серіалізуємо об'єкт book у файл
        pickle.dump(book, file)


# Завантаження адресної книги з файлу
def load_data(filename="addressbook.pkl"):

    try:
        # Відкриваємо файл у режимі читання байтів
        with open(filename, "rb") as file:

            # Десеріалізуємо об'єкт із файлу
            return pickle.load(file)

    # Якщо файл ще не існує
    except FileNotFoundError:

        # Повертаємо нову порожню книгу
        return AddressBook()

# Декоратор для обробки помилок
def input_error(func):

    def inner(*args, **kwargs):

        try:
            return func(*args, **kwargs)

        except ValueError as error:
            return str(error)

        except KeyError:
            return "Contact not found."

        except IndexError:
            return "Enter the argument for the command."

    return inner


# Розбір введеної команди
def parse_input(user_input):

    cmd, *args = user_input.split()

    return cmd.lower(), args


# Команда add
@input_error
def add_contact(args, book):

    # Отримуємо ім'я та телефон
    name, phone = args

    # Шукаємо контакт
    record = book.find(name)

    # Якщо контакту немає —
    # створюємо новий
    if record is None:

        record = Record(name)

        book.add_record(record)

        message = "Contact added."

    else:
        message = "Contact updated."

    # Додаємо телефон
    record.add_phone(phone)

    return message


# Команда change
@input_error
def change_contact(args, book):

    # Ім'я, старий та новий номер
    name, old_phone, new_phone = args

    # Шукаємо контакт
    record = book.find(name)

    if record is None:
        raise KeyError

    # Змінюємо номер
    record.edit_phone(old_phone, new_phone)

    return "Contact updated."


# Команда phone
@input_error
def show_phone(args, book):

    # Отримуємо ім'я
    name = args[0]

    # Шукаємо контакт
    record = book.find(name)

    if record is None:
        raise KeyError

    # Повертаємо всі телефони
    return "; ".join(phone.value for phone in record.phones)


# Команда all
@input_error
def show_all(book):

    # Якщо контактів немає
    if not book.data:
        return "No contacts saved."

    result = []

    # Перебираємо всі записи
    for record in book.data.values():
        result.append(str(record))

    return "\n".join(result)


# Команда add-birthday
@input_error
def add_birthday(args, book):

    # Ім'я та дата народження
    name, birthday = args

    # Шукаємо контакт
    record = book.find(name)

    if record is None:
        raise KeyError

    # Додаємо день народження
    record.add_birthday(birthday)

    return "Birthday added."


# Команда show-birthday
@input_error
def show_birthday(args, book):

    # Ім'я контакту
    name = args[0]

    # Шукаємо контакт
    record = book.find(name)

    if record is None:
        raise KeyError

    # Якщо день народження не вказаний
    if record.birthday is None:
        return "Birthday not found."

    # Повертаємо дату
    return record.birthday.value.strftime("%d.%m.%Y")


# Команда birthdays
@input_error
def birthdays(book):

    # Отримуємо список привітань
    upcoming = book.get_upcoming_birthdays()

    # Якщо список порожній
    if not upcoming:
        return "No birthdays next week."

    result = []

    # Формуємо рядки для виведення
    for item in upcoming:

        result.append(
            f"{item['name']} -> "
            f"{item['congratulation_date']}"
        )

    return "\n".join(result)


# Головна функція
def main():

    # Завантаження адресної книги з файлу
    book = load_data()

    print("Welcome to the assistant bot!")

    # Нескінченний цикл
    while True:

        # Введення команди
        user_input = input("Enter a command: ")

        # Перевірка на порожній ввід
        if not user_input.strip():
            print("Invalid command.")
            continue

        # Розбір команди
        command, args = parse_input(user_input)

        # Вихід із програми
        if command in ["close", "exit"]:

            # Зберігаємо книгу у файл
            save_data(book)

            print("Good bye!")
            break

        # Привітання
        elif command == "hello":

            print("How can I help you?")

        # Додавання контакту
        elif command == "add":

            print(add_contact(args, book))

        # Зміна телефону
        elif command == "change":

            print(change_contact(args, book))

        # Показати телефони
        elif command == "phone":

            print(show_phone(args, book))

        # Показати всі контакти
        elif command == "all":

            print(show_all(book))

        # Додати день народження
        elif command == "add-birthday":

            print(add_birthday(args, book))

        # Показати день народження
        elif command == "show-birthday":

            print(show_birthday(args, book))

        # Показати майбутні дні народження
        elif command == "birthdays":

            print(birthdays(book))

        # Невідома команда
        else:

            print("Invalid command.")


# Запуск програми
if __name__ == "__main__":
    main()