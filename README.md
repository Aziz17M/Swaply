# Swaply

A community-driven skill exchange platform. Users list the skills they can teach and the ones they want to learn, get matched with compatible partners, and conduct their exchanges in a dedicated session with real-time chat, resource sharing, and a mutual rating system.

---

## Tech Stack

**Backend** — Django 4.2 · Django REST Framework · PostgreSQL · JWT (simplejwt)  
**Frontend** — HTML5 · CSS3 · Vanilla JavaScript (ES Modules)

---

## Features

- **Smart matching** — compatibility score based on skill overlap, category affinity, collaborative filtering, and reputation
- **Swap lifecycle** — send request → accept → live session → mark complete
- **Real-time chat** — polling-based messaging during active sessions
- **Resource sharing** — share links with labels inside a session
- **Reviews & reputation** — 1–5 star ratings after each completed swap, visible on profiles and browse cards
- **Notifications** — bell icon with live polling, covers all key events
- **Onboarding** — guided skill selection after signup

---

## Project Structure

```
swaply/
├── frontend/          # All HTML, CSS, JS
│   ├── css/
│   ├── js/
│   └── *.html
├── authapi/           # Auth endpoints (register, login, logout, me)
├── users/             # User profiles + matching algorithm
├── skills/            # Skill catalog
├── swaps/             # Swap request management
├── chat/              # Session messaging
├── reviews/           # Ratings and reviews
├── notifications/     # Notification system
└── swapskills/        # Django settings and URLs
```

---

## Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env with your DB credentials and SECRET_KEY

# Run migrations
python manage.py migrate

# Create a superuser (optional, for /admin/)
python manage.py createsuperuser

# Start the server
python manage.py runserver
```

Open `http://127.0.0.1:8000/` or use VS Code Live Server on `index.html`.

---

## API

Base URL: `http://127.0.0.1:8000/api/`

| Endpoint | Description |
|---|---|
| `POST /auth/register/` | Sign up |
| `POST /auth/login/` | Get JWT tokens |
| `GET/PATCH /auth/me/` | Current user profile |
| `GET /users/profiles/` | All user profiles |
| `GET /users/matching/` | Users ranked by compatibility score |
| `GET /skills/` | Skill catalog |
| `GET/POST /swaps/` | List / create swap requests |
| `PATCH /swaps/{id}/accept/` | Accept a request |
| `PATCH /swaps/{id}/complete/` | Mark as completed |
| `GET/POST /chat/{swap_id}/messages/` | Session messages |
| `GET/POST /reviews/` | Reviews |
| `GET /notifications/` | Notifications |

---

## Environment Variables

```env
SECRET_KEY=your-secret-key
DEBUG=True
DB_NAME=swaply
DB_USER=postgres
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=5432
```
