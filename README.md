# Albert David – Pharmaceutical Information and Management System (`AlbertDavidPIMS`)

Web-based pharmaceutical information and management system built with **Python** and **Django**.

## Week 1 Scope
- Django project named `AlbertDavidPIMS`
- Focused modular apps:
  - `core` — Home, About, Company Activities, Contact
  - `products` — Product categories, searchable catalog, and product details
  - `services` — Healthcare services listing and detail pages
  - `enquiries` — Validated enquiry submission and confirmation workflow
  - `distributors` — Regional distributor directory and restricted distributor portal
  - `customers` — Customer registration, profile management, and enquiry tracking portal
  - `administration` — Staff-only administration dashboard and enquiry status updates
- Shared `templates/` (with `base.html`, partials, registration, and error pages), `static/`, and `media/` directories
- SQLite database for development and testing
- Environment-based secret management (`.env` excluded from Git; `.env.example` included)

## Local Setup

1. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

2. Create a `.env` file from `.env.example`:
   ```powershell
   Copy-Item .env.example .env
   ```
   Set a strong random `DJANGO_SECRET_KEY` inside `.env`.

3. Run migrations and load sample non-credential data:
   ```powershell
   python manage.py makemigrations
   python manage.py migrate
   python manage.py seed_data
   ```

4. Create an administrator account locally:
   ```powershell
   python manage.py createsuperuser
   ```

5. Start the development server:
   ```powershell
   python manage.py runserver
   ```

## Running Tests
```powershell
python manage.py check
python manage.py test
```

## Security Notes
- `.env`, `db.sqlite3`, `media/*` (except `.gitkeep`), and local environment files are excluded via `.gitignore`.
- No secret keys, passwords, or private uploads are committed to the repository.

