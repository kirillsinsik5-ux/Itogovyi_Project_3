"""
Консольное приложение для учёта сотрудников.
Реализует CRUD-операции, меню, обработку ошибок.
"""

from models import Company, Department, Employee


def print_menu():
    print("\n" + "=" * 50)
    print("📋 УЧЁТНАЯ СИСТЕМА СОТРУДНИКОВ")
    print("=" * 50)
    print("1. Добавить отдел")
    print("2. Удалить отдел")
    print("3. Добавить сотрудника")
    print("4. Удалить сотрудника")
    print("5. Найти сотрудника по email")
    print("6. Показать все отделы")
    print("7. Показать всех сотрудников компании")
    print("8. Фильтрация сотрудников (должность/стаж)")
    print("9. Статистика по отделам")
    print("10. Сохранить данные в файл")
    print("11. Загрузить данные из файла")
    print("0. Выход")
    print("-" * 50)


def add_department_ui(company: Company):
    name = input("Введите название отдела: ").strip()
    if not name:
        print("❌ Название не может быть пустым.")
        return
    if any(dept.name == name for dept in company.departments):
        print("❌ Отдел с таким названием уже существует.")
        return
    company.add_department(Department(name))
    print(f"✅ Отдел '{name}' добавлен.")


def remove_department_ui(company: Company):
    name = input("Введите название отдела для удаления: ").strip()
    if company.remove_department(name):
        print(f"✅ Отдел '{name}' удалён.")
    else:
        print(f"❌ Отдел '{name}' не найден.")


def add_employee_ui(company: Company):
    try:
        name = input("Имя: ").strip()
        email = input("Email: ").strip()
        position = input("Должность (employee/manager/director): ").strip()
        experience = float(input("Стаж (лет): "))
        base_salary = float(input("Базовая зарплата: "))

        if not name or not email:
            raise ValueError("Имя и email обязательны")
        if experience < 0 or base_salary < 0:
            raise ValueError("Стаж и зарплата не могут быть отрицательными")

        # Проверка уникальности email
        for emp in company.get_all_employees():
            if emp.email == email:
                print("❌ Сотрудник с таким email уже существует.")
                return

        emp = Employee(name, email, position, experience, base_salary)

        print("Доступные отделы:", company.department_names() or ["(нет отделов)"])
        dept_name = input("В какой отдел добавить? ").strip()
        dept = next((d for d in company.departments if d.name == dept_name), None)
        if not dept:
            print(f"❌ Отдел '{dept_name}' не найден.")
            return

        dept.add_employee(emp)
        print(f"✅ Сотрудник добавлен в отдел '{dept_name}'.")
        print(f"   Расчётная зарплата: {emp.salary} ₽")
    except ValueError as e:
        print(f"❌ Ошибка ввода: {e}")


def remove_employee_ui(company: Company):
    email = input("Введите email сотрудника для удаления: ").strip()
    for dept in company.departments:
        if dept.remove_employee(email):
            print(f"✅ Сотрудник с email {email} удалён.")
            return
    print(f"❌ Сотрудник с email {email} не найден.")


def find_employee_ui(company: Company):
    email = input("Введите email для поиска: ").strip()
    for dept in company.departments:
        emp = dept.get_employee(email)
        if emp:
            print("\n🔍 Найден сотрудник:")
            print(f"   {emp.get_info()}")
            print(f"   Отдел: {dept.name}")
            return
    print("❌ Сотрудник не найден.")


def show_all_departments(company: Company):
    if not company.departments:
        print("📭 Нет ни одного отдела.")
        return
    for dept in company.departments:
        print(f"  {dept.get_info()}")


def show_all_employees(company: Company):
    employees = company.get_all_employees()
    if not employees:
        print("📭 Нет сотрудников.")
        return
    print("\n👥 Все сотрудники компании:")
    for emp in employees:
        print(f"  {emp.get_info()}")


def filter_employees_ui(company: Company):
    print("\nФильтрация сотрудников (оставьте пустым, чтобы не учитывать):")
    position = input("Должность: ").strip() or None
    exp_str = input("Минимальный стаж (лет): ").strip()
    min_exp = float(exp_str) if exp_str else None

    filtered = company.filter_employees(position=position, min_experience=min_exp)
    if not filtered:
        print("❌ Нет сотрудников, подходящих под критерии.")
    else:
        print(f"\n🔍 Найдено {len(filtered)} сотрудников:")
        for emp in filtered:
            print(f"  {emp.get_info()}")


def department_stats_ui(company: Company):
    if not company.departments:
        print("📭 Нет отделов.")
        return
    print("\n📊 Статистика по отделам:")
    for dept in company.departments:
        avg = dept.average_salary()
        total = dept.total_salary()
        print(f"  {dept.name}:")
        print(f"    - Сотрудников: {len(dept.employees)}")
        print(f"    - Средняя ЗП: {avg:.2f} ₽")
        print(f"    - Фонд оплаты: {total:.2f} ₽")


def main():
    company = Company("Моя компания")
    # Попытка загрузить данные при старте
    company.load_from_file("data.json")

    while True:
        print_menu()
        choice = input("Выберите действие: ").strip()
        try:
            if choice == "1":
                add_department_ui(company)
            elif choice == "2":
                remove_department_ui(company)
            elif choice == "3":
                add_employee_ui(company)
            elif choice == "4":
                remove_employee_ui(company)
            elif choice == "5":
                find_employee_ui(company)
            elif choice == "6":
                show_all_departments(company)
            elif choice == "7":
                show_all_employees(company)
            elif choice == "8":
                filter_employees_ui(company)
            elif choice == "9":
                department_stats_ui(company)
            elif choice == "10":
                company.save_to_file("data.json")
            elif choice == "11":
                company.load_from_file("data.json")
            elif choice == "0":
                print("👋 Выход из программы.")
                break
            else:
                print("❌ Неверный ввод, попробуйте снова.")
        except Exception as e:
            print(f"⚠️ Непредвиденная ошибка: {e}")


if __name__ == "__main__":
    main()