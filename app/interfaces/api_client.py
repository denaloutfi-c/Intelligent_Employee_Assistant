import requests
import os
from typing import Dict, Any, Optional
from core.logger import get_logger


class APIClient:
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.logger = get_logger("interface.api_client")

    def get_employee_by_slack_id(self, slack_id: str) -> Optional[Dict[str, Any]]:

        try:
            url = f"{self.base_url}/employees/slack/{slack_id}"
            response = requests.get(url)
            if response.status_code == 200:
                return response.json().get("data")
            return None
        except Exception as e:
            self.logger.error(
                f"APIClient Error fetching employee by slack ID {slack_id}: {e}"
            )
            return None

    def get_employee_profile(
        self, target_id: int, headers: Dict[str, str]
    ) -> Optional[Dict[str, Any]]:
        """
        Calls GET /employees/{target_id} with headers for context
        """
        try:
            url = f"{self.base_url}/employee/{target_id}"
            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                return response.json().get("data")
            elif response.status_code == 403:
                raise PermissionError(response.json().get("detail"))
            return None
        except PermissionError:
            raise
        except Exception as e:
            self.logger.error(f"API Error: {e}")
            return None

    def get_salary(
        self, target_id: int, headers: Dict[str, str]
    ) -> Optional[Dict[str, Any]]:
        """
        Calls GET /salary/{target_id} with headers for context
        """
        try:
            url = f"{self.base_url}/salary/{target_id}"
            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                return response.json().get("data")
            elif response.status_code == 403:
                raise PermissionError(response.json().get("detail"))
            return None
        except PermissionError:
            raise
        except Exception as e:
            self.logger.error(f"API Error: {e}")
            return None

    def create_employee(
        self, data: Dict[str, Any], headers: Dict[str, str]
    ) -> Optional[Dict[str, Any]]:
        try:
            url = f"{self.base_url}/employee"
            response = requests.post(url, json=data, headers=headers)
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 403:
                return {"error": response.json().get("detail")}
            return None
        except Exception as e:
            self.logger.error(f"API Error creating employee: {e}")
            return None

    def update_employee(
        self, target_id: int, data: Dict[str, Any], headers: Dict[str, str]
    ) -> Optional[Dict[str, Any]]:
        try:
            url = f"{self.base_url}/employee/{target_id}"
            response = requests.put(url, json=data, headers=headers)
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 403:
                return {"error": response.json().get("detail")}
            return None
        except Exception as e:
            self.logger.error(f"API Error updating employee {target_id}: {e}")
            return None

    def update_salary(
        self, target_id: int, amount: float, headers: Dict[str, str]
    ) -> Optional[Dict[str, Any]]:
        try:
            url = f"{self.base_url}/salary/{target_id}"
            response = requests.put(url, json={"amount": amount}, headers=headers)
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 403:
                return {"error": response.json().get("detail")}
            return None
        except Exception as e:
            self.logger.error(f"API Error updating salary {target_id}: {e}")
            return None

    # --- Leave & Overtime ---

    def create_leave_request(
        self, data: Dict[str, Any], headers: Dict[str, str]
    ) -> Optional[Dict[str, Any]]:
        return self._post("leave", data, headers)

    def get_my_leaves(self, headers: Dict[str, str]) -> Optional[Dict[str, Any]]:
        return self._get("leave", headers)

    def get_team_leaves(self, headers: Dict[str, str]) -> Optional[Dict[str, Any]]:
        return self._get("leave/team", headers)

    def update_leave_status(
        self, request_id: int, status: str, headers: Dict[str, str]
    ) -> Optional[Dict[str, Any]]:
        return self._put(f"leave/{request_id}/status", {"status": status}, headers)

    def get_leave_balance(self, headers: Dict[str, str]) -> Optional[Dict[str, Any]]:
        return self._get("leave/balance", headers)

    def create_overtime_request(
        self, data: Dict[str, Any], headers: Dict[str, str]
    ) -> Optional[Dict[str, Any]]:
        return self._post("overtime", data, headers)

    def get_my_overtime(self, headers: Dict[str, str]) -> Optional[Dict[str, Any]]:
        return self._get("overtime", headers)

    def get_team_overtime(self, headers: Dict[str, str]) -> Optional[Dict[str, Any]]:
        return self._get("overtime/team", headers)

    def update_overtime_status(
        self, request_id: int, status: str, headers: Dict[str, str]
    ) -> Optional[Dict[str, Any]]:
        return self._put(f"overtime/{request_id}/status", {"status": status}, headers)

    # Helpers to reduce duplication
    def _get(self, endpoint, headers):
        try:
            response = requests.get(f"{self.base_url}/{endpoint}", headers=headers)
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 403:
                return {"error": response.json().get("detail")}
            return None
        except Exception as e:
            self.logger.error(f"API Error GET {endpoint}: {e}")
            return None

    def _post(self, endpoint, data, headers):
        try:
            response = requests.post(
                f"{self.base_url}/{endpoint}", json=data, headers=headers
            )
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 403:
                return {"error": response.json().get("detail")}
            return None
        except Exception as e:
            self.logger.error(f"API Error POST {endpoint}: {e}")
            return None

    def _put(self, endpoint, data, headers):
        try:
            response = requests.put(
                f"{self.base_url}/{endpoint}", json=data, headers=headers
            )
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 403:
                return {"error": response.json().get("detail")}
            return None
        except Exception as e:
            self.logger.error(f"API Error PUT {endpoint}: {e}")
            return None
