"""
Trash Duty Manager - Desktop Application
A complete employee management and random assignment system for trash duty scheduling.

Author: Assistant
Version: 1.0.0
License: MIT
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import random
from datetime import datetime
import os
from pathlib import Path

# Optional imports for export functionality
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib import colors
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

try:
    import openpyxl
    from openpyxl.styles import Font, Alignment, PatternFill
    EXCEL_AVAILABLE = True
except ImportError:
    EXCEL_AVAILABLE = False


class FileStorageManager:
    """Handles persistence using a local JSON file."""

    def __init__(self, data_file="trash_duty_data.json"):
        """Initialize file-based storage."""
        default_path = Path(__file__).with_name(data_file)
        self.data_file = Path(data_file)
        if not self.data_file.is_absolute():
            self.data_file = default_path

        self.data = {}
        self.load_data()

    def _default_data(self):
        return {
            "employees": [],
            "assignment_history": [],
            "next_employee_id": 1,
            "next_history_id": 1,
        }

    def load_data(self):
        """Load data from JSON, creating the file if needed."""
        if not self.data_file.exists():
            self.data = self._default_data()
            self.save_data()
            return

        try:
            with open(self.data_file, "r", encoding="utf-8") as file:
                self.data = json.load(file)
        except (json.JSONDecodeError, OSError) as exc:
            messagebox.showerror(
                "Storage Error",
                f"Data file is unreadable. A fresh file will be created.\n\nDetails: {exc}",
            )
            backup_path = self.data_file.with_suffix(".corrupted.json")
            try:
                self.data_file.replace(backup_path)
            except OSError:
                pass
            self.data = self._default_data()

        self._ensure_defaults()
        self.save_data()

    def _ensure_defaults(self):
        """Guarantee required keys are present in the loaded data."""
        defaults = self._default_data()
        for key, value in defaults.items():
            self.data.setdefault(key, value if not isinstance(value, list) else list(value))

    def save_data(self):
        """Persist current data to disk."""
        try:
            self.data_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.data_file, "w", encoding="utf-8") as file:
                json.dump(self.data, file, indent=2)
            return True
        except OSError as exc:
            messagebox.showerror("Storage Error", f"Failed to save data: {exc}")
            return False

    def _name_exists(self, name, exclude_id=None):
        """Check if a name already exists (case-insensitive)."""
        normalized = name.lower()
        for employee in self.data["employees"]:
            if exclude_id and employee["id"] == exclude_id:
                continue
            if employee["name"].lower() == normalized:
                return True
        return False

    def add_employee(self, name):
        """Add a new employee to the storage."""
        normalized = name.strip()
        if not normalized:
            messagebox.showwarning("Invalid Input", "Employee name cannot be blank.")
            return False

        if self._name_exists(normalized):
            messagebox.showerror("Duplicate Entry", f"Employee '{normalized}' already exists!")
            return False

        new_employee = {
            "id": self.data["next_employee_id"],
            "name": normalized,
            "created_at": datetime.now().isoformat(),
            "active": True,
        }
        self.data["employees"].append(new_employee)
        self.data["next_employee_id"] += 1
        return self.save_data()

    def get_all_employees(self):
        """Retrieve all active employees."""
        active_employees = [
            (employee["id"], employee["name"])
            for employee in self.data["employees"]
            if employee.get("active", True)
        ]
        return sorted(active_employees, key=lambda item: item[1].lower())

    def update_employee(self, employee_id, new_name):
        """Update an employee's name."""
        normalized = new_name.strip()
        if not normalized:
            messagebox.showwarning("Invalid Input", "Employee name cannot be blank.")
            return False

        if self._name_exists(normalized, exclude_id=employee_id):
            messagebox.showerror("Duplicate Entry", f"Employee '{normalized}' already exists!")
            return False

        for employee in self.data["employees"]:
            if employee["id"] == employee_id:
                employee["name"] = normalized
                return self.save_data()

        messagebox.showerror("Storage Error", "Unable to find the selected employee.")
        return False

    def delete_employee(self, employee_id):
        """Mark an employee as inactive."""
        for employee in self.data["employees"]:
            if employee["id"] == employee_id and employee.get("active", True):
                employee["active"] = False
                return self.save_data()

        messagebox.showerror("Storage Error", "Unable to delete the selected employee.")
        return False

    def save_assignment(self, assignments):
        """Save assignment history to the JSON storage."""
        if not assignments:
            return False

        timestamp = datetime.now().isoformat()
        for position, (emp_id, _) in enumerate(assignments, 1):
            record = {
                "id": self.data["next_history_id"],
                "employee_id": emp_id,
                "assignment_date": timestamp,
                "position": position,
            }
            self.data["assignment_history"].append(record)
            self.data["next_history_id"] += 1

        return self.save_data()

    def get_statistics(self):
        """Get assignment statistics for all active employees."""
        stats = []
        history_map = {}
        for record in self.data["assignment_history"]:
            history_map.setdefault(record["employee_id"], []).append(record)

        for employee in self.data["employees"]:
            if not employee.get("active", True):
                continue

            assignments = history_map.get(employee["id"], [])
            last_assigned = None
            if assignments:
                last_assigned = max(assignments, key=lambda item: item["assignment_date"])["assignment_date"]

            stats.append((employee["name"], len(assignments), last_assigned))

        stats.sort(key=lambda item: item[0].lower())
        return stats

    def close(self):
        """Placeholder for compatibility with the previous interface."""
        self.save_data()


