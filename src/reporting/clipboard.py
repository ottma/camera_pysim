"""
Clipboard utilities for copying CSV data to clipboard.
"""
import platform
import subprocess
from typing import Optional


def copy_to_clipboard(text: str) -> bool:
    """
    Copy text to system clipboard.
    
    Args:
        text: Text to copy
        
    Returns:
        True if successful, False otherwise
    """
    system = platform.system()
    
    try:
        if system == "Darwin":  # macOS
            process = subprocess.Popen(
                ['pbcopy'],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            process.communicate(input=text.encode('utf-8'))
            return process.returncode == 0
        
        elif system == "Linux":
            # Try xclip first, then xsel
            try:
                process = subprocess.Popen(
                    ['xclip', '-selection', 'clipboard'],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
                process.communicate(input=text.encode('utf-8'))
                if process.returncode == 0:
                    return True
            except FileNotFoundError:
                pass
            
            # Try xsel as fallback
            try:
                process = subprocess.Popen(
                    ['xsel', '--clipboard', '--input'],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
                process.communicate(input=text.encode('utf-8'))
                return process.returncode == 0
            except FileNotFoundError:
                return False
        
        elif system == "Windows":
            process = subprocess.Popen(
                ['clip'],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                shell=True
            )
            process.communicate(input=text.encode('utf-8'))
            return process.returncode == 0
        
        else:
            return False
    
    except Exception as e:
        print(f"Warning: Could not copy to clipboard: {e}")
        return False


def copy_csv_to_clipboard(
    run_id: Optional[str] = None,
    run_ids: Optional[list[str]] = None,
    runs_dir: str = "data/runs",
    config_dir: str = "config",
    delimiter: str = "\t"
) -> bool:
    """
    Copy CSV data to clipboard.
    
    Args:
        run_id: Single run ID to export
        run_ids: List of run IDs to compare
        runs_dir: Directory containing run JSON files
        config_dir: Directory containing camera YAML config
        delimiter: CSV delimiter
        
    Returns:
        True if successful, False otherwise
    """
    from .csv import get_csv_string
    
    try:
        csv_content = get_csv_string(run_id, run_ids, runs_dir, config_dir, delimiter)
        return copy_to_clipboard(csv_content)
    except Exception as e:
        print(f"Error generating CSV: {e}")
        return False

