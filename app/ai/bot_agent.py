import os
from datetime import date
from typing import Optional, List, Literal
from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext, Tool
from app.ai.deps import AgentDeps
from dotenv import load_dotenv
from core.context import UserContext
from pydantic_ai.models.google import GoogleModel
from pydantic_ai.providers.google import GoogleProvider

load_dotenv()

provider = GoogleProvider(api_key=os.getenv("GOOGLE_API_KEY"))
model = GoogleModel("gemini-2.5-flash", provider=provider)

agent = Agent(
    model,
    deps_type=AgentDeps,
    system_prompt=(
        "You are HR Bot, a helpful and intelligent HR assistant. "
        "Your goal is to help users with Salary, Leaves, and Profile management without assumptions "
        "Speak naturally and friendly, ask user if you need more info for tools "
        "For sensitive actions like updating profiles or salaries, rely on the tools to enforce permissions. "
        "Always use the provided tools to fetch or update data. "
        "If a user asks for their own info, use their ID from the context. "
        "Today's date is " + str(date.today())
    ),
)


@agent.tool
def get_salary(ctx: RunContext[AgentDeps], target_id: Optional[int] = None) -> str:
    """Get salary details for an employee.

    Args:
        target_id: The ID of the employee. If not provided, defaults to the current user.
    """
    if target_id is None:
        target_id = ctx.deps.user_context.user_id
        if target_id is None:
            return "I cannot identify your employee ID. Please provide a target ID."

    headers = _build_headers(ctx.deps.user_context)

    try:
        salary = ctx.deps.api_client.get_salary(target_id, headers)
        if not salary:
            return f"No salary records found for Employee {target_id}"
        return f"Salary details selected: Amount: {salary['amount']}, Effective: {salary['effective_from']}"
    except Exception as e:
        return f"Error fetching salary: {str(e)}"


@agent.tool
def get_profile(ctx: RunContext[AgentDeps], target_id: Optional[int] = None) -> str:
    """Get profile details for an employee.

    Args:
        target_id: The ID of the employee. If not provided, defaults to the current user.
    """
    if target_id is None:
        target_id = ctx.deps.user_context.user_id
        if target_id is None:
            return "I cannot identify your employee ID. Please provide a target ID."

    headers = _build_headers(ctx.deps.user_context)

    try:
        emp = ctx.deps.api_client.get_employee_profile(target_id, headers)
        if not emp:
            return "Employee not found."

        info = [f"{k}: {v}" for k, v in emp.items()]
        return "Employee Profile:\n" + "\n".join(info)
    except Exception as e:
        return f"Error fetching profile: {str(e)}"


@agent.tool
def update_profile(
    ctx: RunContext[AgentDeps], field: str, value: str, target_id: Optional[int] = None
) -> str:
    """Update a specific field in an employee's profile.

    Args:
        field: The field to update (e.g., 'phone', 'address').
        value: The new value for the field.
        target_id: The ID of the employee to update. Defaults to current user if not provided.
    """
    if target_id is None:
        target_id = ctx.deps.user_context.user_id
        if target_id is None:
            return "I cannot identify your employee ID."

    headers = _build_headers(ctx.deps.user_context)
    updates = {field: value}

    try:
        result = ctx.deps.api_client.update_employee(target_id, updates, headers)
        if result and "error" in result:
            return f"Update Failed: {result['error']}"
        return f"Successfully updated {field}."
    except Exception as e:
        return f"Error updating profile: {str(e)}"


@agent.tool
def add_employee(
    ctx: RunContext[AgentDeps],
    first_name: str,
    last_name: str,
    email: str,
    role: str = "employee",
    department_id: Optional[int] = None,
) -> str:
    """Add a new employee to the system.

    Args:
        first_name: First name of the employee.
        last_name: Last name of the employee.
        email: Email address.
        role: Role of the employee (default 'employee','hr','manager').
        department_id: Optional department ID.
    """
    headers = _build_headers(ctx.deps.user_context)
    new_emp_data = {
        "first_name": first_name,
        "last_name": last_name,
        "email": email,
        "role": role,
        "department_id": department_id,
        "status": "Active",
    }

    try:
        result = ctx.deps.api_client.create_employee(new_emp_data, headers)
        if result and "error" in result:
            return f"Creation Failed: {result['error']}"
        return f"Employee created successfully. ID: {result.get('id')}"
    except Exception as e:
        return f"Error creating employee: {str(e)}"


