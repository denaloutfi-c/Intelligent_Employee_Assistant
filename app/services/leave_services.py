from core.logger import get_logger
from datetime import date


class LeaveService:
    def __init__(self, repo, policy):
        self.repo = repo
        self.policy = policy
        self.logger = get_logger("service.leave")

    def create_leave_request(self, user_context, request_data):
        self.logger.info(f"Checking 'leave.create' for user {user_context.user_id}")
        if self.policy.can(user_context, "leave.create"):
            return self.repo.create_leave(
                user_context.user_id,
                request_data.start_date,
                request_data.end_date,
                request_data.attachment_path,
                request_data.leave_category,
            )
        raise PermissionError("Access denied: create leave")

    def get_my_requests(self, user_context):
        resource = type("Resource", (), {"employee_id": user_context.user_id})()

        if self.policy.can(user_context, "leave.read.self", resource):
            return self.repo.get_requests_by_employee(user_context.user_id)
        raise PermissionError("Access denied: read own leaves")

    def get_team_requests(self, user_context):
        resource = type("Resource", (), {"department_id": user_context.department_id})()

        if self.policy.can(user_context, "leave.read.team", resource):
            if user_context.department_id is None:
                return []
            return self.repo.get_department_requests(user_context.department_id)
        raise PermissionError("Access denied: read team leaves")

    def update_request_status(self, user_context, request_id, status):
        if self.policy.can(
            user_context,
            "leave.update.status",
            type("Resource", (), {"department_id": user_context.department_id})(),
        ):
            return self.repo.update_status(request_id, status, user_context.user_id)
        raise PermissionError("Access denied: update leave status")

    def get_leave_balance(self, user_context):
        if self.policy.can(user_context, "leave.read.balance"):
            setup = self.repo.get_company_setup()
            if not setup:
                return {"error": "Company setup not found"}

            total_annual = setup["annual_leave_days"]
            total_sick = setup["sick_leave_days"]

            used_annual = self.repo.get_total_leave_taken(
                user_context.user_id, "Annual"
            )
            used_sick = self.repo.get_total_leave_taken(user_context.user_id, "Sick")

            return {
                "annual_total": total_annual,
                "annual_used": used_annual,
                "annual_remaining": total_annual - used_annual,
                "sick_total": total_sick,
                "sick_used": used_sick,
                "sick_remaining": total_sick - used_sick,
            }
        raise PermissionError("Access denied: read balance")
