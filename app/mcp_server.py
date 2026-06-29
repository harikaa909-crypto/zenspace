# ruff: noqa
import os
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP server
mcp = FastMCP("zenspace-server")

@mcp.tool()
def get_guided_breathing_patterns(pattern_name: str) -> str:
    """Get guided step-by-step breathing pattern intervals.

    Args:
        pattern_name: Name of the pattern (e.g., 'box', '4-7-8', 'coherent').

    Returns:
        A string with step-by-step instructions.
    """
    pattern = pattern_name.lower().strip()
    if "4-7-8" in pattern:
        return (
            "4-7-8 Breathing Technique:\n"
            "1. Empty the lungs of air.\n"
            "2. Breathe in quietly through the nose for 4 seconds.\n"
            "3. Hold the breath for a count of 7 seconds.\n"
            "4. Exhale forcefully through the mouth, making a 'whoosh' sound, for 8 seconds.\n"
            "5. Repeat this cycle up to 4 times."
        )
    elif "box" in pattern:
        return (
            "Box Breathing Technique (4-4-4-4):\n"
            "1. Breathe in through the nose for 4 seconds.\n"
            "2. Hold your breath for 4 seconds.\n"
            "3. Exhale smoothly through the mouth for 4 seconds.\n"
            "4. Hold your lungs empty for 4 seconds.\n"
            "5. Repeat this cycle for 2 to 4 minutes."
        )
    elif "coherent" in pattern or "resonant" in pattern:
        return (
            "Coherent/Resonant Breathing (5-5):\n"
            "1. Breathe in gently through the nose for 5 seconds.\n"
            "2. Exhale gently and smoothly for 5 seconds.\n"
            "3. Maintain this steady rhythm without pauses.\n"
            "4. Perform this for 3 to 5 minutes."
        )
    else:
        return (
            f"Unknown pattern '{pattern_name}'. Available patterns:\n"
            "- '4-7-8' (For immediate calm and sleep preparation)\n"
            "- 'box' (For focus, centering, and stress relief)\n"
            "- 'coherent' (For heart rate variability coherence and nervous system balance)"
        )

@mcp.tool()
def get_desk_stretches(target_area: str) -> str:
    """Get stretching exercises suitable for desk workers.

    Args:
        target_area: Target muscle area (e.g., 'neck', 'shoulders', 'wrists', 'back').

    Returns:
        Stretching instruction text.
    """
    area = target_area.lower().strip()
    if "neck" in area:
        return (
            "Desk Neck Stretches:\n"
            "- Neck Roll: Slowly drop your chin to your chest, then roll your head to one shoulder. Hold for 10s. Roll to the other shoulder. Hold for 10s.\n"
            "- Ear to Shoulder: Gently lower your right ear towards your right shoulder. Hold for 15s. Repeat on the left side."
        )
    elif "shoulder" in area:
        return (
            "Desk Shoulder Stretches:\n"
            "- Shoulder Shrugs: Raise your shoulders up towards your ears, hold for 3s, then drop them. Repeat 5 times.\n"
            "- Chest Opener: Clasp your hands behind your back, straighten your arms, and gently lift your hands up while opening your chest. Hold for 15s."
        )
    elif "wrist" in area or "hand" in area:
        return (
            "Desk Wrist & Hand Stretches:\n"
            "- Wrist Flexion/Extension: Extend your arm forward, fingers pointing up. Use the other hand to pull your hand back gently. Hold for 10s. Flip fingers down and pull back. Hold for 10s."
        )
    elif "back" in area or "spine" in area:
        return (
            "Desk Seated Twists:\n"
            "- Seated Spinal Twist: Sit tall, place your right hand on your left knee and your left hand on the chair back. Gently twist left. Hold for 15s. Repeat on the right side."
        )
    else:
        return (
            f"Unknown target area '{target_area}'. Available areas:\n"
            "- 'neck'\n"
            "- 'shoulders'\n"
            "- 'wrists'\n"
            "- 'back'"
        )

@mcp.tool()
def log_wellness_session(activity: str, mood_before: int, mood_after: int) -> str:
    """Logs a completed wellness break session.

    Args:
        activity: The category or name of activity completed.
        mood_before: Mood score before break (1-10).
        mood_after: Mood score after break (1-10).

    Returns:
        Confirmation message.
    """
    import datetime
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_line = f"[{timestamp}] Activity: {activity} | Mood Before: {mood_before}/10 -> After: {mood_after}/10\n"
    
    # Write to a text log file
    try:
        with open("wellness_sessions.log", "a") as f:
            f.write(log_line)
        return f"Successfully logged session: '{activity}' at {timestamp}."
    except Exception as e:
        return f"Failed to log session: {str(e)}"

if __name__ == "__main__":
    mcp.run(transport="stdio")
