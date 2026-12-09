
import json
from pathlib import Path


class FileStorage:
    """
    Handles local JSON file persistence for the application.
    """

    DB_DIR = Path(__file__).resolve().parent.parent / "db"

    @classmethod
    def initialize(cls):
        """Create the database directory if it doesn't exist."""
        cls.DB_DIR.mkdir(parents=True, exist_ok=True)

    @classmethod
    def load(cls, filename):
        """Load data from a JSON file."""
        cls.initialize()

        file_path = cls.DB_DIR / filename

        if not file_path.exists():
            return []

        try:
            with open(file_path, "r", encoding="utf-8") as file:
                return json.load(file)

        except json.JSONDecodeError as exc:
            raise ValueError(
                f"Invalid JSON data in {filename}"
            ) from exc

    @classmethod
    def save(cls, filename, data):
        """Save data into a JSON file."""
        cls.initialize()

        file_path = cls.DB_DIR / filename
        temp_path = file_path.with_suffix(file_path.suffix + ".tmp")

        try:
            with open(temp_path, "w", encoding="utf-8") as file:
                json.dump(data, file, indent=4)

            temp_path.replace(file_path)

        except Exception:
            if temp_path.exists():
                temp_path.unlink()
            raise
