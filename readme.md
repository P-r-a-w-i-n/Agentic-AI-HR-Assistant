# Enterprise HR Operations Assistant

An agentic AI application built on the **Model Context Protocol (MCP)**. A central LLM agent powered by **Llama 3.3 70B via Groq** orchestrates operations across three independent backend systems using a **ReAct reasoning loop**.

---

## Architecture

### Components

| Component | Role |
|---|---|
| `client_agent.py` (MCP Client) | Entry point. Connects to all 3 servers, collects tools, runs the LangChain ReAct agent and chat loop. |
| `employee_db_server.py` (STDIO) | MCP Server 1. SQLite-backed HR database. Launched as a local subprocess. |
| `payroll_server.py` (HTTP :8001) | MCP Server 2. Payroll records and discrepancy flagging. Runs as an HTTP service. |
| `notification_server.py` (HTTP :8002) | MCP Server 3. Email dispatch and announcements. Runs as an HTTP service. |

### Transport Protocols

- **STDIO** — Employee DB server is launched as a subprocess by the client. Communication happens over stdin/stdout pipes.
- **Streamable HTTP** — Payroll and Notification servers run as independent web services on ports 8001 and 8002.

### ReAct Loop

Each user request triggers a continuous loop until the agent has a complete answer:

```
Thought → Action (tool call) → Observation (result) → Thought → ...
```

---

## Project Structure

```
├── client_agent.py              # MCP Client + LangChain ReAct agent
├── servers/
│   ├── employee_db_server.py    # MCP Server 1 — STDIO — SQLite HR database
│   ├── payroll_server.py        # MCP Server 2 — HTTP :8001 — Payroll system
│   └── notification_server.py  # MCP Server 3 — HTTP :8002 — Notifications
├── data/
│   ├── employees.json           # Seed data for SQLite DB
│   └── payroll.json             # Mock payroll records
├── .env                         # GROQ_API_KEY
└── requirements.txt
```

---

## Tools

### Employee DB (STDIO)
| Tool | Description |
|---|---|
| `get_employee` | Get employee profile by name or ID |
| `list_department` | List all employees in a department |
| `onboard_employee` | Add a new employee record |
| `update_employee` | Update role, department, manager, or status |

### Payroll System (HTTP :8001)
| Tool | Description |
|---|---|
| `get_payslip` | Get payslip for a given month, or latest |
| `get_employee_salary` | Get base salary and monthly gross |
| `flag_payroll_issue` | Raise a discrepancy ticket |

### Notification System (HTTP :8002)
| Tool | Description |
|---|---|
| `send_email` | Send a direct email to an employee or manager |
| `send_department_announcement` | Broadcast a message to a department |
| `get_sent_logs` | View notifications sent this session |

---

## Setup

```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS / Linux

pip install -r requirements.txt
```

Create a `.env` file in the project root:

```
GROQ_API_KEY=your_api_key_here
```

---

## Running

Start the HTTP servers first, then the client. Open **three terminals** from the project root.

**Terminal 1 — Payroll Server**
```bash
python servers/payroll_server.py
```

**Terminal 2 — Notification Server**
```bash
python servers/notification_server.py
```

**Terminal 3 — HR Assistant**
```bash
python client/client_agent.py
```

> The Employee DB server (STDIO) is launched automatically by the client — no separate terminal needed.

---

## Example Prompts

| Prompt | Servers Used |
|---|---|
| "Check Charlie's base salary vs his latest payslip. If wrong, flag it and email his manager." | Employee DB + Payroll + Notifications |
| "Onboard Frank Castle as Security Engineer (E006), reports to Alice. Send him a welcome email." | Employee DB + Notifications |
| "Which employees from Sales department are on notice period? What is their combined monthly payroll cost?" | Employee DB + Payroll |