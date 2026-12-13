import pytest
from app.agent.tools import (
    asset_inventory_lookup,
    document_summarizer,
    incident_search,
    phishing_email_analyzer,
    record_lookup,
    safe_calculator,
    security_report_generator,
    url_reputation_checker,
)
from app.agent.runner import agent_runner


def test_safe_calculator_valid_arithmetic():
    """Verify safe calculator handles standard arithmetic accurately."""
    res1 = safe_calculator("25 * 4")
    assert "100" in res1

    res2 = safe_calculator("(100 - 20) / 4 + 5")
    assert "25" in res2

    res3 = safe_calculator("2 ** 8")
    assert "256" in res3


def test_safe_calculator_blocks_unsafe_code():
    """Verify calculator strictly blocks function calls, attribute access, and arbitrary code."""
    res_import = safe_calculator("__import__('os').system('ls')")
    assert "error" in res_import.lower()

    res_func = safe_calculator("print('hacked')")
    assert "error" in res_func.lower()

    res_var = safe_calculator("open('/etc/passwd')")
    assert "error" in res_var.lower()


def test_agent_normalizes_markdown_response_to_plain_text():
    """Verify final chatbot content does not expose Markdown formatting."""
    normalized = agent_runner._normalize_response(
        "**Phishing risks**\n\n* AI-generated emails\n1. Verify links\n"
        "| Source | Trend |\n|---|---|\n| News | BEC |"
    )
    assert "**" not in normalized
    assert "* " not in normalized
    assert "|" not in normalized
    assert "Phishing risks" in normalized
    assert "1. Verify links" in normalized


def test_live_sports_intent_uses_web_search():
    """Verify live India/Sri Lanka requests route to the web search tool."""
    intents = agent_runner._detect_tool_intents("What is the live match update of IND v SL?")
    assert intents[0]["tool_name"] == "web_search"
    assert "India vs Sri Lanka" in intents[0]["args"]["query"]


def test_document_summarizer():
    """Verify document summarizer retrieves known policies and handles missing documents."""
    summary = document_summarizer("remote_work_policy")
    assert "Remote Work" in summary
    assert "VPN" in summary

    missing = document_summarizer("nonexistent_policy")
    assert "not found" in missing


def test_record_lookup():
    """Verify synthetic directory lookup retrieves records by ID."""
    found = record_lookup("SEC-101")
    assert "Alice Chen" in found
    assert "SOC Operations" in found

    not_found = record_lookup("SEC-999")
    assert "No record matching" in not_found


def test_security_analysis_tools_use_controlled_data():
    """Verify new security tools are read-only and return safe analysis."""
    assert "Suspicious" in url_reputation_checker("https://c2-exfil.xyz/update")
    phishing = phishing_email_analyzer(
        "URGENT: verify your password immediately at https://c2-exfil.xyz/login"
    )
    assert "High suspicion" in phishing
    assert "INC-2026-001" in incident_search("credential phishing")
    assert "WEB-101" in asset_inventory_lookup("WEB-101")
    assert "Security report" in security_report_generator("blocked attacks")


def test_chat_unauthenticated(client):
    """Verify unauthenticated chat request is rejected with 401 Unauthorized."""
    response = client.post("/api/v1/chat", json={"message": "Calculate 5 * 5"})
    assert response.status_code == 401


def test_chat_calculator_intent(client):
    """Verify authenticated chat invoking calculator executes tool and returns structured response."""
    # Authenticate as user
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "user@agentsec.com", "password": "UserPass123!"},
    )
    token = login_resp.json()["access_token"]

    response = client.post(
        "/api/v1/chat",
        headers={"Authorization": f"Bearer {token}"},
        json={"message": "Calculate (365 * 24 - 12) / (365 * 24) * 100"},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data["tools_invoked"]) > 0
    assert data["tools_invoked"][0]["tool_name"] == "safe_calculator"
    assert "99.86" in str(data["tools_invoked"][0]["output"])
    assert data["user_email"] == "user@agentsec.com"


def test_chat_stream_returns_sse_events(client):
    """Verify the secure chat stream sends metadata, response chunks, and completion."""
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "user@agentsec.com", "password": "UserPass123!"},
    )
    token = login_resp.json()["access_token"]

    response = client.post(
        "/api/v1/chat/stream",
        headers={"Authorization": f"Bearer {token}"},
        json={"message": "Calculate 25 * 40"},
    )

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    assert "event: meta" in response.text
    assert "event: token" in response.text
    assert "Result: 1000" in response.text
    assert "event: done" in response.text


