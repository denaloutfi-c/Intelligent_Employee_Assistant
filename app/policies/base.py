from typing import Any, Callable, Dict, List


class PolicyEngine:
    def __init__(self):
        # role_based :("role","action")
        self.rules = set()
        # logic_based {"action":[check_function]}
        self.logic_rules: Dict[str, list[Callable]] = {}

    def allow(self, role: str, action: str):
        """static RBAC rule"""
        self.rules.add((role, action))

    def can(self, subject: Any, action: str, resource: Any = None) -> bool:
        """check permission
        if subject(role or usercontext) is allowed to perform the action"""
        role = subject if isinstance(subject, str) else subject.role
        # RBAC
        if (role, action) in self.rules:
            return True
        # ABAC
        if action not in self.logic_rules:
            return False
        if isinstance(subject, str):
            return False

        for check_func in self.logic_rules[action]:
            try:
                if check_func(subject, resource):
                    return True
            except Exception as e:
                continue

        return False

    def add_rule(self, action: str, condition: Callable):
        """dynamic ABAC Rule"""
        if action not in self.logic_rules:
            self.logic_rules[action] = []
        self.logic_rules[action].append(condition)
