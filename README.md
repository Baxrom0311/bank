# Savdo Tizimi — Sales Management

Django REST sales and trading management system: customers, orders, accounts and
reporting, with the data model documented up front.

[![Django](https://img.shields.io/badge/Django-REST-092E20?logo=django&logoColor=white)](savdo_tizimi/)
[![Render](https://img.shields.io/badge/deploy-Render-46E3B7?logo=render&logoColor=white)](render.yaml)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

## Apps

| App | Responsibility |
|---|---|
| `accounts` | Users, roles, `permissions.py` and `decorators.py` for access control |
| `customers` | Customer records, with both API and server-rendered views |
| `orders` | Orders and order lines |

## Documentation

| File | What |
|---|---|
| `SAVDO_TIZIMI_ARXITEKTURA.md` | Architecture notes |
| `savdo_tizimi_erd.html` | Entity-relationship diagram, open in a browser |
| `dashboard_preview.html` | Static preview of the dashboard |

## Run

```bash
cd savdo_tizimi
cp .env.example .env
pip install -r requirements.txt
python manage.py migrate
python manage.py ensure_demo_admin     # demo administrator
python manage.py runserver
```

Deployment is configured for Render in `render.yaml`.

## License

MIT — see [LICENSE](LICENSE).
