from app.config import settings
from tests.conftest import auth_headers, in_days

BASE = "/api/v1/bookings"


async def test_booking_longer_than_the_limit_is_rejected(client, catalog):
    listing = catalog.add()
    response = await client.post(
        BASE,
        json={"listing_id": str(listing), "start_date": in_days(1), "end_date": in_days(1 + settings.max_booking_days + 1)},
        headers=auth_headers(20),
    )
    assert response.status_code == 400


async def test_booking_at_the_limit_is_accepted(client, catalog):
    listing = catalog.add()
    response = await client.post(
        BASE,
        json={"listing_id": str(listing), "start_date": in_days(1), "end_date": in_days(1 + settings.max_booking_days)},
        headers=auth_headers(20),
    )
    assert response.status_code == 201


async def test_pending_requests_per_user_are_limited(client, catalog, monkeypatch):
    monkeypatch.setattr(settings, "max_pending_bookings_per_user", 2)
    for _ in range(2):
        response = await client.post(
            BASE, json={"listing_id": str(catalog.add()), "start_date": in_days(1), "end_date": in_days(3)},
            headers=auth_headers(20),
        )
        assert response.status_code == 201
    blocked = await client.post(
        BASE, json={"listing_id": str(catalog.add()), "start_date": in_days(1), "end_date": in_days(3)},
        headers=auth_headers(20),
    )
    assert blocked.status_code == 429
    other_user = await client.post(
        BASE, json={"listing_id": str(catalog.add()), "start_date": in_days(1), "end_date": in_days(3)},
        headers=auth_headers(21),
    )
    assert other_user.status_code == 201