class TrashDutyManager:
    """Main application class for Trash Duty Manager"""
    
    def __init__(self, root):
        """Initialize the application"""
        self.root = root
        self.root.title("Trash Duty Manager")
        self.root.geometry("1000x700")
        
        # Initialize local storage
        self.storage = FileStorageManager()
        
        # Current assignment list
        self.current_assignment = []
        
        # Configure style
        self.setup_styles()
        
        # Create UI
        self.create_widgets()
        
        # Load initial data
        self.refresh_employee_list()
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def setup_styles(self):
        """Configure ttk styles for modern appearance"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors
        style.configure('Title.TLabel', font=('Arial', 16, 'bold'), foreground='#2c3e50')
        style.configure('Header.TLabel', font=('Arial', 12, 'bold'), foreground='#34495e')
        style.configure('Action.TButton', font=('Arial', 10), padding=10)
        style.configure('Primary.TButton', font=('Arial', 10, 'bold'), padding=10)
    
    def create_widgets(self):
        """Create all UI widgets"""
        # Main container with padding
        main_container = ttk.Frame(self.root, padding="10")
        main_container.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights for responsiveness
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_container.columnconfigure(1, weight=1)
        main_container.rowconfigure(1, weight=1)
        
        # Left panel - Employee Management
        self.create_employee_panel(main_container)
        
        # Right panel - Assignment and Results
        self.create_assignment_panel(main_container)
    
    def create_employee_panel(self, parent):
        """Create employee management panel"""
        # Employee panel frame
        emp_frame = ttk.LabelFrame(parent, text="Employee Management", padding="10")
        emp_frame.grid(row=0, column=0, rowspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))
        
        # Add employee section
        ttk.Label(emp_frame, text="Add New Employee:", style='Header.TLabel').grid(
            row=0, column=0, columnspan=2, sticky=tk.W, pady=(0, 10))
        
        ttk.Label(emp_frame, text="Name:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.employee_name_entry = ttk.Entry(emp_frame, width=30)
        self.employee_name_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)
        self.employee_name_entry.bind('<Return>', lambda e: self.add_employee())
        
        ttk.Button(emp_frame, text="Add Employee", command=self.add_employee, 
                  style='Primary.TButton').grid(row=2, column=0, columnspan=2, pady=10)
        
        # Employee list section
        ttk.Label(emp_frame, text="Current Employees:", style='Header.TLabel').grid(
            row=3, column=0, columnspan=2, sticky=tk.W, pady=(20, 10))
        
        # Listbox with scrollbar
        list_frame = ttk.Frame(emp_frame)
        list_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.employee_listbox = tk.Listbox(list_frame, yscrollcommand=scrollbar.set, 
                                          height=15, font=('Arial', 10))
        self.employee_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.employee_listbox.yview)
        
        # Employee action buttons
        btn_frame = ttk.Frame(emp_frame)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=10)
        
        ttk.Button(btn_frame, text="Edit", command=self.edit_employee, 
                  style='Action.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Delete", command=self.delete_employee, 
                  style='Action.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Statistics", command=self.show_statistics, 
                  style='Action.TButton').pack(side=tk.LEFT, padx=5)
        
        # Configure grid weights
        emp_frame.columnconfigure(1, weight=1)
        emp_frame.rowconfigure(4, weight=1)
    
    def create_assignment_panel(self, parent):
        """Create assignment and results panel"""
        # Assignment controls frame
        assign_frame = ttk.LabelFrame(parent, text="Random Assignment", padding="10")
        assign_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 5))
        
        ttk.Label(assign_frame, text="Select Assignment Options:", 
                 style='Header.TLabel').grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=(0, 10))
        
        # Assignment options
        self.assignment_mode = tk.StringVar(value="all")
        
        ttk.Radiobutton(assign_frame, text="Assign All Employees", 
                       variable=self.assignment_mode, value="all", 
                       command=self.toggle_count_entry).grid(row=1, column=0, sticky=tk.W, pady=5)
        
        ttk.Radiobutton(assign_frame, text="Assign Specific Number:", 
                       variable=self.assignment_mode, value="specific", 
                       command=self.toggle_count_entry).grid(row=2, column=0, sticky=tk.W, pady=5)
        
        self.count_entry = ttk.Entry(assign_frame, width=10, state='disabled')
        self.count_entry.grid(row=2, column=1, sticky=tk.W, pady=5, padx=(5, 0))
        
        # Assignment buttons
        btn_frame = ttk.Frame(assign_frame)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=20)
        
        ttk.Button(btn_frame, text="Generate Assignment", command=self.generate_assignment, 
                  style='Primary.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Assign Again", command=self.generate_assignment, 
                  style='Action.TButton').pack(side=tk.LEFT, padx=5)
        
        # Results frame
        results_frame = ttk.LabelFrame(parent, text="Assignment Results", padding="10")
        results_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Results treeview
        tree_frame = ttk.Frame(results_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        tree_scroll = ttk.Scrollbar(tree_frame)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.results_tree = ttk.Treeview(tree_frame, columns=('Position', 'Employee'), 
                                         show='headings', yscrollcommand=tree_scroll.set, height=12)
        self.results_tree.heading('Position', text='Position')
        self.results_tree.heading('Employee', text='Employee Name')
        self.results_tree.column('Position', width=100, anchor=tk.CENTER)
        self.results_tree.column('Employee', width=300, anchor=tk.W)
        self.results_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scroll.config(command=self.results_tree.yview)
        
        # Export buttons
        export_frame = ttk.Frame(results_frame)
        export_frame.pack(pady=5)
        
        ttk.Button(export_frame, text="Print", command=self.print_results, 
                  style='Action.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(export_frame, text="Export to PDF", command=self.export_to_pdf, 
                  style='Action.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(export_frame, text="Export to Excel", command=self.export_to_excel, 
                  style='Action.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(export_frame, text="Save to History", command=self.save_to_history, 
                  style='Action.TButton').pack(side=tk.LEFT, padx=5)
        
        # Configure grid weights
        assign_frame.columnconfigure(0, weight=1)
        results_frame.columnconfigure(0, weight=1)
    
    def toggle_count_entry(self):
        """Enable/disable count entry based on selection"""
        if self.assignment_mode.get() == "specific":
            self.count_entry.config(state='normal')
        else:
            self.count_entry.config(state='disabled')
    
    def add_employee(self):
        """Add a new employee to the database"""
        name = self.employee_name_entry.get().strip()
        
        if not name:
            messagebox.showwarning("Invalid Input", "Please enter an employee name.")
            return
        
        if self.storage.add_employee(name):
            self.employee_name_entry.delete(0, tk.END)
            self.refresh_employee_list()
            messagebox.showinfo("Success", f"Employee '{name}' added successfully!")
    
    def refresh_employee_list(self):
        """Refresh the employee listbox"""
        self.employee_listbox.delete(0, tk.END)
        employees = self.storage.get_all_employees()
        
        for emp_id, name in employees:
            self.employee_listbox.insert(tk.END, name)
    
    def edit_employee(self):
        """Edit selected employee"""
        selection = self.employee_listbox.curselection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select an employee to edit.")
            return
        
        index = selection[0]
        current_name = self.employee_listbox.get(index)
        employees = self.storage.get_all_employees()
        emp_id = employees[index][0]
        
        # Create edit dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Employee")
        dialog.geometry("300x150")
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="Edit Employee Name:", style='Header.TLabel').pack(pady=10)
        
        name_entry = ttk.Entry(dialog, width=30)
        name_entry.pack(pady=10)
        name_entry.insert(0, current_name)
        name_entry.select_range(0, tk.END)
        name_entry.focus()
        
        def save_changes():
            new_name = name_entry.get().strip()
            if new_name and self.storage.update_employee(emp_id, new_name):
                self.refresh_employee_list()
                dialog.destroy()
                messagebox.showinfo("Success", "Employee updated successfully!")
        
        name_entry.bind('<Return>', lambda e: save_changes())
        
        btn_frame = ttk.Frame(dialog)
        btn_frame.pack(pady=10)
        
        ttk.Button(btn_frame, text="Save", command=save_changes, 
                  style='Primary.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=dialog.destroy, 
                  style='Action.TButton').pack(side=tk.LEFT, padx=5)
    
    def delete_employee(self):
        """Delete selected employee"""
        selection = self.employee_listbox.curselection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select an employee to delete.")
            return
        
        index = selection[0]
        name = self.employee_listbox.get(index)
        employees = self.storage.get_all_employees()
        emp_id = employees[index][0]
        
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{name}'?"):
            if self.storage.delete_employee(emp_id):
                self.refresh_employee_list()
                messagebox.showinfo("Success", "Employee deleted successfully!")
    
    def generate_assignment(self):
        """Generate random assignment based on options"""
        employees = self.storage.get_all_employees()
        
        if not employees:
            messagebox.showwarning("No Employees", "Please add employees before generating assignments.")
            return
        
        # Determine how many to assign
        if self.assignment_mode.get() == "all":
            count = len(employees)
        else:
            try:
                count = int(self.count_entry.get())
                if count <= 0 or count > len(employees):
                    messagebox.showerror("Invalid Count", 
                                       f"Please enter a number between 1 and {len(employees)}.")
                    return
            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter a valid number.")
                return
        
        # Generate random assignment
        selected = random.sample(employees, count)
        self.current_assignment = selected
        
        # Display results
        self.display_results(selected)
    
    def display_results(self, assignment):
        """Display assignment results in the treeview"""
        # Clear existing items
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        
        # Add new items
        for position, (emp_id, name) in enumerate(assignment, 1):
            self.results_tree.insert('', tk.END, values=(f"#{position}", name))
    
    def print_results(self):
        """Generate and open HTML file for printing"""
        if not self.current_assignment:
            messagebox.showwarning("No Assignment", "Please generate an assignment first.")
            return
        
        # Generate HTML
        html_content = self.generate_html_report()
        
        # Save to temp file and open
        temp_file = "trash_duty_assignment.html"
        try:
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            import webbrowser
            webbrowser.open('file://' + os.path.abspath(temp_file))
            messagebox.showinfo("Success", "Print preview opened in browser.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create print file: {e}")
    
    def generate_html_report(self):
        """Generate HTML report for printing"""
        html = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Trash Duty Assignment</title>
    <style>
        @media print {
            body { margin: 0; }
        }
        body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 40px auto;
            padding: 20px;
        }
        h1 {
            color: #2c3e50;
            text-align: center;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
        }
        .info {
            text-align: center;
            color: #7f8c8d;
            margin-bottom: 30px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }
        th, td {
            border: 1px solid #bdc3c7;
            padding: 12px;
            text-align: left;
        }
        th {
            background-color: #3498db;
            color: white;
            font-weight: bold;
        }
        tr:nth-child(even) {
            background-color: #ecf0f1;
        }
        .footer {
            margin-top: 40px;
            text-align: center;
            color: #95a5a6;
            font-size: 0.9em;
        }
    </style>
</head>
<body>
    <h1>🗑️ Trash Duty Assignment</h1>
    <div class="info">
        <p>Generated on: """ + datetime.now().strftime("%B %d, %Y at %I:%M %p") + """</p>
    </div>
    <table>
        <thead>
            <tr>
                <th>Position</th>
                <th>Employee Name</th>
            </tr>
        </thead>
        <tbody>
"""
        
        for position, (emp_id, name) in enumerate(self.current_assignment, 1):
            html += f"            <tr><td>#{position}</td><td>{name}</td></tr>\n"
        
        html += """
        </tbody>
    </table>
    <div class="footer">
        <p>Generated by Trash Duty Manager</p>
    </div>
</body>
</html>
"""
        return html
    
    def export_to_pdf(self):
        """Export assignment to PDF"""
        if not PDF_AVAILABLE:
            messagebox.showwarning("PDF Not Available", 
                                 "PDF export requires reportlab library.\nInstall with: pip install reportlab")
            return
        
        if not self.current_assignment:
            messagebox.showwarning("No Assignment", "Please generate an assignment first.")
            return
        
        # Ask for save location
        filename = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile=f"trash_duty_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        )
        
        if not filename:
            return
        
        try:
            # Create PDF
            doc = SimpleDocTemplate(filename, pagesize=letter)
            elements = []
            styles = getSampleStyleSheet()
            
            # Title
            title = Paragraph("<b>Trash Duty Assignment</b>", styles['Title'])
            elements.append(title)
            elements.append(Spacer(1, 12))
            
            # Date
            date_text = Paragraph(f"Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", 
                                styles['Normal'])
            elements.append(date_text)
            elements.append(Spacer(1, 20))
            
            # Table
            data = [['Position', 'Employee Name']]
            for position, (emp_id, name) in enumerate(self.current_assignment, 1):
                data.append([f"#{position}", name])
            
            table = Table(data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 14),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(table)
            
            # Build PDF
            doc.build(elements)
            messagebox.showinfo("Success", f"PDF exported successfully to:\n{filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export PDF: {e}")
    
    def export_to_excel(self):
        """Export assignment to Excel"""
        if not EXCEL_AVAILABLE:
            messagebox.showwarning("Excel Not Available", 
                                 "Excel export requires openpyxl library.\nInstall with: pip install openpyxl")
            return
        
        if not self.current_assignment:
            messagebox.showwarning("No Assignment", "Please generate an assignment first.")
            return
        
        # Ask for save location
        filename = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            initialfile=f"trash_duty_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        )
        
        if not filename:
            return
        
        try:
            # Create workbook
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Trash Duty Assignment"
            
            # Title
            ws['A1'] = "Trash Duty Assignment"
            ws['A1'].font = Font(size=16, bold=True)
            ws.merge_cells('A1:B1')
            
            # Date
            ws['A2'] = f"Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}"
            ws.merge_cells('A2:B2')
            
            # Headers
            ws['A4'] = "Position"
            ws['B4'] = "Employee Name"
            ws['A4'].font = Font(bold=True)
            ws['B4'].font = Font(bold=True)
            ws['A4'].fill = PatternFill(start_color="3498db", end_color="3498db", fill_type="solid")
            ws['B4'].fill = PatternFill(start_color="3498db", end_color="3498db", fill_type="solid")
            
            # Data
            for position, (emp_id, name) in enumerate(self.current_assignment, 1):
                row = position + 4
                ws[f'A{row}'] = f"#{position}"
                ws[f'B{row}'] = name
            
            # Adjust column widths
            ws.column_dimensions['A'].width = 15
            ws.column_dimensions['B'].width = 30
            
            # Save
            wb.save(filename)
            messagebox.showinfo("Success", f"Excel file exported successfully to:\n{filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export Excel: {e}")
    
    def save_to_history(self):
        """Save current assignment to history"""
        if not self.current_assignment:
            messagebox.showwarning("No Assignment", "Please generate an assignment first.")
            return
        
        if self.storage.save_assignment(self.current_assignment):
            messagebox.showinfo("Success", "Assignment saved to history successfully!")
    
    def show_statistics(self):
        """Display employee statistics in a new window"""
        stats = self.storage.get_statistics()
        
        if not stats:
            messagebox.showinfo("No Statistics", "No assignment history available yet.")
            return
        
        # Create statistics window
        stats_window = tk.Toplevel(self.root)
        stats_window.title("Employee Statistics")
        stats_window.geometry("600x400")
        stats_window.transient(self.root)
        
        # Title
        ttk.Label(stats_window, text="Assignment Statistics", 
                 style='Title.TLabel').pack(pady=10)
        
        # Treeview
        tree_frame = ttk.Frame(stats_window)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tree_scroll = ttk.Scrollbar(tree_frame)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        stats_tree = ttk.Treeview(tree_frame, 
                                 columns=('Employee', 'Times Assigned', 'Last Assigned'), 
                                 show='headings', yscrollcommand=tree_scroll.set)
        stats_tree.heading('Employee', text='Employee Name')
        stats_tree.heading('Times Assigned', text='Times Assigned')
        stats_tree.heading('Last Assigned', text='Last Assigned')
        stats_tree.column('Employee', width=200)
        stats_tree.column('Times Assigned', width=150, anchor=tk.CENTER)
        stats_tree.column('Last Assigned', width=200, anchor=tk.CENTER)
        stats_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scroll.config(command=stats_tree.yview)
        
        # Populate data
        for name, times, last_date in stats:
            last_assigned = last_date if last_date else "Never"
            if last_date:
                try:
                    dt = datetime.fromisoformat(last_date)
                    last_assigned = dt.strftime('%B %d, %Y')
                except ValueError:
                    last_assigned = last_date
            
            stats_tree.insert('', tk.END, values=(name, times, last_assigned))
        
        # Close button
        ttk.Button(stats_window, text="Close", command=stats_window.destroy, 
                  style='Action.TButton').pack(pady=10)
    
    def on_closing(self):
        """Handle application closing"""
        self.storage.close()
        self.root.destroy()


def main():
    """Main entry point for the application"""
    root = tk.Tk()
    app = TrashDutyManager(root)
    root.mainloop()


if __name__ == "__main__":
    main()