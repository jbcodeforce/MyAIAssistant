"""Validation rules for organization API schemas."""

from app.api.schemas.organization import OrganizationCreate, OrganizationUpdate


def test_organization_create_preserves_step_todo_id() -> None:
    org = OrganizationCreate(
        name="Acme",
        next_steps=[{"what": "Draft SOW", "who": "Alice", "todo_id": 7}],
    )
    assert len(org.next_steps) == 1
    assert org.next_steps[0].todo_id == 7


def test_organization_update_preserves_step_todo_id() -> None:
    update = OrganizationUpdate(
        next_steps=[
            {"what": "Draft SOW", "who": "Alice", "todo_id": 7},
            {"what": "Kickoff", "who": "Bob"},
        ],
    )
    # CRUD uses exclude_unset=True; a provided todo_id must survive the dump,
    # while a step that omits it simply carries no todo_id (key absent, not an error).
    dumped = update.model_dump(exclude_unset=True)
    assert dumped["next_steps"][0]["todo_id"] == 7
    assert dumped["next_steps"][1].get("todo_id") is None
