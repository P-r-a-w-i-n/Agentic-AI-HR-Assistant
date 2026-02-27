import json
from datetime import datetime
from typing import Optional

from mcp.server.fastmcp import FastMCP

# Initialize FastMCP
mcp = FastMCP("notification-system")

# In-memory store (wipes clean when the server restarts)
SENT_LOGS = []

@mcp.tool()
def send_email(to: str, subject: str, body: str) -> str:
    """Send an email notification to a specific employee or manager.
    to: Recipient email address
    subject: Email subject line
    body: Email body content
    """
    new_id = f"N{str(len(SENT_LOGS) + 1).zfill(3)}"
    
    entry = {
        "id": new_id,
        "to": to,
        "subject": subject,
        "body": body,
        "sent_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": "delivered",
        "type": "direct_email"
    }
    
    SENT_LOGS.append(entry)
    
    # Print to the terminal running the server so you can physically see it "send"
    print(f"\n[EMAIL SENT] To: {to} | Subject: {subject}\n")
    
    result = {
        "success": True,
        "notification_id": new_id,
        "message": f"Email successfully delivered to {to}"
    }
    return json.dumps(result, indent=2)

@mcp.tool()
def send_department_announcement(department: str, subject: str, message: str) -> str:
    """Send a broadcast announcement to all employees in a department.
    department: Target department name e.g. Engineering, Sales
    subject: Announcement subject line
    message: Announcement body content
    """
    new_id = f"N{str(len(SENT_LOGS) + 1).zfill(3)}"
    target_email = f"{department.lower()}@company.com"
    
    entry = {
        "id": new_id,
        "to": target_email,
        "subject": subject,
        "body": message,
        "sent_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": "delivered",
        "type": "department_broadcast"
    }
    
    SENT_LOGS.append(entry)
    print(f"\n[BROADCAST SENT] To: {target_email} | Subject: {subject}\n")
    
    result = {
        "success": True,
        "notification_id": new_id,
        "message": f"Announcement sent to all employees in {department} department."
    }
    return json.dumps(result, indent=2)

@mcp.tool()
def get_sent_logs(limit: Optional[int] = 10) -> str:
    """Retrieve the log of recently sent notifications and emails.
    limit: Number of recent entries to return (default: 10)
    """
    recent = SENT_LOGS[-limit:] if SENT_LOGS else []
    
    result = {
        "total_sent_this_session": len(SENT_LOGS),
        "showing": len(recent),
        "logs": list(reversed(recent))
    }
    return json.dumps(result, indent=2)

if __name__ == "__main__":
    # Running via streamable HTTP to satisfy the mixed-protocol requirement
    app = mcp.streamable_http_app()
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)