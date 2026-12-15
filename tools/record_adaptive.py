"""Capture the synthetic adaptive journey using the assistant's installed extras."""
import json
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

from genai_assistant_service.routers.identity import Caller
from genai_assistant_service.services.assistant import AssistantService, Forbidden
from genai_assistant_service.services.conversations import Conversations
from genai_assistant_service.standins.landscape import Landscape
from genai_assistant_service.tools.catalog import tools

SOURCE = "8c5fb7e48c1c85c1acedb225cd1bc41c61c51b9c"


def capture():
    """Export an allowlisted projection. Keep raw request and response payloads out."""
    from os import environ

    for key in ("E2A_PROVIDER_PROFILE", "E2A_WORKLOAD_IDENTITY", "GENAI_STATE_BACKEND",
                "GENAI_CONVERSATION_BACKEND", "GENAI_DOCUMENTS_DIR"):
        if key in environ:
            raise RuntimeError(f"Unset {key} to use the offline synthetic fixture")
    world = Landscape()
    assistant = AssistantService(tools=tools(transports=world.transports()))
    owner = Caller("acme", "investigator", "investigator")
    chat = Conversations(assistant)
    cid = chat.create(owner)["conversation_id"]
    turns = []

    def append(question, label, version, status):
        response = chat.turn(owner, cid, SimpleNamespace(
            text=question, turn_id=uuid4(), expected_version=version), "synthetic-replay")
        assert response["status"] == status
        turns.append({
            "label": label, "status": status,
            "sources": sorted({citation.split(":", 1)[0] for citation in response["citations"]}),
            "ledger_postings": len(world.posted()),
        })
        return response

    first = append("Why is settlement cost higher for bank line L-1001?", "Investigate settlement cost", 0, "COMPLETED")
    assert "12.50 EUR" in first["answer"]
    fee = append("Was that a surcharge?", "Check the surcharge policy", 1, "COMPLETED")
    assert "cannot confirm" in fee["answer"]
    append("Focus on that record", "Return to the prior record", 2, "COMPLETED")
    proposal = append("Propose an adjustment", "Propose an adjustment", 3, "AWAITING_APPROVAL")
    assert not world.posted()
    turns[-1]["adjustment"] = {k: proposal["proposal"][k] for k in ("action", "amount", "currency")}
    approval = proposal["approval_id"]
    decided = assistant.approve(approval, "acme", "approver", "finance-approver")
    assert decided["receipt"]["read_back"]
    try:
        assistant.approve(approval, "acme", "approver", "finance-approver")
    except Forbidden:
        pass  # The checkpoint was already decided.
    turns.append({"label": "Second person approves", "status": "APPROVED", "sources": [],
                  "ledger_postings": len(world.posted()), "readback": True})
    status = append("Status?", "Check the approval status", 4, "APPROVED")
    assert status["receipt"]["read_back"] and len(world.posted()) == 1
    turns[-1]["readback"] = True
    return {"mode": "recorded offline simulation", "assistant_commit": SOURCE, "turns": turns}


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "data/recordings/adaptive_conversation.json"
    target.write_text(json.dumps(capture(), indent=2) + "\n", encoding="utf-8")
