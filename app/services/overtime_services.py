from core.logger import get_logger


class OvertimeService:
    def __init__(self, repo, policy):
        self.repo = repo
        self.policy = policy
        self.logger = get_logger("service.overtime")

    def create_overtime_request(self, user_context, request_data):
        if self.policy.can(user_context, "overtime.create"):
            return self.repo.create_overtime(
                user_context.user_id,
                request_data.date,
                request_data.total_hours,
                request_data.overtime_type,
            )
        raise PermissionError("Access denied: create overtime")

    def get_my_overtime(self, user_context):
        resource = type("Resource", (), {"employee_id": user_context.user_id})()
        if self.policy.can(user_context, "overtime.read.self", resource):
            return self.repo.get_requests_by_employee(user_context.user_id)
        raise PermissionError("Access denied: read own overtime")

    def get_team_overtime(self, user_context):
        resource = type("Resource", (), {"department_id": user_context.department_id})()
        if self.policy.can(user_context, "overtime.read.team", resource):
            if user_context.department_id is None:
                return []
            return self.repo.get_department_requests(user_context.department_id)
        raise PermissionError("Access denied: read team overtime")

    def update_status(self, user_context, request_id, status):
        if self.policy.can(
            user_context,
            "overtime.update.status",
            type("Resource", (), {"department_id": user_context.department_id})(),
        ):
            return self.repo.update_status(request_id, status, user_context.user_id)
        raise PermissionError("Access denied: update overtime status")
