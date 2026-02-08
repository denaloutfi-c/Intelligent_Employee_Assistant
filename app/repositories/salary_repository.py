from models.domain import Salary
from typing import Optional
from core.logger import get_logger


class SalaryRepository:
    def __init__(self, db):
        self.db = db
        self.logger = get_logger("repo.salary")

    def get_salary_by_employee(self, employee_id) -> Salary:
        query = """
        SELECT id, employee_id, amount, effective_from, effective_to
        FROM Payroll
        WHERE employee_id = ?
        """
        self.logger.info(f"Fetching Salary for Employee ID: {employee_id}")

        row = self.db.fetch_one(query, [employee_id])
        if row:
            return Salary(**row)
        return None

    def update_salary(self, salary_id, amount):
        query = """
        UPDATE Payroll 
        SET amount = ?
        WHERE id = ?

        """
        params = (amount, salary_id)
        self.db.execute(query, params)
