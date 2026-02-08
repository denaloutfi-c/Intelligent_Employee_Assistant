from models.domain import OvertimeRequest
from core.logger import get_logger
from typing import List, Optional


class OvertimeRepository:
    def __init__(self, db):
        self.db = db
        self.logger = get_logger("repo.overtime")

    def create_overtime(self, employee_id, date, total_hours, overtime_type="weekday"):
        query = """
            INSERT INTO OvertimeRequest(employee_id, date, total_hours, overtime_type, status, requested_at)
            OUTPUT INSERTED.id
            VALUES (?,?,?,?, 'Pending', GETDATE())
            """
        params = (employee_id, date, total_hours, overtime_type)
        self.logger.info(f"Creating overtime request for employee {employee_id}")
        row = self.db.fetch_one(query, params)
        return row["id"] if row else None

    def get_requests_by_employee(self, employee_id) -> List[OvertimeRequest]:
        query = """
        SELECT id, employee_id, date, total_hours, overtime_type, status, requested_at, decided_at, decided_by
        FROM OvertimeRequest
        WHERE employee_id = ?
        """
        rows = self.db.fetch_all(query, [employee_id])
        return [OvertimeRequest(**row) for row in rows]

    def get_department_requests(self, department_id) -> List[OvertimeRequest]:
        query = """
        SELECT O.id, O.employee_id, O.date, O.total_hours, O.overtime_type, O.status, O.requested_at, O.decided_at, O.decided_by
        FROM OvertimeRequest O
        JOIN Employee E ON O.employee_id = E.id
        WHERE E.department_id = ?
        ORDER BY O.requested_at DESC
        """
        rows = self.db.fetch_all(query, [department_id])
        return [OvertimeRequest(**row) for row in rows]

    def update_status(self, request_id, status, decided_by):
        query = """
        UPDATE OvertimeRequest 
        SET status=?, decided_by=?, decided_at=GETDATE()
        WHERE id=?
        """
        params = (status, decided_by, request_id)
        self.logger.info(f"Updating overtime {request_id} status to {status}")
        return self.db.execute(query, params)
