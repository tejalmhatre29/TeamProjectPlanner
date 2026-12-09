# Team Project Planner

## Final Submission
Download the complete project ZIP:
**TeamProjectPlanner.zip** (available in the repository's main page).

## Overview
A Django-based API application for managing users, teams, project boards, and tasks. Uses JSON file-based storage for data persistence.

## Features
- **User Management:** Create, update, list, and describe users.
- **Team Management:** Create teams, manage members, and assign administrators.
- **Project Boards:** Create, list, close, and export project boards.
- **Task Management:** Add tasks, assign users, and update task statuses.

## Technology Stack
- Python
- Django
- JSON file storage

## Project Structure
```
TeamProjectPlanner/
├── api/                 # Django API endpoints
├── config/              # Django configuration
├── implementation/      # Core business logic
├── storage/             # File storage utility
├── db/                  # JSON data files
├── out/                 # Exported board reports
├── user_base.py
├── team_base.py
├── project_board_base.py
├── ProblemStatement.md
├── manage.py
├── requirements.txt
└── README.md
```

## Setup and Execution

1. Clone the repository:
  git clone https://github.com/tejalmhatre29/TeamProjectPlanner.git

2. Create and activate a virtual environment:
   
   py -m venv venv
   .\venv\Scripts\Activate.ps1

3. Install dependencies:
 
   pip install -r requirements.txt

4. Apply migrations and start the server:

   py manage.py migrate
   py manage.py runserver


## API Usage

Base URL: `http://127.0.0.1:8000/api/`

All endpoints accept POST requests with JSON input where required.

- `/api/users/<action>/`
- `/api/teams/<action>/`
- `/api/boards/<action>/`

Invalid requests return JSON error responses with appropriate HTTP status codes.

## Data Persistence

- Application data is stored in JSON files inside `db/`.
- Exported board reports are saved as text files inside `out/`.

## Assumptions
- UUIDs identify users, teams, boards, and tasks.
- Timestamps use UTC ISO 8601 format.
- Team administrators must be existing users and are included in their teams.
- Tasks can only be assigned to members of the board's team.
- Task titles are unique within a board.
- Boards can only be closed when all tasks are complete.
- `add_task` requires a `board_id` to identify its parent board, although it is absent from the provided method example.
- `list_boards` returns open boards only.
