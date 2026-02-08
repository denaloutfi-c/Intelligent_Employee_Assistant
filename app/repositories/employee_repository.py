from models.domain import Employee
from typing import Optional
from core.logger import get_logger


class EmployeeRepository:

    def __init__(self, db):
        self.db = db
        self.logger = get_logger("repo.employee")

    def get_employee_by_id(self, employee_id) -> Optional[Employee]:
        query = """
        SELECT id, first_name, last_name, email, phone, employment_type, work_mode, status, position_title, department_id, manager_id, role
        FROM Employee 
        WHERE id = ?
        """
        self.logger.info(f"Fetching Employee ID: {employee_id}")
        row = self.db.fetch_one(query, [employee_id])
        if row:
            return Employee(
                id=row["id"],
                first_name=row["first_name"],
                last_name=row["last_name"],
                email=row["email"],
                phone=row["phone"],
                employment_type=row["employment_type"],
                work_mode=row["work_mode"],
                status=row["status"],
                position_title=row["position_title"],
                department_id=row["department_id"],
                manager_id=row["manager_id"],
                role=row["role"],
            )
        return None

    def get_employee_by_slack_id(self, slack_id: str) -> Optional[Employee]:
        query = """
        SELECT id, employee_code, national_id, first_name, last_name, email, phone, 
               department_id, manager_id, employment_type, work_mode, date_joined, 
               status, position_title, annual_leave_used, sick_leave_used, slack_id, role 
        FROM Employee 
        WHERE slack_id = ?
        """
        self.logger.info(f"Fetching Employee by Slack ID: {slack_id}")
        row = self.db.fetch_one(query, [slack_id])
        if row:
            return Employee(**row)
        return None

    def get_all_employees(self):
        query = """
        SELECT *
        FROM Employee
        """
        return self.db.fetch_all(query)

    def create_employee(self, data: dict) -> int:
        query = """
        INSERT INTO Employee (first_name, last_name, email, role, department_id, status)
        OUTPUT INSERTED.id
        VALUES (?, ?, ?, ?, ?, ?)
        """
        params = (
            data.get("first_name"),
            data.get("last_name"),
            data.get("email"),
            data.get("role", "employee"),
            data.get("department_id"),
            data.get("status", "Active"),
        )
        self.logger.info(f"Creating new employee: {data.get('email')}")
        row = self.db.fetch_one(query, params)
        return row["id"] if row else None

    def update_employee(self, employee_id, data: dict):
        if not data:
            return 0

        set_clause = ", ".join([f"{key} = ?" for key in data.keys()])
        query = f"UPDATE Employee SET {set_clause} WHERE id = ?"

        params = list(data.values())
        params.append(employee_id)

        self.logger.info(
            f"Updating Employee {employee_id} with fields: {list(data.keys())}"
        )
        return self.db.execute(query, params)
