
import json
import uuid
from datetime import datetime, timezone

from team_base import TeamBase
from storage.file_storage import FileStorage


class TeamImplementation(TeamBase):

    TEAMS_FILE = "teams.json"
    USERS_FILE = "users.json"

    def _parse_request(self, request):
        """Parse and validate a JSON request object."""
        try:
            data = json.loads(request)
        except (json.JSONDecodeError, TypeError):
            raise ValueError("Invalid JSON request")

        if not isinstance(data, dict):
            raise ValueError("Request must be a JSON object")

        return data

    def _get_team(self, team_id, teams):
        """Find a team using its ID."""
        for team in teams:
            if team["id"] == team_id:
                return team

        raise ValueError("Team not found")

    def _get_user(self, user_id, users):
        """Find a user using their ID."""
        for user in users:
            if user["id"] == user_id:
                return user

        raise ValueError("User not found")

    # Create a team
    def create_team(self, request: str) -> str:
        data = self._parse_request(request)

        name = data.get("name")
        description = data.get("description")
        admin = data.get("admin")

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Team name is required")

        if not isinstance(description, str) or not description.strip():
            raise ValueError("Team description is required")

        if not isinstance(admin, str) or not admin.strip():
            raise ValueError("Team admin is required")

        name = name.strip()
        description = description.strip()
        admin = admin.strip()

        if len(name) > 64:
            raise ValueError("Team name cannot exceed 64 characters")

        if len(description) > 128:
            raise ValueError("Team description cannot exceed 128 characters")

        teams = FileStorage.load(self.TEAMS_FILE)
        users = FileStorage.load(self.USERS_FILE)

        if any(team["name"] == name for team in teams):
            raise ValueError("Team name already exists")

        self._get_user(admin, users)

        team_id = str(uuid.uuid4())

        team = {
            "id": team_id,
            "name": name,
            "description": description,
            "admin": admin,
            "users": [admin],
            "creation_time": datetime.now(timezone.utc).isoformat()
        }

        teams.append(team)
        FileStorage.save(self.TEAMS_FILE, teams)

        return json.dumps({"id": team_id})

    # List all teams
    def list_teams(self) -> str:
        teams = FileStorage.load(self.TEAMS_FILE)

        result = [
            {
                "name": team["name"],
                "description": team["description"],
                "creation_time": team["creation_time"],
                "admin": team["admin"]
            }
            for team in teams
        ]

        return json.dumps(result)


    # Describe a team
    def describe_team(self, request: str) -> str:
        data = self._parse_request(request)
        team_id = data.get("id")

        if not isinstance(team_id, str) or not team_id.strip():
            raise ValueError("Team ID is required")

        teams = FileStorage.load(self.TEAMS_FILE)
        team = self._get_team(team_id, teams)

        result = {
            "name": team["name"],
            "description": team["description"],
            "creation_time": team["creation_time"],
            "admin": team["admin"]
        }

        return json.dumps(result)

    # Update a team
    def update_team(self, request: str) -> str:
        data = self._parse_request(request)

        team_id = data.get("id")
        updated_team = data.get("team")

        if not isinstance(team_id, str) or not team_id.strip():
            raise ValueError("Team ID is required")

        if not isinstance(updated_team, dict):
            raise ValueError("Team details are required")

        name = updated_team.get("name")
        description = updated_team.get("description")
        admin = updated_team.get("admin")

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Team name is required")

        if not isinstance(description, str) or not description.strip():
            raise ValueError("Team description is required")

        if not isinstance(admin, str) or not admin.strip():
            raise ValueError("Team admin is required")

        name = name.strip()
        description = description.strip()
        admin = admin.strip()

        if len(name) > 64:
            raise ValueError("Team name cannot exceed 64 characters")

        if len(description) > 128:
            raise ValueError("Team description cannot exceed 128 characters")

        teams = FileStorage.load(self.TEAMS_FILE)
        users = FileStorage.load(self.USERS_FILE)

        team = self._get_team(team_id, teams)

        for existing_team in teams:
            if existing_team["id"] != team_id and existing_team["name"] == name:
                raise ValueError("Team name already exists")

        self._get_user(admin, users)

        team["name"] = name
        team["description"] = description
        team["admin"] = admin

        if admin not in team["users"]:
            team["users"].append(admin)

        FileStorage.save(self.TEAMS_FILE, teams)

        return json.dumps({"message": "Team updated successfully"})


    # Add users to a team
    def add_users_to_team(self, request: str):
        data = self._parse_request(request)

        team_id = data.get("id")
        user_ids = data.get("users")

        if not isinstance(team_id, str) or not team_id.strip():
            raise ValueError("Team ID is required")

        if not isinstance(user_ids, list):
            raise ValueError("Users must be provided as a list")

        if len(user_ids) > 50:
            raise ValueError("Cannot add more than 50 users at once")

        if any(not isinstance(uid, str) or not uid.strip() for uid in user_ids):
            raise ValueError("Invalid user ID")

        teams = FileStorage.load(self.TEAMS_FILE)
        users = FileStorage.load(self.USERS_FILE)

        team = self._get_team(team_id, teams)

        for user_id in user_ids:
            self._get_user(user_id, users)

        for user_id in user_ids:
            if user_id not in team["users"]:
                team["users"].append(user_id)

        FileStorage.save(self.TEAMS_FILE, teams)

        return json.dumps({"message": "Users added successfully"})

    # Remove users from a team
    def remove_users_from_team(self, request: str):
        data = self._parse_request(request)

        team_id = data.get("id")
        user_ids = data.get("users")

        if not isinstance(team_id, str) or not team_id.strip():
            raise ValueError("Team ID is required")

        if not isinstance(user_ids, list):
            raise ValueError("Users must be provided as a list")

        if len(user_ids) > 50:
            raise ValueError("Cannot remove more than 50 users at once")

        if any(not isinstance(uid, str) or not uid.strip() for uid in user_ids):
            raise ValueError("Invalid user ID")

        teams = FileStorage.load(self.TEAMS_FILE)
        team = self._get_team(team_id, teams)

        if team["admin"] in user_ids:
            raise ValueError("Cannot remove the team admin")

        for user_id in user_ids:
            if user_id not in team["users"]:
                raise ValueError(f"User {user_id} is not a member of this team")

        team["users"] = [
            user_id for user_id in team["users"]
            if user_id not in user_ids
        ]

        FileStorage.save(self.TEAMS_FILE, teams)

        return json.dumps({"message": "Users removed successfully"})


    # List users of a team
    def list_team_users(self, request: str):
        data = self._parse_request(request)

        team_id = data.get("id")

        if not isinstance(team_id, str) or not team_id.strip():
            raise ValueError("Team ID is required")

        teams = FileStorage.load(self.TEAMS_FILE)
        users = FileStorage.load(self.USERS_FILE)

        team = self._get_team(team_id, teams)

        result = []

        for user_id in team["users"]:
            user = self._get_user(user_id, users)

            result.append({
                "id": user["id"],
                "name": user["name"],
                "display_name": user["display_name"]
            })

        return json.dumps(result)
