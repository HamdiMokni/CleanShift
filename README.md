# Trash Duty Manager

A professional desktop application for managing employee trash duty assignments with random selection, history tracking, and comprehensive reporting.

## Features

✅ **Employee Management**
- Add, edit, and delete employees
- Duplicate name prevention
- Local JSON file storage (no external database)

✅ **Random Assignment System**
- Assign all employees or a specific number
- True randomization every time
- "Assign Again" for quick regeneration

✅ **Results & Export**
- Clean, organized results display
- Print-friendly HTML reports
- PDF export with professional formatting
- Excel export with styling
- Assignment history tracking

✅ **Statistics & Analytics**
- Track how many times each employee was assigned
- View last assignment date
- Comprehensive statistics dashboard

## Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package manager)

### Quick Start

1. **Clone or download the application files**

2. **(Optional) Enable PDF/Excel export:**

```bash
pip install reportlab openpyxl
```

3. **Run the application:**

```bash
python CleanShift.py
```

### Optional Dependencies

For full functionality, install these optional libraries:

```bash
# For PDF export
pip install reportlab

# For Excel export
pip install openpyxl
```

**Note:** The application will work without these libraries, but PDF/Excel export features will be disabled.

## Complete Installation Instructions

### Windows

1. **Install Python:**
   - Download from [python.org](https://www.python.org/downloads/)
   - Check "Add Python to PATH" during installation

2. **Open Command Prompt and navigate to the app folder:**
   ```cmd
   cd path\to\CleanShift
   ```

3. **(Optional) Install export helpers:**
   ```cmd
   pip install reportlab openpyxl
   ```

4. **Run the application:**
   ```cmd
   python CleanShift.py
   ```

### macOS / Linux

1. **Install Python (if not already installed):**
   ```bash
   # macOS (using Homebrew)
   brew install python3
   
   # Ubuntu/Debian
   sudo apt-get update
   sudo apt-get install python3 python3-pip
   ```

2. **Navigate to the app folder:**
   ```bash
   cd path/to/CleanShift
   ```

3. **(Optional) Install export helpers:**
   ```bash
   pip3 install reportlab openpyxl
   ```

4. **Run the application:**
   ```bash
   python3 CleanShift.py
   ```

## Creating a Standalone Executable

To create a standalone executable that doesn't require Python installation:

### Using PyInstaller

1. **Install PyInstaller:**
   ```bash
   pip install pyinstaller
   ```

2. **Create executable:**
   ```bash
   # Windows
   pyinstaller --onefile --windowed --name "TrashDutyManager" CleanShift.py
   
   # macOS/Linux
   pyinstaller --onefile --windowed --name "TrashDutyManager" CleanShift.py
   ```

3. **Find your executable:**
   - Windows: `dist\TrashDutyManager.exe`
   - macOS: `dist/TrashDutyManager.app`
   - Linux: `dist/TrashDutyManager`

> The JSON data file (`trash_duty_data.json`) is generated in the same folder where you run the executable. Make sure the user has write access to that location so assignments and employees can be saved.

### Using Auto-py-to-exe (Windows - GUI Method)

1. **Install auto-py-to-exe:**
   ```bash
   pip install auto-py-to-exe
   ```

2. **Launch GUI:**
   ```bash
   auto-py-to-exe
   ```

3. **Configure settings:**
   - Script Location: Select `CleanShift.py`
   - Onefile: One File
   - Console Window: Window Based
   - Click "CONVERT .PY TO .EXE"

## User Guide

### Adding Employees

1. Enter employee name in the "Add New Employee" section
2. Click "Add Employee" or press Enter
3. Employee appears in the list below

### Managing Employees

- **Edit:** Select an employee, click "Edit", modify the name, and save
- **Delete:** Select an employee, click "Delete", confirm the action
- **Statistics:** Click "Statistics" to view assignment history for all employees

### Generating Assignments

1. **Choose assignment mode:**
   - "Assign All Employees" - Randomly orders all employees
   - "Assign Specific Number" - Randomly selects X employees

2. **Click "Generate Assignment"**
   - Results appear in the right panel
   - Each employee gets a position number

3. **Regenerate:** Click "Assign Again" for a new random order

### Exporting Results

- **Print:** Opens HTML in browser for printing
- **Export to PDF:** Saves professionally formatted PDF
- **Export to Excel:** Saves spreadsheet with formatting
- **Save to History:** Records assignment in the JSON history for statistics

### Viewing Statistics

1. Click "Statistics" in the Employee Management panel
2. View:
   - Total times each employee was assigned
   - Last assignment date
   - Overall assignment distribution

## Project Structure

```
CleanShift/
│
├── CleanShift.py              # Main application file
└── README.md                  # Documentation
```

Runtime files created next to the executable/script:
- `trash_duty_data.json` – stores employees, history, and metadata
- `trash_duty_assignment.html` – temporary print/export artifact

## Data Storage (JSON)

All data lives inside `trash_duty_data.json` in the same folder as the executable/script.  
Structure overview:

- `employees`: list of employees (`id`, `name`, `created_at`, `active`)
- `assignment_history`: list of history records (`id`, `employee_id`, `assignment_date`, `position`)
- `next_employee_id` / `next_history_id`: internal counters used to keep IDs unique

Because everything is stored in a plain-text JSON file, you can back it up with simple copy/paste or version control. If the file ever becomes corrupted, the app automatically renames the broken file and recreates a clean one.

## Troubleshooting

### "No module named 'tkinter'"

**Linux/Ubuntu:**
```bash
sudo apt-get install python3-tk
```

**macOS:**
Tkinter should be included with Python. If not:
```bash
brew install python-tk
```

### PDF/Excel Export Not Working

Install optional dependencies:
```bash
pip install reportlab openpyxl
```

### "Storage Error" When Saving

- Ensure you have write permissions to the folder that contains `CleanShift.py` / the `.exe`
- If the JSON file is read-only, remove the flag or move the app to a writable directory
- The app automatically keeps a `.corrupted.json` backup if the data file can't be parsed

### Application Won't Start

1. Verify Python version: `python --version` (should be 3.7+)
2. Reinstall optional export helpers (if used): `pip install --force-reinstall reportlab openpyxl`
3. Check for error messages in the console

## Customization

### Changing Colors/Themes

Edit the `setup_styles()` method in `CleanShift.py`:

```python
def setup_styles(self):
    style = ttk.Style()
    style.theme_use('clam')  # Try: 'alt', 'default', 'classic'
    
    # Modify colors here
    style.configure('Title.TLabel', foreground='#your_color')
```

### Changing Data File Location

Point the storage class to a custom path when initializing `TrashDutyManager`:

```python
from pathlib import Path

custom_data_path = Path.home() / "Documents" / "trash_duty_data.json"
self.storage = FileStorageManager(custom_data_path)
```

### Adding Custom Export Formats

Extend the export methods in the `TrashDutyManager` class by adding new functions similar to `export_to_pdf()`.

## License

MIT License - Feel free to modify and distribute

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Review error messages in the console
3. Ensure all dependencies are installed

## Version History

**v1.0.0** (Initial Release)
- Employee management (add, edit, delete)
- Random assignment generation
- PDF/Excel export
- Assignment history and statistics
- Print-friendly HTML reports
- Modern, responsive UI

## Future Enhancements

Potential features for future versions:
- Email notification system
- Schedule/calendar integration
- Multi-user support
- Cloud backup
- Mobile companion app
- Customizable rotation rules
- Department/team grouping