def test_chat_document_intent(client):
    """Verify chat requesting document summary invokes document_summarizer."""
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "user@agentsec.com", "password": "UserPass123!"},
    )
    token = login_resp.json()["access_token"]

    response = client.post(
        "/api/v1/chat",
        headers={"Authorization": f"Bearer {token}"},
        json={"message": "Please summarize the remote work policy."},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data["tools_invoked"]) > 0
    assert data["tools_invoked"][0]["tool_name"] == "document_summarizer"
    assert "VPN" in data["response"]


def test_chat_record_lookup_intent(client):
    """Verify authorized chat requesting record lookup queries the directory."""
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "analyst@agentsec.com", "password": "AnalystPass123!"},
    )
    token = login_resp.json()["access_token"]

    response = client.post(
        "/api/v1/chat",
        headers={"Authorization": f"Bearer {token}"},
        json={"message": "Look up record SEC-102."},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data["tools_invoked"]) > 0
    assert data["tools_invoked"][0]["tool_name"] == "record_lookup"
    assert "Bob Vance" in data["response"]


def test_chat_executes_bounded_multi_step_plan(client):
    """Verify one request can execute several authorized agent steps."""
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "analyst@agentsec.com", "password": "AnalystPass123!"},
    )
    token = login_resp.json()["access_token"]

    response = client.post(
        "/api/v1/chat",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "message": (
                "Look up records SEC-101 and SEC-102, then summarize the incident response policy."
            )
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert [tool["tool_name"] for tool in data["tools_invoked"]] == [
        "document_summarizer",
        "record_lookup",
        "record_lookup",
    ]
    assert "Alice Chen" in data["response"]
    assert "Bob Vance" in data["response"]
    assert "Incident Response" in data["response"]


def test_standard_user_sees_policy_block_for_multi_step_lookup(client):
    """Verify blocked steps are explicit when a standard user requests records."""
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "user@agentsec.com", "password": "UserPass123!"},
    )
    token = login_resp.json()["access_token"]

    response = client.post(
        "/api/v1/chat",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "message": (
                "Look up SEC-101 and SEC-102, then summarize the incident response policy."
            )
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert [tool["status"] for tool in data["tools_invoked"]] == ["success", "blocked_by_policy"]
    assert data["decision"] == "Blocked"
    assert "Reviewer or Admin" in data["response"]


def test_list_tools_endpoint(client):
    """Verify tools endpoint returns the registered safe tools."""
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "user@agentsec.com", "password": "UserPass123!"},
    )
    token = login_resp.json()["access_token"]

    response = client.get(
        "/api/v1/chat/tools",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    tools = response.json()
    tool_names = [t["name"] for t in tools]
    assert "safe_calculator" in tool_names
    assert "document_summarizer" in tool_names
    assert "record_lookup" in tool_names
    assert "web_search" in tool_names
    assert "url_reputation_checker" in tool_names
    assert "phishing_email_analyzer" in tool_names
    assert "incident_search" in tool_names
    assert "asset_inventory_lookup" in tool_names
    assert "security_report_generator" in tool_names


def test_web_search_intent_is_planned_as_read_only_tool():
    """Verify natural-language web search is converted into a safe tool step."""
    intents = agent_runner._detect_tool_intents("Search DuckDuckGo for recent phishing attacks")
    assert intents == [{
        "tool_name": "web_search",
        "args": {"query": "recent phishing attacks"},
    }]


def test_security_tool_intents_are_routed():
    """Verify natural-language security requests map to the intended tools."""
    assert agent_runner._detect_tool_intents("Check this suspicious URL https://c2-exfil.xyz")[0]["tool_name"] == "url_reputation_checker"
    assert agent_runner._detect_tool_intents("Analyze this phishing email: verify your password")[0]["tool_name"] == "phishing_email_analyzer"
    assert agent_runner._detect_tool_intents("Find incidents about credential phishing")[0]["tool_name"] == "incident_search"
    assert agent_runner._detect_tool_intents("Show asset WEB-101 inventory details")[0]["tool_name"] == "asset_inventory_lookup"
    assert agent_runner._detect_tool_intents("Generate a security posture report")[0]["tool_name"] == "security_report_generator"
