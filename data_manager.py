import json
import os
from typing import List, Dict, Any
from datetime import datetime

DATA_FILE = "work_permit_history.json"

def load_history() -> List[Dict[str, Any]]:
    """Loads all accumulated history rows from a JSON file."""
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            # Handle migration from old session-based format
            if data and isinstance(data[0], list):
                # Old format: list of sessions, flatten to list of rows
                flattened = []
                for session in data:
                    for row in session:
                        flattened.append(row)
                return flattened
            return data
    except (json.JSONDecodeError, IOError):
        return []

def save_history(history: List[Dict[str, Any]]):
    """Saves the entire history to the file."""
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
    except IOError as e:
        print(f"Error saving history: {e}")

def add_rows_to_history(rows: List[Dict[str, Any]]):
    """Appends new rows to the history (at the beginning for newest-first order)."""
    if not rows:
        return
    
    history = load_history()
    
    # Add timestamp to each row
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    for row in rows:
        row['_timestamp'] = timestamp
    
    # Prepend new rows (newest first)
    history = rows + history
    
    # Limit to last 100 rows to prevent file bloat
    history = history[:100]
    
    save_history(history)

def get_all_history() -> List[Dict[str, Any]]:
    """Returns all accumulated history rows."""
    return load_history()

def get_last_session() -> List[Dict[str, Any]]:
    """For backward compatibility: returns recent rows (last 10)."""
    history = load_history()
    return history[:10] if history else []

def delete_row_from_history(row_index: int) -> List[Dict[str, Any]]:
    """Deletes a specific row from history by index."""
    history = load_history()
    if 0 <= row_index < len(history):
        history.pop(row_index)
        save_history(history)
    return history

# Legacy function - now calls add_rows_to_history
def save_session(session_data: List[Dict[str, Any]]):
    """Saves rows to history (appends, doesn't replace)."""
    add_rows_to_history(session_data)

SETTINGS_FILE = "settings.json"

def load_settings() -> Dict[str, str]:
    """Loads application settings (email, subject)."""
    if not os.path.exists(SETTINGS_FILE):
        return {}
    try:
        with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {}

def save_settings(recipient: str, subject: str):
    """Saves application settings."""
    settings = {
        "recipient": recipient,
        "subject": subject
    }
    try:
        with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(settings, f, ensure_ascii=False, indent=2)
    except IOError as e:
        print(f"Error saving settings: {e}")
