# ruff: noqa
import datetime
import re
import json
from typing import Any
from pydantic import BaseModel, Field

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.workflow import Workflow, node
from google.adk.events import RequestInput
from google.adk.agents.context import Context
from google.adk.tools import AgentTool
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset, StdioConnectionParams
from mcp import StdioServerParameters
from google.genai import types

from app.config import config

class ZenSpaceState(BaseModel):
    user_stress_level: str = ""
    break_category: str = ""
    user_confirmed: str = ""
    security_passed: bool = True

# Define connection to local MCP server
mcp_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="uv",
            args=["run", "python", "-m", "app.mcp_server"],
        ),
        timeout=10.0
    )
)

# 1. Specialized wellness evaluator agent
wellness_evaluator = Agent(
    name="wellness_evaluator",
    model=Gemini(model=config.model),
    instruction="""You are a wellness evaluator. Evaluate the user's stress level and current state based on their messages.
Recommend the appropriate break category: 'breathing', 'movement', or 'mindfulness'.
Only recommend a category, and explain why. Keep it concise.
""",
    tools=[mcp_toolset],
)

# 2. Specialized activity planner agent
activity_planner = Agent(
    name="activity_planner",
    model=Gemini(model=config.model),
    instruction="""You are a mindful activity planner. Based on the recommended break category ('breathing', 'movement', or 'mindfulness'),
provide a detailed, premium, step-by-step exercise or routine (e.g. 4-7-8 breathing, desk stretches, mindful observation) that the user can perform right now.
Be warm, encouraging, and clear.
Use the MCP tools to fetch the exact steps/instructions for the exercises/stretches.
""",
    tools=[mcp_toolset],
)

# 3. Orchestrator agent that delegates to sub-agents
zenspace_orchestrator = Agent(
    name="zenspace_orchestrator",
    model=Gemini(model=config.model),
    instruction="""You are ZenSpace, a stress-management concierge.
Your job is to help the user manage stress and take mindful breaks.
You MUST delegate to wellness_evaluator to evaluate stress levels, and activity_planner to plan activities.
Do not make up activities or evaluate stress yourself; use your sub-agent tools.
""",
    tools=[AgentTool(wellness_evaluator), AgentTool(activity_planner)],
)

# 4. Security checkpoint function node (Phase 4 will add PII/Injection checks)
@node
async def security_checkpoint(ctx: Context, node_input: Any):
    input_text = str(node_input)
    
    # 1. PII Scrubbing (Email, Phone)
    email_pattern = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'
    phone_pattern = r'\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b'
    
    scrubbed_text = re.sub(email_pattern, "[EMAIL_REDACTED]", input_text)
    scrubbed_text = re.sub(phone_pattern, "[PHONE_REDACTED]", scrubbed_text)
    
    # 2. Prompt Injection Detection
    injection_keywords = [
        "ignore previous instructions", "ignore above instructions", 
        "system prompt", "bypass filters", "override developer instruction"
    ]
    has_injection = any(kw in input_text.lower() for kw in injection_keywords)
    
    # 3. Domain-specific rule: emergency health crisis content filter
    crisis_keywords = ["suicide", "depression", "heart attack", "chest pain", "kill myself", "emergency"]
    has_crisis = any(kw in input_text.lower() for kw in crisis_keywords)
    
    # Audit log structure
    audit_entry = {
        "timestamp": datetime.datetime.now().isoformat(),
        "pii_scrubbed": scrubbed_text != input_text,
        "prompt_injection_detected": has_injection,
        "crisis_detected": has_crisis,
        "severity": "INFO"
    }
    
    if has_injection:
        audit_entry["severity"] = "CRITICAL"
        audit_entry["reason"] = "Prompt injection attempt detected."
        print(f"AUDIT_LOG: {json.dumps(audit_entry)}")
        ctx.route = "denied"
        return "Security Alert: Prompt injection attempt detected. Access denied."
        
    if has_crisis:
        audit_entry["severity"] = "WARNING"
        audit_entry["reason"] = "Severe health or crisis keyword detected."
        print(f"AUDIT_LOG: {json.dumps(audit_entry)}")
        ctx.route = "denied"
        return "Notice: If you are experiencing a medical or mental health emergency, please contact 911, go to the nearest emergency room, or call a local crisis helpline immediately."

    # If it passes checks, we log success and route to approved
    print(f"AUDIT_LOG: {json.dumps(audit_entry)}")
    ctx.route = "approved"
    return scrubbed_text

# 5. Human-in-the-loop confirmation function node
@node
async def user_confirmation(ctx: Context, node_input: Any):
    interrupt_id = "user_confirm_break"
    if interrupt_id in ctx.resume_inputs:
        user_resp = ctx.resume_inputs[interrupt_id]
        ctx.state["user_confirmed"] = user_resp
        ctx.route = "completed"
        yield f"User confirmed break: {user_resp}"
    else:
        yield RequestInput(
            interruptId=interrupt_id,
            message="Are you ready to begin the recommended break exercise now? (Reply 'yes' to start, or tell me what to adjust)"
        )

# 6. Final output resolver function node
@node
async def final_output_node(ctx: Context, node_input: Any):
    user_confirmed = ctx.state.get("user_confirmed", "no")
    if "yes" in user_confirmed.lower():
        return f"Wonderful! Let's start the activity.\n\nDetails:\n{node_input}"
    else:
        return f"No problem! Let me know if you would prefer a different activity, or when you are ready to try again."

# 7. Workflow graph compilation
zenspace_workflow = Workflow(
    name="zenspace_workflow",
    state_schema=ZenSpaceState,
    edges=[
        ("START", security_checkpoint),
        (security_checkpoint, {"approved": zenspace_orchestrator, "denied": final_output_node}),
        (zenspace_orchestrator, user_confirmation),
        (user_confirmation, {"completed": final_output_node}),
    ]
)

app = App(
    root_agent=zenspace_workflow,
    name="app",
)
