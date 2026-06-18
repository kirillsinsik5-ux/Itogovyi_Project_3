"""
Модуль с классами для учётной системы сотрудников.
Содержит базовый класс Person, классы Employee, Department, Company.
"""

import json
from datetime import datetime
from typing import List, Dict, Optional


class Person:
    """Базовый класс для человека."""

    def __init__(self, name: str, email: str):
        self.name = name
        self.email = email

    def get_info(self) -> str:
        """Возвращает базовую информацию о человеке."""
        return f"{self.name} ({self.email})"


class Employee(Person):
    """Класс сотрудника с инкапсуляцией зарплаты."""

    def __init__(self, name: str, email: str, position: str, experience_years: int, base_salary: float):
        super().__init__(name, email)
        self.position = position
        self.experience_years = experience_years
        self._base_salary = base_salary  # Инкапсулированное поле

    @property
    def salary(self) -> float:
        """Расчёт зарплаты с учётом стажа и должности."""
        bonus = 0.05 * self.experience_years
        if self.position.lower() == "manager":
            bonus += 0.1
        elif self.position.lower() == "director":
            bonus += 0.2
        return round(self._base_salary * (1 + bonus), 2)

    @salary.setter
    def salary(self, value: float):
        """Setter для изменения базовой зарплаты."""
        if value < 0:
            raise ValueError("Зарплата не может быть отрицательной")
        self._base_salary = value

    def get_info(self) -> str:
        """Переопределённый метод с деталями сотрудника."""
        return f"👤 {self.name} | {self.position} | Стаж: {self.experience_years} лет | ЗП: {self.salary} ₽"

    def to_dict(self) -> Dict:
        """Сериализация в словарь для JSON."""
        return {
            "name": self.name,
            "email": self.email,
            "position": self.position,
            "experience_years": self.experience_years,
            "base_salary": self._base_salary
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Employee':
        """Создание сотрудника из словаря."""
        return cls(
            name=data["name"],
            email=data["email"],
            position=data["position"],
            experience_years=data["experience_years"],
            base_salary=data["base_salary"]
        )


class Department:
    """Класс отдела, содержащий список сотрудников."""

    def __init__(self, name: str):
        self.name = name
        self.employees: List[Employee] = []

    def add_employee(self, emp: Employee):
        self.employees.append(emp)

    def remove_employee(self, email: str) -> bool:
        """Удаляет сотрудника по email. Возвращает True, если успешно."""
        for emp in self.employees:
            if emp.email == email:
                self.employees.remove(emp)
                return True
        return False

    def get_employee(self, email: str) -> Optional[Employee]:
        """Ищет сотрудника по email."""
        for emp in self.employees:
            if emp.email == email:
                return emp
        return None

    def total_salary(self) -> float:
        """Общая зарплата по отделу."""
        return sum(emp.salary for emp in self.employees)

    def average_salary(self) -> float:
        """Средняя зарплата по отделу."""
        if not self.employees:
            return 0.0
        return self.total_salary() / len(self.employees)

    def get_info(self) -> str:
        return f"📁 {self.name} | Сотрудников: {len(self.employees)} | ФОТ: {self.total_salary():.2f} ₽"

    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "employees": [emp.to_dict() for emp in self.employees]
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Department':
        dept = cls(data["name"])
        for emp_data in data.get("employees", []):
            dept.add_employee(Employee.from_dict(emp_data))
        return dept


class Company:
    """Класс компании, управляющий отделами и сохраняющий данные."""

    def __init__(self, name: str):
        self.name = name
        self.departments: List[Department] = []

    def add_department(self, dept: Department):
        self.departments.append(dept)

    def remove_department(self, name: str) -> bool:
        for dept in self.departments:
            if dept.name == name:
                self.departments.remove(dept)
                return True
        return False

    def get_all_employees(self) -> List[Employee]:
        """Возвращает всех сотрудников компании (генератор списка)."""
        return [emp for dept in self.departments for emp in dept.employees]

    def filter_employees(self, position: str = None, min_experience: int = None) -> List[Employee]:
        """Фильтрация сотрудников с использованием filter и lambda."""
        all_emps = self.get_all_employees()
        if position:
            all_emps = list(filter(lambda e: e.position.lower() == position.lower(), all_emps))
        if min_experience is not None:
            all_emps = list(filter(lambda e: e.experience_years >= min_experience, all_emps))
        return all_emps

    def department_names(self) -> List[str]:
        """Список названий отделов (генератор списка)."""
        return [dept.name for dept in self.departments]

    def save_to_file(self, filename: str):
        """Сохраняет компанию в JSON-файл."""
        try:
            data = {
                "name": self.name,
                "departments": [dept.to_dict() for dept in self.departments]
            }
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            print(f"✅ Данные сохранены в {filename}")
        except Exception as e:
            print(f"❌ Ошибка сохранения: {e}")

    def load_from_file(self, filename: str) -> bool:
        """Загружает компанию из JSON-файла."""
        try:
            with open(filename, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.name = data["name"]
            self.departments = []
            for dept_data in data.get("departments", []):
                self.add_department(Department.from_dict(dept_data))
            print(f"✅ Данные загружены из {filename}")
            return True
        except FileNotFoundError:
            print(f"⚠️ Файл {filename} не найден, создана пустая компания.")
            return False
        except json.JSONDecodeError:
            print(f"❌ Ошибка: файл {filename} повреждён.")
            return False
        except Exception as e:
            print(f"❌ Ошибка загрузки: {e}")
            return False

