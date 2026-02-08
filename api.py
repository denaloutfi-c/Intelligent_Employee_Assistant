from fastapi import FastAPI, Header, HTTPException
import sys 
import os 
sys.path.append(os.path.join(os.path.dirname(__file__), "app"))
from core.db import DataBase
from core.context import UserContext
from core.logger import get_logger
from policies.policy_setup import policy
from repositories.employee_repository import EmployeeRepository
from app.services.employee_services import EmployeeServices
from repositories.salary_repository import SalaryRepository
from services.salary_services import SalaryServices
from typing import Optional
from repositories.leave_repository import LeaveRepository
from repositories.overtime_repository import OvertimeRepository
from services.leave_services import LeaveService
from services.overtime_services import OvertimeService
from models.domain import EmployeeCreate, EmployeeUpdate, SalaryUpdate
from models.domain import LeaveRequestCreate, RequestStatusUpdate, OvertimeRequestCreate


app = FastAPI(
    title="policy-driven Bot API",
    description="" api policy engine "

)
logger = get_logger("api")


logger.info("Connecting to Database...")
db = DataBase('localhost\\SQLEXPRESS', 'BotDB', 'Bot_USER_BOT')

logger.info("Setting up Services...")
employee_service = EmployeeServices(EmployeeRepository(db), policy)
salary_service = SalaryServices(SalaryRepository(db), policy)
leave_service = LeaveService(LeaveRepository(db), policy)
overtime_service = OvertimeService(OvertimeRepository(db), policy)


# -----Endpoints -----
@app.get("/")
def health_check():
    return {
        "status":"active",
        "system":"HR Policy Bot",
        "mode" : "v1"

    }


@app.get("/employees/slack/{slack_id}")
def get_employee_by_slack_id(slack_id:str):
    try:
        logger.info(f"System Request: Get Employee by Slack ID {slack_id}")
        result = employee_service.get_employee_by_slack_id(slack_id)
        if not result:
            raise HTTPException(status_code=404, detail=f" Employee with slack ID {slack_id} not found")
        return {"data": result}
    except Exception as e:
        logger.error(f"Error fetching employee by Slack ID {slack_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))





@app.get("/employee/{target_id}")
def get_employee_details(
                        target_id:int, 
                         x_role:str = Header(...,alias="X-User-Role",description="simulated user role"),
                         x_user_id : int = Header(...,alias="X-User-ID",description="simulated user id"),
                         x_department_id : Optional[int] = Header(None,alias="X-Department-ID",description="simulated user department id"),
                         ):
    
    context = UserContext(user_id = x_user_id,
                          department_id = x_department_id,
                          role = x_role
                          )
    logger.info(f"Request: Get Employee {target_id} | User: {x_user_id} | Role: {x_role}")
    try :
        result = employee_service.get_employee(context,target_id)
        if not result:
            raise HTTPException(status_code=404, detail=f" {target_id} not found")
        return {"data": result}
    except PermissionError as e:
        logger.warning(f"Access Denied for Employee {target_id}: {e}")
        raise HTTPException(status_code=403 , detail=f"Access denied : role {x_role} cant access  for employee {target_id}")
    
    except Exception as e:
        logger.error(f"Error fetching employee {target_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    




@app.get("/salary/{target_id}")
def get_salary_details(target_id:int, 
                         x_role:str = Header(...,alias="X-User-Role",description="simulated user role"),
                         x_user_id : int = Header(...,alias="X-User-ID",description="simulated user id"),
                         x_department_id : Optional[int] = Header(None,alias="X-Department-ID",description="simulated user department id"),):
    
    context = UserContext(user_id = x_user_id,
                          department_id = x_department_id,
                          role = x_role
                          )
    logger.info(f"Request: Get Employee {target_id} | User: {x_user_id} | Role: {x_role}")    
    
    try :
        result = salary_service.get_salary(context,target_id)
        if not result:
            raise HTTPException(status_code=404, detail=f"salary records for {target_id} not found")
        return {"data": result}
    
    except PermissionError:
        logger.warning(f"Access Denied for Salary of Employee {target_id}")
        raise HTTPException(status_code=403 , detail=f"Access denied : role {x_role} cant access sal for employee {target_id}")
    
    except Exception as e:
        logger.error(f"Error fetching salary for Employee {target_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    






@app.post("/employee")
def create_employee(
    data: EmployeeCreate,
    x_role:str = Header(...,alias="X-User-Role"),
    x_user_id : int = Header(...,alias="X-User-ID"),
    x_department_id : Optional[int] = Header(None,alias="X-Department-ID")
):
    context = UserContext(user_id=x_user_id, role=x_role, department_id=x_department_id)
    try:
        new_id = employee_service.create_new_employee(context, data.dict())
        return {"id": new_id, "message": "Employee created successfully"}
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating employee: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/employee/{target_id}")
def update_employee(
    target_id: int,
    data: EmployeeUpdate,
    x_role:str = Header(...,alias="X-User-Role"),
    x_user_id : int = Header(...,alias="X-User-ID"),
    x_department_id : Optional[int] = Header(None,alias="X-Department-ID")
):
    context = UserContext(user_id=x_user_id, role=x_role, department_id=x_department_id)
    updates = {k: v for k, v in data.dict().items() if v is not None}
    
    try:
        employee_service.update_employee_profile(context, target_id, updates)
        return {"message": "Employee updated successfully"}
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        logger.error(f"Error updating employee {target_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/salary/{target_id}")
def update_salary(
    target_id: int,
    data: SalaryUpdate,
    x_role:str = Header(...,alias="X-User-Role"),
    x_user_id : int = Header(...,alias="X-User-ID"),
    x_department_id : Optional[int] = Header(None,alias="X-Department-ID")
):
    context = UserContext(user_id=x_user_id, role=x_role, department_id=x_department_id)
    try:
        salary_service.update_salary(context, target_id, data.amount)
        return {"message": "Salary updated successfully"}
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        logger.error(f"Error updating salary for {target_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))



@app.post("/leave")
def create_leave_request(
    data: LeaveRequestCreate,
    x_role:str = Header(...,alias="X-User-Role"),
    x_user_id : int = Header(...,alias="X-User-ID"),
    x_department_id : Optional[int] = Header(None,alias="X-Department-ID")
):
    context = UserContext(user_id=x_user_id, role=x_role, department_id=x_department_id)
    try:
        new_id = leave_service.create_leave_request(context, data)
        return {"id": new_id, "message": "Leave request created"}
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating leave: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/leave")
def get_my_leaves(
    x_role:str = Header(...,alias="X-User-Role"),
    x_user_id : int = Header(...,alias="X-User-ID"),
    x_department_id : Optional[int] = Header(None,alias="X-Department-ID")
):
    context = UserContext(user_id=x_user_id, role=x_role, department_id=x_department_id)
    try:
        return {"data": leave_service.get_my_requests(context)}
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))

@app.get("/leave/team")
def get_team_leaves(
    x_role:str = Header(...,alias="X-User-Role"),
    x_user_id : int = Header(...,alias="X-User-ID"),
    x_department_id : Optional[int] = Header(None,alias="X-Department-ID")
):
    context = UserContext(user_id=x_user_id, role=x_role, department_id=x_department_id)
    try:
        return {"data": leave_service.get_team_requests(context)}
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))

