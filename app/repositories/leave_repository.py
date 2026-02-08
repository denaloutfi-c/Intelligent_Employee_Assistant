from models.domain import LeaveRequest
from core.logger import get_logger
from typing import List, Optional


class LeaveRepository:
    def __init__(self, db):
        self.db = db
        self.logger = get_logger("repo.leave")

    def create_leave(
        self, employee_id, start_date, end_date, attachment, category="Annual"
    ):

        query = """
            INSERT INTO LeaveRequest(employee_id, start_date, end_date, attachment_path, status, leave_category, requested_at)
            OUTPUT INSERTED.id
            VALUES (?,?,?,?,?,?, GETDATE())
            """
        params = (employee_id, start_date, end_date, attachment, "Pending", category)
        self.logger.info(f"Creating leave request for employee {employee_id}")
        row = self.db.fetch_one(query, params)
        return row["id"] if row else None

    def get_requests_by_employee(self, employee_id) -> List[LeaveRequest]:
        query = """
        SELECT id, employee_id, start_date, end_date as end_date, attachment_path as attachment_path, 
               status, requested_at, decided_at, decided_by, leave_category
        FROM LeaveRequest
        WHERE employee_id = ?
        """
        rows = self.db.fetch_all(query, [employee_id])
        return [LeaveRequest(**row) for row in rows]

    def get_department_requests(self, department_id) -> List[LeaveRequest]:

        query = """
        SELECT L.id, L.employee_id, L.start_date, L.end_date as end_date, L.attachment_path as attachment_path, 
               L.status, L.requested_at, L.decided_at, L.decided_by, L.leave_category
        FROM LeaveRequest L
        JOIN Employee E ON L.employee_id = E.id
        WHERE E.department_id = ?
        ORDER BY L.requested_at DESC
        """
        rows = self.db.fetch_all(query, [department_id])
        return [LeaveRequest(**row) for row in rows]

    def update_status(self, leave_id, status, decided_by):
        query = """
        UPDATE LeaveRequest 
        SET status=?, decided_by=?, decided_at=GETDATE()
        WHERE id=?
        """
        params = (status, decided_by, leave_id)
        self.logger.info(f"Updating leave {leave_id} status to {status}")
        return self.db.execute(query, params)

    def get_total_leave_taken(self, employee_id, category):

        query = """
        SELECT SUM(DATEDIFF(day, start_date, end_date) + 1) as total_days
        FROM LeaveRequest
        WHERE employee_id = ? AND status = 'Approved' AND leave_category = ?
        AND YEAR(start_date) = YEAR(GETDATE())
        """
        row = self.db.fetch_one(query, [employee_id, category])
        return row["total_days"] if row and row["total_days"] else 0

    def get_company_setup(self):
        query = "SELECT top 1 annual_leave_days, sick_leave_days FROM CompanySetup"
        return self.db.fetch_one(query)
