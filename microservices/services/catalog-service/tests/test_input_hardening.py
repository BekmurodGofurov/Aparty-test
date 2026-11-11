import pytest

from tests.conftest import LISTING_PAYLOAD, auth_headers

BASE = "/api/v1/listings"
SEARCH = f"{BASE}/search"
STUDENT = 20


async def test_premium_is_gone(client, create_listing):
    listing = await create_listing()
    response = await client.post(f"{BASE}/{listing['id']}/upgrade-to-premium", headers=auth_headers(1))
    assert response.status_code in (404, 405)
    assert "is_premium" not in listing


async def test_premium_flag_in_payload_is_ignored(client):
    response = await client.post(BASE, json={**LISTING_PAYLOAD, "is_premium": True}, headers=auth_headers(1))
    assert response.status_code == 201
    assert "is_premium" not in response.json()


@pytest.mark.parametrize(
    "overrides",
    [
        {"latitude": 91},
        {"longitude": -181},
        {"floor": 9, "total_floors": 5},
        {"description": "x" * 5001},
        {"images": ["https://cdn.test/a.jpg"] * 21},
        {"images": ["javascript:alert(1)"]},
        {"images": ["https://cdn.test/" + "a" * 500]},
        {"amenities": {f"k{i}": True for i in range(51)}},
        {"rooms_count": 500},
    ],
)
async def test_create_rejects_out_of_range_input(client, overrides):
    response = await client.post(BASE, json={**LISTING_PAYLOAD, **overrides}, headers=auth_headers(1))
    assert response.status_code == 422


async def test_patch_cannot_delete_listing(client, create_listing):
    listing = await create_listing()
    response = await client.patch(f"{BASE}/{listing['id']}", json={"status": "deleted"}, headers=auth_headers(1))
    assert response.status_code == 422
    assert (await client.get(f"{BASE}/{listing['id']}")).status_code == 200


async def test_owner_filter_excludes_roommate_ads(client, create_listing):
    apartment = await create_listing(owner_id=1)
    await client.post(
        f"{BASE}/{apartment['id']}/roommate",
        json={"available_spaces": 1, "price": 700000},
        headers=auth_headers(STUDENT, "student"),
    )
    owners = (await client.get(SEARCH, params={"owner_role": "owner"})).json()
    assert [item["id"] for item in owners["listings"]] == [apartment["id"]]
    assert (await client.get(SEARCH, params={"owner_role": "student"})).json()["total"] == 1
    assert (await client.get(SEARCH, params={"owner_role": "admin"})).status_code == 422


async def test_search_treats_wildcards_literally(client, create_listing):
    await create_listing(title="Cozy room")
    assert (await client.get(SEARCH, params={"q": "%"})).json()["total"] == 0
    assert (await client.get(SEARCH, params={"q": "Cozy_room"})).json()["total"] == 0
    assert (await client.get(SEARCH, params={"q": "Cozy room"})).json()["total"] == 1


async def test_owner_views_are_not_counted(client, create_listing):
    listing = await create_listing(owner_id=1)
    await client.get(f"{BASE}/{listing['id']}", headers=auth_headers(1))
    await client.get(f"{BASE}/{listing['id']}", headers=auth_headers(2))
    assert (await client.get(f"{BASE}/{listing['id']}")).json()["views_count"] == 2


async def test_batch_booking_info_skips_deleted_listings(client, create_listing):
    kept = await create_listing()
    gone = await create_listing()
    await client.delete(f"{BASE}/{gone['id']}", headers=auth_headers(1))
    response = await client.get(f"{BASE}/batch/booking-info", params={"ids": f"{kept['id']},{gone['id']}"})
    assert [item["id"] for item in response.json()] == [kept["id"]]


async def test_mark_available_keeps_roommate_places(client, create_listing):
    apartment = await create_listing(owner_id=1, max_guests=4)
    ad = (
        await client.post(
            f"{BASE}/{apartment['id']}/roommate",
            json={"available_spaces": 2, "price": 700000},
            headers=auth_headers(STUDENT, "student"),
        )
    ).json()
    await client.post(f"{BASE}/{ad['id']}/mark-available", headers=auth_headers(STUDENT, "student"))
    assert (await client.get(f"{BASE}/{ad['id']}")).json()["available_spaces"] == 2


async def test_my_listings_supports_paging(client, create_listing):
    for _ in range(3):
        await create_listing(owner_id=7)
    first = await client.get(f"{BASE}/me", params={"limit": 2}, headers=auth_headers(7))
    rest = await client.get(f"{BASE}/me", params={"limit": 2, "offset": 2}, headers=auth_headers(7))
    assert (len(first.json()), len(rest.json())) == (2, 1)