@app.put("/leave/{request_id}/status")
def update_leave_status(
    request_id: int,
    data: RequestStatusUpdate,
    x_role:str = Header(...,alias="X-User-Role"),
    x_user_id : int = Header(...,alias="X-User-ID"),
    x_department_id : Optional[int] = Header(None,alias="X-Department-ID")
):
    context = UserContext(user_id=x_user_id, role=x_role, department_id=x_department_id)
    try:
        leave_service.update_request_status(context, request_id, data.status)
        return {"message": "Leave status updated"}
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))

@app.get("/leave/balance")
def get_leave_balance(
    x_role:str = Header(...,alias="X-User-Role"),
    x_user_id : int = Header(...,alias="X-User-ID"),
    x_department_id : Optional[int] = Header(None,alias="X-Department-ID")
):
    context = UserContext(user_id=x_user_id, role=x_role, department_id=x_department_id)
    try:
        return {"data": leave_service.get_leave_balance(context)}
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))

# --- Overtime Endpoints ---

@app.post("/overtime")
def create_overtime_request(
    data: OvertimeRequestCreate,
    x_role:str = Header(...,alias="X-User-Role"),
    x_user_id : int = Header(...,alias="X-User-ID"),
    x_department_id : Optional[int] = Header(None,alias="X-Department-ID")
):
    context = UserContext(user_id=x_user_id, role=x_role, department_id=x_department_id)
    try:
        new_id = overtime_service.create_overtime_request(context, data)
        return {"id": new_id, "message": "Overtime request created"}
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))

@app.get("/overtime")
def get_my_overtime(
    x_role:str = Header(...,alias="X-User-Role"),
    x_user_id : int = Header(...,alias="X-User-ID"),
    x_department_id : Optional[int] = Header(None,alias="X-Department-ID")
):
    context = UserContext(user_id=x_user_id, role=x_role, department_id=x_department_id)
    try:
        return {"data": overtime_service.get_my_overtime(context)}
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))

@app.get("/overtime/team")
def get_team_overtime(
    x_role:str = Header(...,alias="X-User-Role"),
    x_user_id : int = Header(...,alias="X-User-ID"),
    x_department_id : Optional[int] = Header(None,alias="X-Department-ID")
):
    context = UserContext(user_id=x_user_id, role=x_role, department_id=x_department_id)
    try:
        return {"data": overtime_service.get_team_overtime(context)}
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))

@app.put("/overtime/{request_id}/status")
def update_overtime_status(
    request_id: int,
    data: RequestStatusUpdate,
    x_role:str = Header(...,alias="X-User-Role"),
    x_user_id : int = Header(...,alias="X-User-ID"),
    x_department_id : Optional[int] = Header(None,alias="X-Department-ID")
):
    context = UserContext(user_id=x_user_id, role=x_role, department_id=x_department_id)
    try:
        overtime_service.update_status(context, request_id, data.status)
        return {"message": "Overtime status updated"}
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))





if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000 ,reload=True)















