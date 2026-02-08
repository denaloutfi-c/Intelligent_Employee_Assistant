from core.logger import get_logger


class EmployeeServices:
    def __init__(self, repo, policy):
        self.repo = repo
        self.policy = policy
        self.logger = get_logger("service.employee")

    def get_employee(self, user_context, target_id):

        employee_record = self.repo.get_employee_by_id(target_id)

        if not employee_record:
            self.logger.warning(f"Employee record {target_id} not found.")
            return None

        self.logger.info(
            f"Checking Policy 'employee.read.full' for User {user_context.user_id}..."
        )
        if self.policy.can(user_context, "employee.read.full", employee_record):
            self.logger.info("Full Access GRANTED.")
            return employee_record

        self.logger.info(
            f"Checking Policy 'employee.read.limited' for User {user_context.user_id}..."
        )
        if self.policy.can(user_context, "employee.read.limited", employee_record):
            self.logger.info("Limited Access GRANTED.")
            return {
                "first_name": employee_record.first_name,
                "last_name": employee_record.last_name,
                "email": employee_record.email,
                "phone": employee_record.phone,
                "department_id": employee_record.department_id,
                "manager_id": employee_record.manager_id,
                "status": employee_record.status,
                "position_title": employee_record.position_title,
                "role": employee_record.role,
            }

        self.logger.warning(f"Policy Access DENIED for User {user_context.user_id}.")

        raise PermissionError(f"denied access to Employee")

    def create_new_employee(self, user_context, employee_data):
        self.logger.info(
            f"Checking Policy 'employee.create' for User {user_context.user_id}..."
        )
        if self.policy.can(user_context, "employee.create"):
            self.logger.info("Create Access GRANTED.")
            return self.repo.create_employee(employee_data)

        self.logger.warning(f"Create Access DENIED for User {user_context.user_id}.")
        raise PermissionError("denied access to create Employee")

    def update_employee_profile(self, user_context, target_id, updates):
        existing_emp = self.repo.get_employee_by_id(target_id)
        if not existing_emp:
            raise ValueError(f"Employee {target_id} not found")

        self.logger.info(f"Checking Update Policies for User {user_context.user_id}...")

        # 1. Full Update (HR)
        if self.policy.can(user_context, "employee.update.full", existing_emp):
            self.logger.info("Full Update Access GRANTED.")
            return self.repo.update_employee(target_id, updates)

        emp_dict = existing_emp.dict()

        if self.policy.can(user_context, "employee.update.position", emp_dict):
            self.logger.info("Position Update Access GRANTED.")
            # Filter updates to ONLY allow position_title
            if len(updates) == 1 and "position_title" in updates:
                return self.repo.update_employee(target_id, updates)
            else:
                raise PermissionError("Managers can only update 'position_title'.")

        self.logger.warning(f"Update Access DENIED for User {user_context.user_id}.")
        raise PermissionError("denied access to update Employee")

    def get_employee_by_slack_id(self, slack_id: str):
        """
        Retrieves employee by Slack ID.
        Used for Identity Resolution.
        """
        return self.repo.get_employee_by_slack_id(slack_id)
