import sys
import asyncio
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from config import SERVERS_DIR, GROQ_MODEL, SYSTEM_PROMPT

llm = ChatGroq(model_name=GROQ_MODEL, temperature=0)

async def run_conversational_agent():
    print("Initializing Multi-Server MCP Client...")
    client = MultiServerMCPClient({
        "employee_db": {
            "command": "python",
            "args": [str(SERVERS_DIR / "employee_server.py")],
            "transport": "stdio",
        },
        "payroll_system": {
            "transport": "streamable_http",
            "url": "http://localhost:8001/mcp",
        },
        "notification_system": {
            "transport": "streamable_http",
            "url": "http://localhost:8002/mcp",
        }
    })

    # Discover tools
    tools = await client.get_tools()
    
    # Create the agent
    agent = create_agent(llm, tools, system_prompt=SYSTEM_PROMPT)

    print("--- Enterprise HR Assistant ---")
    print("Connected to Employee DB (STDIO), Payroll (HTTP:8001), Notifications (HTTP:8002).")
    
    # This list acts as our conversational memory
    chat_history = []

    # The interactive console loop
    while True:
        user_input = input("You: ")
        
        if user_input.lower() in ['exit', 'quit']:
            print("Shutting down assistant. Goodbye!")
            break
            
        if not user_input.strip():
            continue

        # Add the new human message to our running history
        chat_history.append(HumanMessage(content=user_input))
        
        try:
            # Pass the entire history to the agent
            response = await agent.ainvoke({"messages": chat_history})
            
            # The agent's final answer is the last message in the returned list
            ai_msg = response['messages'][-1].content
            print(f"\nAgent: {ai_msg}\n")
            
            # Update our history with the complete state (including the AI's response and tool calls)
            chat_history = response['messages'] 
            
        except Exception as e:
            print(f"\nSystem Error: {e}\n")


if __name__ == "__main__":
    asyncio.run(run_conversational_agent())