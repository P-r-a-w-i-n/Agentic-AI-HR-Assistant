import json
import sqlite3
from pathlib import Path
from typing import Optional

from mcp.server.fastmcp import FastMCP

DATA_DIR = Path(__file__).parent.parent / "data"
DB_PATH = DATA_DIR / "employees.db"

# Initialize FastMCP
mcp = FastMCP("employee-db")
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id          TEXT PRIMARY KEY,
            name        TEXT NOT NULL,
            department  TEXT NOT NULL,
            role        TEXT NOT NULL,
            manager_id  TEXT,
            email       TEXT NOT NULL,
            joined      TEXT NOT NULL,
            status      TEXT NOT NULL DEFAULT 'probation'
        )
    """)
    cursor.execute("SELECT COUNT(*) FROM employees")
    if cursor.fetchone()[0] == 0:
        with open(DATA_DIR / "employees.json") as f:
            employees = json.load(f)
        for emp in employees:
            cursor.execute(
                "INSERT INTO employees VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (emp["id"], emp["name"], emp["department"], emp["role"],
                 emp.get("manager_id"), emp["email"], emp["joined"], emp.get("status", "active"))
            )
    conn.commit()
    conn.close()

def get_conn():
    return sqlite3.connect(DB_PATH)


# --- MCP Tools ---

@mcp.tool()
def get_employee(query: str) -> str:
    """Get full profile of an employee by name or employee ID.
    query: Employee name (e.g. 'Alice') or ID (e.g. 'E001')
    """
    conn = get_conn()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM employees WHERE id = ? OR name LIKE ?", (query, f"%{query}%"))
        rows = cursor.fetchall()
        columns = ["id", "name", "department", "role", "manager_id", "email", "joined", "status"]

        if not rows:
            return json.dumps({"error": f"No employee found matching '{query}'"})
        
        if len(rows) == 1:
            emp = dict(zip(columns, rows[0]))
            if emp["manager_id"]:
                cursor.execute("SELECT name FROM employees WHERE id = ?", (emp["manager_id"],))
                manager = cursor.fetchone()
                emp["manager_name"] = manager[0] if manager else "Unknown"
            return json.dumps(emp, indent=2)
            
        return json.dumps([dict(zip(columns, row)) for row in rows], indent=2)
    finally:
        conn.close()


@mcp.tool()
def list_department(department: str) -> str:
    """List all employees in a given department.
    department: Department name e.g., Engineering, Sales, HR, Finance
    """
    conn = get_conn()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT id, name, role, email, status FROM employees WHERE department LIKE ?",
            (f"%{department}%",)
        )
        rows = cursor.fetchall()
        if not rows:
            return json.dumps({"error": f"No employees found in '{department}'"})
            
        columns = ["id", "name", "role", "email", "status"]
        result = {
            "department": department,
            "count": len(rows),
            "employees": [dict(zip(columns, row)) for row in rows]
        }
        return json.dumps(result, indent=2)
    finally:
        conn.close()


@mcp.tool()
def onboard_employee(
    id: str, 
    name: str, 
    department: str, 
    role: str, 
    email: str, 
    joined: str, 
    manager_id: Optional[str] = None, 
    status: str = "probation"
) -> str:
    """Add a new employee record to the HR database.
    id: New employee ID e.g. E011
    joined: Join date YYYY-MM-DD
    status: 'probation', 'active', or 'notice_period'
    """
    conn = get_conn()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO employees VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (id, name, department, role, manager_id, email, joined, status)
        )
        conn.commit()
        return json.dumps({
            "success": True, 
            "message": f"Employee {name} ({id}) successfully onboarded with status '{status}'."
        })
    except sqlite3.IntegrityError as e:
        return json.dumps({"error": f"Database error: {str(e)}"})
    finally:
        conn.close()


@mcp.tool()
def update_employee(
    employee_id: str, 
    role: Optional[str] = None, 
    department: Optional[str] = None, 
    manager_id: Optional[str] = None, 
    status: Optional[str] = None
) -> str:
    """Update an existing employee's role, department, manager, or status.
    employee_id: ID of employee to update
    status: New status e.g., 'probation', 'active', 'notice_period', 'offboarded'
    """
    conn = get_conn()
    cursor = conn.cursor()
    try:
        # Create a dictionary of only the fields that were provided
        updates = {k: v for k, v in [("role", role), ("department", department), 
                                     ("manager_id", manager_id), ("status", status)] if v is not None}
        
        if not updates:
            return json.dumps({"error": "No fields provided to update"})
            
        set_clause = ", ".join(f"{k} = ?" for k in updates.keys())
        values = list(updates.values()) + [employee_id]
        
        cursor.execute(f"UPDATE employees SET {set_clause} WHERE id = ?", values)
        conn.commit()
        
        if cursor.rowcount == 0:
            return json.dumps({"error": f"Employee {employee_id} not found"})
            
        return json.dumps({"success": True, "message": f"Employee {employee_id} updated successfully."})
    finally:
        conn.close()

if __name__ == "__main__":
    init_db()
    # FastMCP automatically defaults to stdio if run directly like this
    mcp.run()