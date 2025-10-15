# Copilot Instructions for Smart Event Management System

## Project Architecture & Key Components
- **Database Layer** (`database/`): MySQL schema, triggers, and sample data. All persistent data flows through this layer. Schema is defined in `schema.sql`.
- **Backend Layer** (`backend/`): Flask-based API (`app.py`) handles business logic, event scheduling, clash detection, and notification triggers. Configuration in `config.py`. Use `requirements.txt` for dependencies.
- **Frontend Layer** (`frontend/`): HTML/CSS/JS interface for students, organizers, and admins. Entry points: `index.html`, `admin.html`, `login.html`. Scripts in `script.js`, `admin-script.js`.
- **AI Layer** (`ai_module/`): Python modules for event recommendation and time optimization. Main files: `recommendation_engine.py`, `api_integration.py`.

## Developer Workflows
- **Setup**: Run `install.py` or follow steps in `README.md` (clone repo, set up MySQL, install Python deps, configure env vars).
- **Run App**: Use `run_app.py` (Python) or `server.js` (Node.js) depending on backend choice. For Flask, run `backend/app.py`.
- **Testing**: Place tests in `tests/`. No standard test runner; add new tests as standalone scripts or use pytest conventions.
- **Database**: Use scripts in `database/` to initialize schema and load sample data. Triggers in `triggers.sql`.

## Patterns & Conventions
- **Role-based Access**: Frontend and backend code is segmented by user role (student, organizer, admin). Check for role checks in API endpoints and UI logic.
- **Clash Detection**: Implemented in backend (`app.py`). AI optimization logic in `ai_module/`.
- **Notifications**: Email/SMS logic in `backend/notification_service.py`. Integrate with external APIs as needed.
- **Environment Variables**: Example config in `backend/env_example.txt`. Always use config files for secrets and connection strings.
- **Frontend**: Vanilla JS and HTML; React integration is partial. Use `styles.css` for global styles.

## Integration Points
- **AI Module**: Backend calls into `ai_module/` for recommendations and scheduling.
- **Database**: All backend logic interacts with MySQL via SQLAlchemy or direct queries.
- **Notifications**: External APIs for email/SMS; see `notification_service.py` for integration patterns.

## Examples
- To add a new event type, update the schema in `database/schema.sql`, backend logic in `app.py`, and frontend forms in `admin.html`.
- For new notification channels, extend `notification_service.py` and update relevant frontend UI.

## References
- See `README.md` for setup and architecture overview.
- Use `docs/API_DOCUMENTATION.md` for API details.
- Check `backend/requirements.txt` for Python dependencies.

---

**Feedback:** If any section is unclear or missing, please specify which workflows, patterns, or integration details need further documentation.
