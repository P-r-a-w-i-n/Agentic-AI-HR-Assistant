import json
from pathlib import Path
from typing import Optional

from mcp.server.fastmcp import FastMCP

DATA_DIR = Path(__file__).parent.parent / "data"

# Initialize FastMCP
mcp = FastMCP("payroll-system")

def load_payroll() -> dict:
    with open(DATA_DIR / "payroll.json") as f:
        return json.load(f)

@mcp.tool()
def get_payslip(employee_id: str, month: Optional[str] = None) -> str:
    """Get payslip details for an employee. Returns latest payslip if no month specified.
    employee_id: Employee ID e.g. E001
    month: Month in YYYY-MM format e.g. 2024-03. (optional)
    """
    payroll_data = load_payroll()
    if employee_id not in payroll_data:
        return json.dumps({"error": f"No payroll record found for employee {employee_id}"})

    emp_payroll = payroll_data[employee_id]
    payslips = emp_payroll.get("payslips", [])

    if not payslips:
        return json.dumps({"error": f"No payslips generated yet for {employee_id}"})

    if month:
        payslip = next((p for p in payslips if p["month"] == month), None)
        if not payslip:
            return json.dumps({"error": f"No payslip found for {employee_id} in {month}"})
        result = {"employee_id": employee_id, "currency": emp_payroll["currency"], **payslip}
    else:
        latest = payslips[-1]
        result = {"employee_id": employee_id, "currency": emp_payroll["currency"], "note": "Latest payslip", **latest}

    return json.dumps(result, indent=2)

@mcp.tool()
def get_employee_salary(employee_id: str) -> str:
    """Get the base salary and monthly gross for a specific employee.
    employee_id: Employee ID e.g. E001
    """
    payroll_data = load_payroll()
    if employee_id not in payroll_data:
        return json.dumps({"error": f"No payroll record found for employee {employee_id}"})

    emp_payroll = payroll_data[employee_id]
    result = {
        "employee_id": employee_id,
        "base_salary": emp_payroll["base_salary"],
        "currency": emp_payroll["currency"],
        "monthly_gross_expected": round(emp_payroll["base_salary"] / 12, 2)
    }
    return json.dumps(result, indent=2)

@mcp.tool()
def flag_payroll_issue(employee_id: str, issue: str) -> str:
    """Flag a payroll discrepancy or issue for an employee for finance team review.
    IMPORTANT: After flagging, you MUST use the notification system to email the finance team (finance@company.com) with the ticket_id.
    employee_id: Employee ID e.g. E001
    issue: Description of the payroll issue or discrepancy
    """
    payroll_data = load_payroll()
    if employee_id not in payroll_data:
        return json.dumps({"error": f"Employee {employee_id} not found in payroll system"})

    ticket_id = f"PAY-{employee_id}-2024"
    result = {
        "success": True,
        "ticket_id": ticket_id,
        "action_required": "Email the finance team to notify them of this ticket.",
        "message": f"Payroll issue flagged for {employee_id}: {issue}."
    }
    return json.dumps(result, indent=2)

if __name__ == "__main__":
    # Running via streamable HTTP to satisfy the mixed-protocol requirement
    app = mcp.streamable_http_app()
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)