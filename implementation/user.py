
import json
import uuid
from datetime import datetime, timezone

from user_base import UserBase
from storage.file_storage import FileStorage


class UserImplementation(UserBase):

    USERS_FILE = "users.json"
    TEAMS_FILE = "teams.json"

    def create_user(self, request: str) -> str:
        """
        Create a new user.

        Constraints:
        - Username must be unique.
        - Username maximum length: 64 characters.
        - Display name maximum length: 64 characters.
        """

        try:
            data = json.loads(request)
        except (json.JSONDecodeError, TypeError) as exc:
            raise ValueError("Invalid JSON request") from exc

        if not isinstance(data, dict):
            raise ValueError("Request must be a JSON object")

        name = data.get("name")
        display_name = data.get("display_name")

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Username is required")

        if not isinstance(display_name, str) or not display_name.strip():
            raise ValueError("Display name is required")

        name = name.strip()
        display_name = display_name.strip()

        if len(name) > 64:
            raise ValueError("Username cannot exceed 64 characters")

        if len(display_name) > 64:
            raise ValueError("Display name cannot exceed 64 characters")

        users = FileStorage.load(self.USERS_FILE)

        if any(user["name"] == name for user in users):
            raise ValueError("Username already exists")

        user_id = str(uuid.uuid4())

        new_user = {
            "id": user_id,
            "name": name,
            "display_name": display_name,
            "creation_time": datetime.now(timezone.utc).isoformat()
        }

        users.append(new_user)

        FileStorage.save(self.USERS_FILE, users)

        return json.dumps({"id": user_id})


    def list_users(self) -> str:
        users = FileStorage.load(self.USERS_FILE)

        result = []

        for user in users:
            result.append({
                "name": user["name"],
                "display_name": user["display_name"],
                "creation_time": user["creation_time"]
            })

        return json.dumps(result)      

    def describe_user(self, request: str) -> str:
        try:
            data = json.loads(request)
        except (json.JSONDecodeError, TypeError) as exc:
            raise ValueError("Invalid JSON request") from exc

        if not isinstance(data, dict):
            raise ValueError("Request must be a JSON object")

        user_id = data.get("id")

        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("User ID is required")

        users = FileStorage.load(self.USERS_FILE)

        for user in users:
            if user["id"] == user_id:
                return json.dumps({
                    "name": user["name"],
                    "description": user["display_name"],
                    "creation_time": user["creation_time"]
                })

        raise ValueError("User not found")

    def update_user(self, request: str) -> str:
        try:
            data = json.loads(request)
        except (json.JSONDecodeError, TypeError) as exc:
            raise ValueError("Invalid JSON request") from exc

        if not isinstance(data, dict):
            raise ValueError("Request must be a JSON object")

        user_id = data.get("id")
        updated_user = data.get("user")

        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("User ID is required")

        if not isinstance(updated_user, dict):
            raise ValueError("User details are required")

        display_name = updated_user.get("display_name")

        if not isinstance(display_name, str) or not display_name.strip():
            raise ValueError("Display name is required")

        display_name = display_name.strip()

        if len(display_name) > 128:
            raise ValueError("Display name cannot exceed 128 characters")

        users = FileStorage.load(self.USERS_FILE)

        for user in users:
            if user["id"] == user_id:
                user["display_name"] = display_name
                FileStorage.save(self.USERS_FILE, users)
                return json.dumps({"message": "User updated successfully"})

        raise ValueError("User not found")

    def get_user_teams(self, request: str) -> str:
        try:
            data = json.loads(request)
        except (json.JSONDecodeError, TypeError) as exc:
            raise ValueError("Invalid JSON request") from exc

        if not isinstance(data, dict):
            raise ValueError("Request must be a JSON object")

        user_id = data.get("id")

        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("User ID is required")

        users = FileStorage.load(self.USERS_FILE)

        if not any(user["id"] == user_id for user in users):
            raise ValueError("User not found")

        teams = FileStorage.load(self.TEAMS_FILE)

        result = []

        for team in teams:
            if user_id in team.get("users", []):
                result.append({
                    "name": team["name"],
                    "description": team["description"],
                    "creation_time": team["creation_time"]
                })

        return json.dumps(result)