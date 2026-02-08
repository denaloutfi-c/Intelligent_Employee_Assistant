from policies.base import PolicyEngine

policy = PolicyEngine()


policy.add_rule(
    action="employee.read.full",
    condition=lambda ctx, resource: ctx.user_id == resource.id,
)
policy.add_rule(
    action="employee.read.full", condition=lambda ctx, resource: ctx.role == "hr"
)

# Rule: "Managers can read employees in their own department"
policy.add_rule(
    action="employee.read.full",
    condition=lambda ctx, resource: (
        ctx.role == "manager" and ctx.department_id == resource.department_id
    ),
)

# Rule: "Anyone can read limited profile of others"
policy.add_rule(
    action="employee.read.limited",
    condition=lambda ctx, resource: True,  # Allow all authenticated users
)


policy.add_rule(
    action="salary.read",
    condition=lambda ctx, resource: ctx.user_id == resource.employee_id,
)


policy.add_rule(
    action="salary.read", condition=lambda ctx, resource: ctx.role == "finance"
)

policy.add_rule(
    action="employee.update.full", condition=lambda ctx, resource: ctx.role == "hr"
)

policy.add_rule(
    action="employee.update.position",
    condition=lambda ctx, resource: (
        ctx.role == "manager"
        and ctx.department_id
        == resource.get(
            "department_id"
        )  # Note: resource here might be a dict or object depending on implementation
    ),
)

policy.add_rule(
    action="salary.update", condition=lambda ctx, resource: ctx.role == "finance"
)

policy.allow("hr", "employee.create")

# --- Leave & Overtime Policies ---

# Create
policy.add_rule(action="leave.create", condition=lambda ctx, r: True)
policy.add_rule(action="overtime.create", condition=lambda ctx, r: True)

# Read Self
policy.add_rule(
    action="leave.read.self", condition=lambda ctx, r: ctx.user_id == r.employee_id
)
policy.add_rule(
    action="overtime.read.self", condition=lambda ctx, r: ctx.user_id == r.employee_id
)
policy.add_rule(action="leave.read.balance", condition=lambda ctx, r: True)

# Read Team (Manager)
policy.add_rule(
    action="leave.read.team",
    condition=lambda ctx, r: ctx.role == "manager"
    and ctx.department_id == r.department_id,
)
policy.add_rule(
    action="overtime.read.team",
    condition=lambda ctx, r: ctx.role == "manager"
    and ctx.department_id == r.department_id,
)

# Update Status (Manager)
policy.add_rule(
    action="leave.update.status",
    condition=lambda ctx, r: ctx.role == "manager"
    and ctx.department_id == r.department_id,
)
policy.add_rule(
    action="overtime.update.status",
    condition=lambda ctx, r: ctx.role == "manager"
    and ctx.department_id == r.department_id,
)


"""
policy.allow("employee", "leave.request.create")
policy.allow("employee", "overtime.request.create")


policy.allow("hr", "employee.read.all")
policy.allow("hr", "employee.update.all")
policy.allow("hr", "salary.read.self")
policy.allow("hr", "salary.read.department_avg")
policy.allow("hr", "leave.update.status")
policy.allow("hr", "overtime.update.status")

policy.allow("manager", "employee.read.limited")
policy.allow("manager", "employee.update.structure")
policy.allow("manager", "leave.update.status")
policy.allow("manager", "overtime.update.status")


policy.allow("finance", "salary.read.all")
policy.allow("finance", "salary.update.all")
policy.allow("finance", "salary.delete.all")
"""
