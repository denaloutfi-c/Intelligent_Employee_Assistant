from core.logger import get_logger


class SalaryServices:
    def __init__(self, repo, policy):
        self.repo = repo
        self.policy = policy
        self.logger = get_logger("service.salary")

    def get_salary(self, user_context, target_id):

        salary_record = self.repo.get_salary_by_employee(target_id)
        if not salary_record:
            self.logger.warning(f"Salary record {target_id} not found.")
            return None

        self.logger.info(
            f"Checking Policy 'salary.read' for User {user_context.user_id}..."
        )
        if self.policy.can(user_context, "salary.read", salary_record):
            self.logger.info("Policy Access GRANTED.")
            return salary_record

        self.logger.warning(f"Policy Access DENIED for User {user_context.user_id}.")
        raise PermissionError(f"denied access to Salary")

    def update_salary(self, user_context, target_id, new_amount):
        self.logger.info(
            f"Checking Policy 'salary.update' for User {user_context.user_id}..."
        )
        if self.policy.can(user_context, "salary.update"):

            current_salary = self.repo.get_salary_by_employee(target_id)
            if not current_salary:
                raise ValueError(f"No salary record found for {target_id}")

            self.logger.info("Salary Update Access GRANTED.")
            return self.repo.update_salary(current_salary.id, new_amount)

        raise PermissionError("denied access to update Salary")