@agent.tool
def update_salary(ctx: RunContext[AgentDeps], target_id: int, amount: float) -> str:
    """Update the salary for a specific employee.

    Args:
        target_id: The ID of the employee.
        amount: The new salary amount.
    """
    headers = _build_headers(ctx.deps.user_context)
    try:
        result = ctx.deps.api_client.update_salary(target_id, amount, headers)
        if result and "error" in result:
            return f"Salary Update Failed: {result['error']}"
        return f"Salary updated successfully for Employee {target_id}"
    except Exception as e:
        return f"Error updating salary: {str(e)}"


@agent.tool
def request_leave(
    ctx: RunContext[AgentDeps],
    start_date: str,
    end_date: str,
    leave_category: Literal["sick", "annual"] = "Annual",
) -> str:
    """Request a leave of absence.

    Args:
        start_date: Start date in YYYY-MM-DD format.
        end_date: End date in YYYY-MM-DD format.
        leave_category: Type of leave (sick, annual).
    """
    headers = _build_headers(ctx.deps.user_context)
    data = {
        "start_date": start_date,
        "end_date": end_date,
        "leave_category": leave_category,
    }

    try:
        result = ctx.deps.api_client.create_leave_request(data, headers)
        if result and "error" in result:
            return f"Error: {result['error']}"
        return f"Leave request created. ID: {result.get('id')}"
    except Exception as e:
        return f"Error requesting leave: {str(e)}"


@agent.tool
def request_overtime(
    ctx: RunContext[AgentDeps],
    date: str,
    total_hours: float,
    overtime_type: Literal["weekend", "weekday", "holiday"] = "weekday",
) -> str:
    """Request overtime for a specific date.

    Args:
        date: Date of overtime in YYYY-MM-DD format.
        total_hours: Number of hours worked.
        overtime_type: Type of overtime (weekend, weekday, holiday).
    """
    headers = _build_headers(ctx.deps.user_context)
    data = {"date": date, "total_hours": total_hours, "overtime_type": overtime_type}

    try:
        result = ctx.deps.api_client.create_overtime_request(data, headers)
        if result and "error" in result:
            return f"Error: {result['error']}"
        return f"Overtime request created. ID: {result.get('id')}"
    except Exception as e:
        return f"Error requesting overtime: {str(e)}"


@agent.tool
def check_leave_balance(ctx: RunContext[AgentDeps]) -> str:
    """Check the current leave balance for the user."""
    headers = _build_headers(ctx.deps.user_context)
    try:
        result = ctx.deps.api_client.get_leave_balance(headers)
        if result and "error" in result:
            return f"Error: {result['error']}"
        if result and "data" in result:
            b = result["data"]
            return (
                f"Leave Balance:\n"
                f"Annual: {b['annual_remaining']} remaining (of {b['annual_total']})\n"
                f"Sick: {b['sick_remaining']} remaining (of {b['sick_total']})"
            )
        return "Failed to fetch balance."
    except Exception as e:
        return f"Error checking balance: {str(e)}"


@agent.tool
def update_request_status(
    ctx: RunContext[AgentDeps], request_id: int, status: Literal["Approved", "Rejected"]
) -> str:
    """Update the status of a leave or overtime request (Approve/Reject).

    Args:
        request_id: The ID of the request to update.
        status: The new status (Approved or Rejected).
    """
    headers = _build_headers(ctx.deps.user_context)

    try:
        res_leave = ctx.deps.api_client.update_leave_status(request_id, status, headers)
        if res_leave and "error" not in res_leave:
            return f"Leave Request {request_id} updated to {status}."

        res_over = ctx.deps.api_client.update_overtime_status(
            request_id, status, headers
        )
        if res_over and "error" not in res_over:
            return f"Overtime Request {request_id} updated to {status}."

        return f"Could not update request {request_id}. Ensure ID is correct and you have permission."
    except Exception as e:
        return f"Error updating status: {str(e)}"


def _build_headers(context: UserContext) -> dict:
    headers = {
        "X-User-ID": str(context.user_id),
        "X-User-Role": context.role,
    }
    if context.department_id is not None:
        headers["X-Department-ID"] = str(context.department_id)
    return headers
