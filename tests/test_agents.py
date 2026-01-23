from datetime import datetime
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.agents import normalize_event_type
from app.models import UserActivityEvent


def test_normalize_event_type_mappings():
    assert normalize_event_type("page_view") == "view"
    assert normalize_event_type("PAGE_VIEW") == "view"
    assert normalize_event_type("add_to_cart") == "cart-add"
    assert normalize_event_type("purchase") == "purchase"


def test_user_activity_event_valid():
    event = UserActivityEvent(
        user_id=uuid4(),
        timestamp=datetime.utcnow(),
        event_type="page_view",
        payload={"page": "/home"},
    )
    assert event.event_type == "page_view"
    assert event.payload["page"] == "/home"


def test_user_activity_event_invalid_uuid():
    with pytest.raises(ValidationError):
        UserActivityEvent(
            user_id="not-a-uuid",
            timestamp=datetime.utcnow(),
            event_type="page_view",
            payload={"page": "/home"},
        )


def test_user_activity_event_invalid_timestamp():
    with pytest.raises(ValidationError):
        UserActivityEvent(
            user_id=uuid4(),
            timestamp="not-a-timestamp",
            event_type="page_view",
            payload={"page": "/home"},
        )
