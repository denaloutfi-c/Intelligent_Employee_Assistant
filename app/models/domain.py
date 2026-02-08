from pydantic import BaseModel
from typing import Optional
from datetime import date


class Employee(BaseModel):
    id: int
    employee_code: Optional[str] = None
    national_id: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    department_id: Optional[int] = None
    manager_id: Optional[int] = None
    employment_type: Optional[str] = None
    work_mode: Optional[str] = None
    date_joined: Optional[date] = None
    status: Optional[str] = None
    position_title: Optional[str] = None
    annual_leave_used: Optional[int] = 0
    sick_leave_used: Optional[int] = 0
    slack_id: Optional[str] = None
    role: Optional[str] = None

    class Config:
        extra = "allow"


class Salary(BaseModel):
    id: Optional[int] = None
    employee_id: int
    amount: float
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None

    class Config:
        extra = "allow"


class EmployeeCreate(BaseModel):
    first_name: str
    last_name: str
    email: str
    role: str = "employee"
    department_id: Optional[int] = None
    status: str = "Active"


class EmployeeUpdate(BaseModel):

    first_name: Optional[str] = None
    last_name: Optional[str] = None
    position_title: Optional[str] = None
    role: Optional[str] = None
    phone: Optional[str] = None
    department_id: Optional[int] = None
    manager_id: Optional[int] = None


class SalaryUpdate(BaseModel):
    amount: float


# --- Leave & Overtime Models ---


class LeaveRequest(BaseModel):
    id: int
    employee_id: int
    start_date: date
    end_date: date
    attachment_path: Optional[str] = None
    status: str
    requested_at: Optional[date] = None
    leave_category: Optional[str] = None

    class Config:
        extra = "allow"


class LeaveRequestCreate(BaseModel):
    start_date: date
    end_date: date
    attachment_path: Optional[str] = None
    leave_category: str = "Annual"  # Default


class OvertimeRequest(BaseModel):
    id: int
    employee_id: int
    date: date
    total_hours: float
    overtime_type: str
    status: str
    requested_at: Optional[date] = None
    decided_at: Optional[date] = None
    decided_by: Optional[int] = None

    class Config:
        extra = "allow"


class OvertimeRequestCreate(BaseModel):
    date: date
    total_hours: float
    overtime_type: str = "weekday"


class RequestStatusUpdate(BaseModel):
    status: str  # Approved, Rejected


class CompanySetup(BaseModel):
    id: int
    annual_leave_days: int
    sick_leave_days: int

    class Config:
        extra = "allow"
