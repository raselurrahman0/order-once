# Order Once

A product page, an order button and a backend that saves the order. One order stays one order, even with fast clicks, a slow network or a page refresh.

**Stack:** React (Vite), Django, MySQL

## Run it (two VS Code terminals)

You need Python 3.10+ and Node 18+.

First create the database (MySQL Workbench, phpMyAdmin or the mysql shell). XAMPP users: start MySQL; the root password is usually empty.

    CREATE DATABASE order_once CHARACTER SET utf8mb4;

If your MySQL has a password, set it in the backend terminal before `migrate`:

    $env:DB_PASSWORD="your_password"       # Windows PowerShell
    export DB_PASSWORD="your_password"     # Mac/Linux

Terminal 1 (backend):

    cd backend
    python -m venv venv
    venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py runserver

Terminal 2 (frontend):

    cd frontend
    npm install
    npm run dev

Open http://localhost:5173

## How duplicates are prevented

The idea is an *idempotency key*: a unique ID for one intended purchase. Sending it again means "the same order", not "another one".

| Layer | Protection | Handles |
|---|---|---|
| Frontend | A `useRef` lock and a disabled button | Fast repeated clicks |
| Frontend | Key saved in `localStorage` before sending | Refresh, closed tab, retry, second tab |
| Backend | The same key returns the saved order | Repeated requests |
| Database | `unique=True` on the key | Requests arriving at the same moment |

The database constraint is the final guarantee. The frontend only makes sure the same key is reused.

A second pair is ordered only when the customer presses "Order another pair".

## Check it yourself

1. **Fast clicks:** click "Place order" many times.
2. **Slow network and refresh:** open http://localhost:5173/?slow (the server replies 5 seconds late), order, then refresh. The same order is confirmed.
3. **Backend down:** stop Django, order, start it again, press "Retry order".
4. **Automated tests:** `python manage.py test orders` in `backend`.
5. **30 simultaneous requests:** with the server running, `python stress_test.py` in `backend`.

Saved order count: http://127.0.0.1:8000/api/orders

To start over, press "Order another pair".

## Limits

- There is no login. If someone clears browser storage or uses another device, the server treats it as a new customer. A real shop would tie the key to a user's cart or checkout session.
- Settings are for local use only (`DEBUG=True`, demo secret key, no CSRF because there are no cookies).
- A real system would take the price from a product table.

## Reset

"Reset" deletes only the order made by your browser, so you can test again.

## Deploy (Render + TiDB Cloud)

- Build: `cd frontend && npm install && npm run build && cd ../backend && pip install -r requirements.txt && python manage.py migrate`
- Start: `cd backend && gunicorn config.wsgi --threads 8`
- Variables: `SECRET_KEY`, `DEBUG=0`, `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, `DB_SSL=1`, `PYTHON_VERSION`
