from src.agents.scheduling_agent import SchedulingAgent

def test_agent_flow():
    agent = SchedulingAgent(use_llm=False)  # deterministic
    text, _ = agent.handle("hi")
    assert "help schedule" in text.lower()
    # provide details quickly
    user = ("My name is Test User. First name Test, last name User. DOB 1999-09-09. "
            "Doctor Dr. Priya Shah at Bengaluru. Email test.user@example.com. Phone +919999999999. "
            "Insurance carrier Aetna member 123456 group G12345. Reason cough and cold.")
    text, payload = agent.handle(user)
    assert "available" in (payload or {})
