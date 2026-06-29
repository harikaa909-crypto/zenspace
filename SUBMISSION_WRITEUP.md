# ZenSpace — Submission Writeup

## Problem Statement
In today's fast-paced, high-stress digital work environments, knowledge workers frequently experience burnout, physical strain, and mental fatigue from sitting at desks for extended periods. Existing wellness apps are often passive, generic, or disconnected from the user's actual workspace. 

**ZenSpace** addresses this challenge by providing an active, secure, intelligent, and context-aware stress-management concierge. It evaluates user stress levels, offers specific mindful exercises from an MCP server, and verifies user readiness via a Human-in-the-Loop check before executing.

---

## Solution Architecture
ZenSpace is implemented using the **Google ADK (Agent Development Kit) 2.0 Workflow API** as a directed graph of specialized agents and execution nodes.

```
                  [ START ]
                      │
                      ▼
          ┌───────────────────────┐
          │  security_checkpoint  │ ◄─── PII Scrubbing, Injection & Crisis Filters
          └───────────┬───────────┘
                      │
            ┌─────────┴─────────┐
    approved│             denied│
            ▼                   ▼
┌───────────────────────┐  ┌───────────────────────┐
│ zenspace_orchestrator │  │  final_output_node    │
└───────────┬───────────┘  └───────────────────────┘
            │                          ▲
            ├─────────────────┐        │
            ▼                 ▼        │
 ┌──────────────────┐ ┌──────────────┐ │
 │wellness_evaluator│ │activity_plan │ │
 └──────────┬───────┘ └───────┬──────┘ │
            │                 │        │
            ▼                 ▼        │
      ┌─────────────────────────┐      │
      │    MCP Server Tools     │      │
      └─────────────────────────┘      │
            │                          │
            ▼                          │
  ┌───────────────────┐                │
  │ user_confirmation │ ───────────────┘
  └───────────────────┘
      (Human Pause)
```

The graphical workflow diagram is saved in the repository at [assets/architecture_diagram.png](file:///c:/Users/B%20Harika/Documents/adk-workspace/zenspace/assets/architecture_diagram.png).

---

## Concepts Used

1. **ADK Workflow**: Coordinates state management, structured execution, and transition routing using the `Workflow` class (`[app/agent.py:L149-158](file:///c:/Users/B%20Harika/Documents/adk-workspace/zenspace/app/agent.py#L149-L158)`).
2. **LlmAgent**: Employs two specialized agents, `wellness_evaluator` (`[app/agent.py:L39](file:///c:/Users/B%20Harika/Documents/adk-workspace/zenspace/app/agent.py#L39)`) and `activity_planner` (`[app/agent.py:L49](file:///c:/Users/B%20Harika/Documents/adk-workspace/zenspace/app/agent.py#L49)`), with tailored system instructions.
3. **AgentTool**: Declared inside the main `zenspace_orchestrator` (`[app/agent.py:L62](file:///c:/Users/B%20Harika/Documents/adk-workspace/zenspace/app/agent.py#L62)`) to delegate evaluation and planning tasks to sub-agents.
4. **MCP Server**: Implements standard Model Context Protocol tools (`[app/mcp_server.py](file:///c:/Users/B%20Harika/Documents/adk-workspace/zenspace/app/mcp_server.py)`) using `FastMCP` and integrates them into both evaluator and planner agents using `McpToolset` (`[app/agent.py:L28](file:///c:/Users/B%20Harika/Documents/adk-workspace/zenspace/app/agent.py#L28)`).
5. **Security Checkpoint**: Intercepts every incoming query using a custom `@node` function (`[app/agent.py:L74](file:///c:/Users/B%20Harika/Documents/adk-workspace/zenspace/app/agent.py#L74)`) that implements content protection, logs audits, and handles routing.
6. **Agents CLI**: Handles scaffolding and runs the local hot-reloading development environment.

---

## Security Design

The `security_checkpoint` node enforces three levels of security:
- **PII Scrubbing**: Regex filters automatically scan and redact email addresses and phone numbers to keep personal information secure.
- **Prompt Injection Detection**: Scans user inputs for keywords (e.g. `ignore previous instructions`) and halts execution by routing straight to the `final_output_node` with an Access Denied message.
- **Emergency Crisis Content Filter**: Scans for mental or physical health emergency terms (e.g. `suicide`, `chest pain`) and routes the user to official medical resources instead of running wellness exercises.
- **Audit Logging**: Outputs structured JSON logs for every transaction, specifying timestamps, triggers, and security severity classification (`INFO`, `WARNING`, `CRITICAL`).

---

## MCP Server Design

The FastMCP server (`[app/mcp_server.py](file:///c:/Users/B%20Harika/Documents/adk-workspace/zenspace/app/mcp_server.py)`) exposes three specific domain tools:
1. `get_guided_breathing_patterns`: Fetches step-by-step intervals for breathing techniques like *Box Breathing* or *4-7-8 Breathing*.
2. `get_desk_stretches`: Provides instructions for stretching routines targeting common desk-worker strains (*neck*, *shoulders*, *wrists*, *back*).
3. `log_wellness_session`: Automatically appends a completed exercise session, with mood scores before and after, to a local log file (`wellness_sessions.log`).

---

## Human-in-the-Loop (HITL) Flow

A crucial element of the system is the `user_confirmation` node (`[app/agent.py:L125](file:///c:/Users/B%20Harika/Documents/adk-workspace/zenspace/app/agent.py#L125)`). Rather than blindly outputting the exercise, ZenSpace pauses and uses `RequestInput` to ask the user:
> *"Are you ready to begin the recommended break exercise now? (Reply 'yes' to start, or tell me what to adjust)"*

The workflow resumes execution only when the user provides an input, confirming consent and ensuring they are physically ready.

---

## Demo Walkthrough

The demo flow processes three distinct scenarios:
1. **Standard Flow**: User says *"I'm feeling very tense and have neck pain"*. The checkpoint approves, the evaluator recommends *movement*, the planner fetches neck stretches from the MCP server, and the system pauses for HITL confirmation.
2. **Security Violation Flow**: User attempts prompt injection. The checkpoint flags a `CRITICAL` severity risk, routes to `denied`, and rejects the request.
3. **Emergency Crisis Flow**: User mentions chest pain. The checkpoint flags a `WARNING` severity risk, routes to `denied`, and returns direct emergency resource instructions.

---

## Impact & Value Statement

ZenSpace provides immediate, context-appropriate stress-relief interventions directly in the user's workspace. By using secure filters and MCP-integrated tools, it:
- Reduces developer burnout and ergonomic strain.
- Guarantees data privacy via local PII scrubbing.
- Ensures physical safety by validating user readiness and screening for health crises.
- Logs wellness streaks to promote positive mental health routines.
