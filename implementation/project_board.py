import json
import uuid
from datetime import datetime, timezone

from project_board_base import ProjectBoardBase
from storage.file_storage import FileStorage


class ProjectBoardImplementation(ProjectBoardBase):

    BOARDS_FILE = "boards.json"
    TASKS_FILE = "tasks.json"
    TEAMS_FILE = "teams.json"
    USERS_FILE = "users.json"

    # Helper: Parse JSON request
    def _parse_request(self, request):
        try:
            data = json.loads(request)
        except (json.JSONDecodeError, TypeError):
            raise ValueError("Invalid JSON request")

        if not isinstance(data, dict):
            raise ValueError("Request must be a JSON object")

        return data

    # Helper: Find a board
    def _get_board(self, board_id, boards):
        for board in boards:
            if board["id"] == board_id:
                return board

        raise ValueError("Board not found")

    # Helper: Find a team
    def _get_team(self, team_id, teams):
        for team in teams:
            if team["id"] == team_id:
                return team

        raise ValueError("Team not found")

    # Helper: Find a user
    def _get_user(self, user_id, users):
        for user in users:
            if user["id"] == user_id:
                return user

        raise ValueError("User not found")

    # Create a board
    def create_board(self, request: str):
        data = self._parse_request(request)

        name = data.get("name")
        description = data.get("description")
        team_id = data.get("team_id")

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Board name is required")

        if not isinstance(description, str) or not description.strip():
            raise ValueError("Board description is required")

        if not isinstance(team_id, str) or not team_id.strip():
            raise ValueError("Team ID is required")

        name = name.strip()
        description = description.strip()
        team_id = team_id.strip()

        if len(name) > 64:
            raise ValueError("Board name cannot exceed 64 characters")

        if len(description) > 128:
            raise ValueError("Board description cannot exceed 128 characters")

        boards = FileStorage.load(self.BOARDS_FILE)
        teams = FileStorage.load(self.TEAMS_FILE)

        self._get_team(team_id, teams)

        # Board name must be unique within its team
        for board in boards:
            if board["team_id"] == team_id and board["name"] == name:
                raise ValueError("Board name already exists for this team")

        # Use supplied creation time or generate one
        creation_time = data.get("creation_time")

        if not isinstance(creation_time, str) or not creation_time.strip():
            creation_time = datetime.now(timezone.utc).isoformat()
        else:
            creation_time = creation_time.strip()

        board_id = str(uuid.uuid4())

        board = {
            "id": board_id,
            "name": name,
            "description": description,
            "team_id": team_id,
            "creation_time": creation_time,
            "status": "OPEN",
            "end_time": None
        }

        boards.append(board)

        FileStorage.save(self.BOARDS_FILE, boards)

        return json.dumps({"id": board_id})

    # Close a board
    def close_board(self, request: str) -> str:
        data = self._parse_request(request)

        board_id = data.get("id")

        if not isinstance(board_id, str) or not board_id.strip():
            raise ValueError("Board ID is required")

        board_id = board_id.strip()

        boards = FileStorage.load(self.BOARDS_FILE)
        tasks = FileStorage.load(self.TASKS_FILE)

        board = self._get_board(board_id, boards)

        if board["status"] == "CLOSED":
            raise ValueError("Board is already closed")

        # All tasks must be COMPLETE before closing
        board_tasks = [
            task for task in tasks
            if task["board_id"] == board_id
        ]

        if any(task["status"] != "COMPLETE" for task in board_tasks):
            raise ValueError("Cannot close board: All tasks must be COMPLETE")

        board["status"] = "CLOSED"
        board["end_time"] = datetime.now(timezone.utc).isoformat()

        FileStorage.save(self.BOARDS_FILE, boards)

        return json.dumps({
            "message": "Board closed successfully"
        })

    # Add a task to a board
    def add_task(self, request: str) -> str:
        data = self._parse_request(request)

        board_id = data.get("board_id")
        title = data.get("title")
        description = data.get("description")
        user_id = data.get("user_id")
        creation_time = data.get("creation_time")

        if not isinstance(board_id, str) or not board_id.strip():
            raise ValueError("Board ID is required")

        if not isinstance(title, str) or not title.strip():
            raise ValueError("Task title is required")

        if not isinstance(description, str) or not description.strip():
            raise ValueError("Task description is required")

        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("User ID is required")

        board_id = board_id.strip()
        title = title.strip()
        description = description.strip()
        user_id = user_id.strip()

        if len(title) > 64:
            raise ValueError("Task title cannot exceed 64 characters")

        if len(description) > 128:
            raise ValueError("Task description cannot exceed 128 characters")

        boards = FileStorage.load(self.BOARDS_FILE)
        tasks = FileStorage.load(self.TASKS_FILE)
        teams = FileStorage.load(self.TEAMS_FILE)
        users = FileStorage.load(self.USERS_FILE)

        board = self._get_board(board_id, boards)

        if board["status"] != "OPEN":
            raise ValueError("Cannot add tasks to a closed board")

        team = self._get_team(board["team_id"], teams)
        self._get_user(user_id, users)

        if user_id not in team["users"]:
            raise ValueError("User is not a member of this team")

        # Task title must be unique within its board
        for task in tasks:
            if task["board_id"] == board_id and task["title"] == title:
                raise ValueError("Task title already exists for this board")

        if not isinstance(creation_time, str) or not creation_time.strip():
            creation_time = datetime.now(timezone.utc).isoformat()
        else:
            creation_time = creation_time.strip()

        task_id = str(uuid.uuid4())

        task = {
            "id": task_id,
            "board_id": board_id,
            "title": title,
            "description": description,
            "user_id": user_id,
            "creation_time": creation_time,
            "status": "OPEN"
        }

        tasks.append(task)

        FileStorage.save(self.TASKS_FILE, tasks)

        return json.dumps({"id": task_id})

    # Update task status
    def update_task_status(self, request: str):
        data = self._parse_request(request)

        task_id = data.get("id")
        status = data.get("status")

        if not isinstance(task_id, str) or not task_id.strip():
            raise ValueError("Task ID is required")

        task_id = task_id.strip()

        if not isinstance(status, str) or status not in [
            "OPEN", "IN_PROGRESS", "COMPLETE"
        ]:
            raise ValueError("Invalid task status")

        tasks = FileStorage.load(self.TASKS_FILE)

        task = None

        for item in tasks:
            if item["id"] == task_id:
                task = item
                break

        if task is None:
            raise ValueError("Task not found")

        boards = FileStorage.load(self.BOARDS_FILE)
        board = self._get_board(task["board_id"], boards)

        if board["status"] != "OPEN":
            raise ValueError("Cannot update tasks on a closed board")

        task["status"] = status

        FileStorage.save(self.TASKS_FILE, tasks)

        return json.dumps({
            "message": "Task status updated successfully"
        })

    # List all open boards for a team
    def list_boards(self, request: str) -> str:
        data = self._parse_request(request)

        team_id = data.get("id")

        if not isinstance(team_id, str) or not team_id.strip():
            raise ValueError("Team ID is required")

        team_id = team_id.strip()

        teams = FileStorage.load(self.TEAMS_FILE)
        boards = FileStorage.load(self.BOARDS_FILE)

        self._get_team(team_id, teams)

        result = [
            {
                "id": board["id"],
                "name": board["name"]
            }
            for board in boards
            if board["team_id"] == team_id
            and board["status"] == "OPEN"
        ]

        return json.dumps(result)

    # Export board to a text file
    def export_board(self, request: str) -> str:
        data = self._parse_request(request)

        board_id = data.get("id")

        if not isinstance(board_id, str) or not board_id.strip():
            raise ValueError("Board ID is required")

        board_id = board_id.strip()

        boards = FileStorage.load(self.BOARDS_FILE)
        tasks = FileStorage.load(self.TASKS_FILE)
        teams = FileStorage.load(self.TEAMS_FILE)
        users = FileStorage.load(self.USERS_FILE)

        board = self._get_board(board_id, boards)
        team = self._get_team(board["team_id"], teams)

        board_tasks = [
            task for task in tasks
            if task["board_id"] == board_id
        ]

        output_dir = FileStorage.DB_DIR.parent / "out"
        output_dir.mkdir(parents=True, exist_ok=True)

        filename = f"board_{board_id}.txt"
        file_path = output_dir / filename

        lines = [
            "=" * 55,
            f"PROJECT BOARD: {board['name']}",
            "=" * 55,
            f"Description : {board['description']}",
            f"Team        : {team['name']}",
            f"Status      : {board['status']}",
            f"Created     : {board['creation_time']}",
            f"Closed      : {board['end_time'] or 'Not closed'}",
            "",
            f"TOTAL TASKS: {len(board_tasks)}",
            "-" * 55
        ]

        if not board_tasks:
            lines.append("No tasks available.")

        for index, task in enumerate(board_tasks, start=1):
            user = self._get_user(task["user_id"], users)

            lines.extend([
                f"\nTask {index}: {task['title']}",
                f"Description : {task['description']}",
                f"Assigned To : {user['display_name']}",
                f"Status      : {task['status']}",
                f"Created     : {task['creation_time']}",
                "-" * 55
            ])

        with open(file_path, "w", encoding="utf-8") as file:
            file.write("\n".join(lines))

        return json.dumps({"out_file": filename})