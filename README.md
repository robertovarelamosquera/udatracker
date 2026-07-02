# Udatracker Starter Code

This directory contains the completed code for the Udatracker project: a
minimal Order Tracking service built with Test-Driven Development.

## Project Structure

```
starter/
├── pytest.ini
└── backend/
    ├── app.py                # Flask routes (API layer)
    ├── order_tracker.py       # Business logic (framework-agnostic)
    ├── in_memory_storage.py   # Storage backend
    ├── requirements.txt
    ├── templates/index.html   # Frontend UI
    ├── static/style.css
    ├── static/app.js
    └── tests/
        ├── conftest.py        # Shared fixtures (mock_storage, order_tracker, client)
        ├── test_order_tracker.py  # Unit tests
        └── test_api.py            # Integration tests
```

## Running It

```bash
cd starter
python -m venv venv && source venv/bin/activate   # optional
pip install -r backend/requirements.txt
pytest                       # run all tests
python -m backend.app        # start the server, then visit http://127.0.0.1:5000
```

## Reflection

- **Design decision:** I kept `OrderTracker` completely framework-agnostic
  and gave it a small storage interface (`get_order`, `save_order`,
  `list_orders`). That made it trivial to unit-test with a mock and to
  swap in `InMemoryStorage` for the API layer without touching any
  business logic.
- **Testing insight:** Writing `test_update_order_status_invalid_status_fails_fast`
  caught a real bug — my first draft checked the order's existence
  *before* validating the new status, which meant an invalid status on a
  valid order silently triggered an unnecessary storage call. Reordering
  the validation fixed it and made the fail-fast behavior explicit.
- **Next step:** I'd add a `DELETE /api/orders/<order_id>` endpoint and
  swap `InMemoryStorage` for a persistent backend (SQLite) so data
  survives a server restart.
