import uuid

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_organization(client: AsyncClient):
    response = await client.post(
        "/api/organizations/",
        json={
            "name": "Acme Corporation",
            "stakeholders": "John Doe (CTO), Jane Smith (PM)",
            "team": "Alice, Bob",
            "description": "Enterprise organization focused on cloud migration",
            "related_products": "Platform API, Analytics Dashboard"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Acme Corporation"
    assert data["stakeholders"] == "John Doe (CTO), Jane Smith (PM)"
    assert data["team"] == "Alice, Bob"
    assert data["description"] == "Enterprise organization focused on cloud migration"
    assert data["related_products"] == "Platform API, Analytics Dashboard"
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data


@pytest.mark.asyncio
async def test_create_organization_minimal(client: AsyncClient):
    response = await client.post(
        "/api/organizations/",
        json={"name": "Minimal Organization"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Minimal Organization"
    assert data["stakeholders"] is None
    assert data["team"] is None


@pytest.mark.asyncio
async def test_list_organizations(client: AsyncClient):
    # Create a few organizations
    for i in range(3):
        await client.post(
            "/api/organizations/",
            json={"name": f"Organization {i}"}
        )
    
    response = await client.get("/api/organizations/")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 3
    assert len(data["organizations"]) == 3


@pytest.mark.asyncio
async def test_list_organizations_pagination(client: AsyncClient):
    # Create 5 organizations
    for i in range(5):
        await client.post(
            "/api/organizations/",
            json={"name": f"Organization {i}"}
        )
    
    # Test pagination
    response = await client.get("/api/organizations/?skip=2&limit=2")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 5
    assert len(data["organizations"]) == 2
    assert data["skip"] == 2
    assert data["limit"] == 2


@pytest.mark.asyncio
async def test_get_organization(client: AsyncClient):
    # Create an organization
    create_response = await client.post(
        "/api/organizations/",
        json={"name": "Test Organization"}
    )
    organization_id = create_response.json()["id"]
    
    # Get the organization
    response = await client.get(f"/api/organizations/{organization_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == organization_id
    assert data["name"] == "Test Organization"


@pytest.mark.asyncio
async def test_get_organization_not_found(client: AsyncClient):
    response = await client.get("/api/organizations/999")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_organization(client: AsyncClient):
    # Create an organization
    create_response = await client.post(
        "/api/organizations/",
        json={"name": "Original Name"}
    )
    organization_id = create_response.json()["id"]
    
    # Update the organization
    response = await client.put(
        f"/api/organizations/{organization_id}",
        json={
            "name": "Updated Name",
            "description": "New strategy notes"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Name"
    assert data["description"] == "New strategy notes"


@pytest.mark.asyncio
async def test_update_organization_persists_next_step_todo_id(client: AsyncClient):
    # A next step linked to a todo must round-trip its todo_id through PUT and GET.
    create_response = await client.post(
        "/api/organizations/",
        json={"name": "Steps Org"},
    )
    organization_id = create_response.json()["id"]

    update_response = await client.put(
        f"/api/organizations/{organization_id}",
        json={
            "next_steps": [
                {"what": "Draft SOW", "who": "Alice", "todo_id": 42},
                {"what": "Kickoff", "who": "Bob"},
            ]
        },
    )
    assert update_response.status_code == 200
    updated = update_response.json()
    assert updated["next_steps"][0]["todo_id"] == 42
    assert updated["next_steps"][1]["todo_id"] is None

    # And it persists on a fresh fetch (not just echoed back by the update).
    get_response = await client.get(f"/api/organizations/{organization_id}")
    assert get_response.status_code == 200
    assert get_response.json()["next_steps"][0]["todo_id"] == 42


@pytest.mark.asyncio
async def test_update_organization_partial(client: AsyncClient):
    # Create an organization with all fields
    create_response = await client.post(
        "/api/organizations/",
        json={
            "name": "Full Organization",
            "stakeholders": "Original stakeholders",
            "description": "Original description"
        }
    )
    organization_id = create_response.json()["id"]
    
    # Update only description
    response = await client.put(
        f"/api/organizations/{organization_id}",
        json={"description": "Updated description"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Full Organization"
    assert data["stakeholders"] == "Original stakeholders"
    assert data["description"] == "Updated description"


@pytest.mark.asyncio
async def test_update_organization_not_found(client: AsyncClient):
    response = await client.put(
        "/api/organizations/999",
        json={"name": "Updated Name"}
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_organization(client: AsyncClient):
    # Create an organization
    create_response = await client.post(
        "/api/organizations/",
        json={"name": "Delete Me"}
    )
    organization_id = create_response.json()["id"]
    
    # Delete the organization
    response = await client.delete(f"/api/organizations/{organization_id}")
    assert response.status_code == 204
    
    # Verify it's deleted
    get_response = await client.get(f"/api/organizations/{organization_id}")
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_delete_organization_not_found(client: AsyncClient):
    response = await client.delete("/api/organizations/999")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_organization_is_top_active(client: AsyncClient):
    # Create organization (default is_top_active false)
    create_response = await client.post(
        "/api/organizations/",
        json={"name": "Top Active Org"}
    )
    assert create_response.status_code == 201
    data = create_response.json()
    assert data.get("is_top_active") is False or data.get("is_top_active") == 0
    organization_id = data["id"]

    # Update to set is_top_active true
    update_response = await client.put(
        f"/api/organizations/{organization_id}",
        json={"is_top_active": True}
    )
    assert update_response.status_code == 200
    assert update_response.json().get("is_top_active") is True or update_response.json().get("is_top_active") == 1

    # List with top_active filter
    list_all = await client.get("/api/organizations/")
    assert list_all.status_code == 200
    list_active = await client.get("/api/organizations/?top_active=true")
    assert list_active.status_code == 200
    assert len(list_active.json()["organizations"]) >= 1
    assert any(o["id"] == organization_id for o in list_active.json()["organizations"])

    # Remove from top active
    await client.put(f"/api/organizations/{organization_id}", json={"is_top_active": False})
    list_active_after = await client.get("/api/organizations/?top_active=true")
    assert not any(o["id"] == organization_id for o in list_active_after.json()["organizations"])


@pytest.mark.asyncio
async def test_list_organization_todos_unions_direct_and_project_links(client: AsyncClient):
    org_r = await client.post(
        "/api/organizations/", json={"name": "Union Test Org"}
    )
    assert org_r.status_code == 201
    org_id = org_r.json()["id"]
    project_r = await client.post(
        "/api/projects/",
        json={"name": "Project In Org", "organization_id": org_id, "status": "Active"},
    )
    assert project_r.status_code == 201
    project_id = project_r.json()["id"]

    r1 = await client.post(
        "/api/todos/",
        json={"title": "Via project", "status": "Open", "project_id": project_id},
    )
    assert r1.status_code == 201
    r2 = await client.post(
        "/api/todos/",
        json={"title": "Direct org", "status": "Open", "organization_id": org_id},
    )
    assert r2.status_code == 201

    list_r = await client.get(f"/api/organizations/{org_id}/todos")
    assert list_r.status_code == 200
    data = list_r.json()
    assert data["total"] == 2
    titles = {t["title"] for t in data["todos"]}
    assert "Via project" in titles
    assert "Direct org" in titles


@pytest.mark.asyncio
async def test_create_duplicate_organization_case_insensitive_returns_409(client: AsyncClient):
    first = await client.post("/api/organizations/", json={"name": "ResMed"})
    assert first.status_code == 201

    duplicate = await client.post("/api/organizations/", json={"name": "resmed"})
    assert duplicate.status_code == 409
    assert "already exists" in duplicate.json()["detail"].lower()


@pytest.mark.asyncio
async def test_update_organization_rename_conflict_returns_409(client: AsyncClient):
    await client.post("/api/organizations/", json={"name": "Org Alpha"})
    beta = await client.post("/api/organizations/", json={"name": "Org Beta"})
    beta_id = beta.json()["id"]

    conflict = await client.put(
        f"/api/organizations/{beta_id}",
        json={"name": "org alpha"},
    )
    assert conflict.status_code == 409
    assert "already exists" in conflict.json()["detail"].lower()


@pytest.mark.asyncio
async def test_get_organization_by_name_case_insensitive(client: AsyncClient):
    created = await client.post("/api/organizations/", json={"name": "Case Org"})
    assert created.status_code == 201
    org_id = created.json()["id"]

    found = await client.get(
        "/api/organizations/search/by-name",
        params={"name": "case org"},
    )
    assert found.status_code == 200
    assert found.json()["id"] == org_id


@pytest.mark.asyncio
async def test_list_organization_todos_includes_meeting_source(client: AsyncClient):
    org_r = await client.post(
        "/api/organizations/", json={"name": "Meeting Org For Todos API"}
    )
    assert org_r.status_code == 201
    org_id = org_r.json()["id"]

    meeting_id = f"mtg-org-api-{uuid.uuid4().hex[:12]}"
    meet_r = await client.post(
        "/api/meeting-refs/",
        json={
            "meeting_id": meeting_id,
            "org_id": org_id,
            "content": "# Test meeting\n\nNotes for org todos.",
        },
    )
    assert meet_r.status_code == 201
    meeting_db_id = meet_r.json()["id"]

    todo_r = await client.post(
        "/api/todos/",
        json={
            "title": "Via meeting source",
            "status": "Open",
            "source_type": "meeting",
            "source_id": meeting_db_id,
        },
    )
    assert todo_r.status_code == 201

    list_r = await client.get(f"/api/organizations/{org_id}/todos")
    assert list_r.status_code == 200
    data = list_r.json()
    titles = {t["title"] for t in data["todos"]}
    assert "Via meeting source" in titles


@pytest.mark.asyncio
async def test_create_organization_with_steps(client: AsyncClient):
    response = await client.post(
        "/api/organizations/",
        json={
            "name": "Steps Org",
            "past_steps": [{"what": "Kickoff meeting", "who": "Alice"}],
            "next_steps": [{"what": "Send proposal", "who": "Bob"}],
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert len(data["past_steps"]) == 1
    assert data["past_steps"][0]["what"] == "Kickoff meeting"
    assert len(data["next_steps"]) == 1
    assert data["next_steps"][0]["who"] == "Bob"


@pytest.mark.asyncio
async def test_update_organization_steps(client: AsyncClient):
    create_response = await client.post(
        "/api/organizations/",
        json={"name": "Steps Update Org"},
    )
    organization_id = create_response.json()["id"]

    update_response = await client.put(
        f"/api/organizations/{organization_id}",
        json={
            "past_steps": [{"what": "Completed review", "who": "Team"}],
            "next_steps": [{"what": "Schedule follow-up", "who": "Jane"}],
        },
    )
    assert update_response.status_code == 200
    data = update_response.json()
    assert data["past_steps"][0]["what"] == "Completed review"
    assert data["next_steps"][0]["what"] == "Schedule follow-up"

    clear_response = await client.put(
        f"/api/organizations/{organization_id}",
        json={"past_steps": None, "next_steps": None},
    )
    assert clear_response.status_code == 200
    cleared = clear_response.json()
    assert cleared["past_steps"] is None
    assert cleared["next_steps"] is None


@pytest.mark.asyncio
async def test_export_organization_includes_org_steps(client: AsyncClient):
    create_response = await client.post(
        "/api/organizations/",
        json={
            "name": "Export Steps Org",
            "past_steps": [{"what": "Org past action", "who": "Alice"}],
            "next_steps": [{"what": "Org next action", "who": "Bob"}],
        },
    )
    assert create_response.status_code == 201
    organization_id = create_response.json()["id"]

    export_response = await client.post(f"/api/organizations/{organization_id}/export")
    assert export_response.status_code == 200
    export_path = export_response.json()["absolute_path"]
    assert export_path
    content = open(export_path, encoding="utf-8").read()
    assert "## Past Steps" in content
    assert "Org past action (Alice)" in content
    assert "## Next Steps" in content
    assert "Org next action (Bob)" in content

