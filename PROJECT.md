# Swaply — Documentation du projet

## Vue d'ensemble

Swaply est une plateforme web communautaire d'échange de compétences. Les utilisateurs créent un profil, listent les compétences qu'ils peuvent enseigner et celles qu'ils souhaitent apprendre, puis envoient des demandes d'échange à d'autres membres. Une fois un échange accepté, les deux parties accèdent à un espace de session avec messagerie en temps réel et partage de ressources. À la fin de l'échange, chaque utilisateur peut noter l'autre, ce qui alimente un score de réputation visible sur les profils et les cartes de la page Browse.

---

## Stack technique

### Backend
| Composant | Technologie |
|---|---|
| Framework | Django 4.2 + Django REST Framework 3.15 |
| Base de données | PostgreSQL |
| Authentification | JWT (simplejwt) + Google OAuth2 |
| Langage | Python 3 |

### Frontend
| Composant | Technologie |
|---|---|
| Pages | HTML5 vanilla |
| Style | CSS3 (variables, grid, flexbox) — fichier unique `style.css` |
| Scripts | JavaScript ES Modules (pas de framework) |
| Communication API | `fetch` avec wrapper `apiFetch` (refresh automatique du token) |

---

## Architecture du projet

```
swaply/
├── frontend/                  # Tout le frontend
│   ├── index.html             # Page d'accueil publique
│   ├── login.html             # Connexion
│   ├── signup.html            # Inscription
│   ├── onboarding.html        # Sélection des compétences après inscription
│   ├── dashboard.html         # Tableau de bord utilisateur
│   ├── browse.html            # Parcourir les utilisateurs
│   ├── profile.html           # Profil et paramètres
│   ├── chat.html              # Session d'échange en direct
│   ├── css/style.css          # Feuille de style unique
│   └── js/
│       ├── api.js             # Wrapper fetch + gestion JWT
│       ├── app.js             # Utilitaires UI (compteurs, scroll)
│       └── notifications.js   # Cloche de notifications (polling)
│
├── authapi/                   # Inscription, connexion, profil (/api/auth/)
├── users/                     # Profils publics, matching (/api/users/)
├── skills/                    # Catalogue de compétences (/api/skills/)
├── swaps/                     # Demandes d'échange (/api/swaps/)
├── chat/                      # Messages de session (/api/chat/)
├── reviews/                   # Notes et avis (/api/reviews/)
├── notifications/             # Notifications (/api/notifications/)
└── swapskills/                # Configuration Django (settings, urls)
```

---

## Modèles de données

### User (users/models.py)
Étend `AbstractUser` de Django.
- `bio` — texte libre
- `location` — ville/pays
- `avatar` — URL d'image
- `skills_offered` — M2M vers Skill
- `skills_wanted` — M2M vers Skill

### Skill (skills/models.py)
- `name` — nom unique
- `category` — choix parmi : technology, arts, music, language, sports, cooking, business, other
- `description` — texte libre

### SwapRequest (swaps/models.py)
- `sender` / `receiver` — FK vers User
- `skill_offered` / `skill_wanted` — FK vers Skill
- `status` — pending → accepted → completed (ou rejected)
- `message` — message d'introduction optionnel
- `created_at`

### Message (chat/models.py)
- `swap` — FK vers SwapRequest
- `sender` — FK vers User
- `content` — texte (peut être vide si resource_url présent)
- `resource_url` / `resource_label` — partage de lien
- `created_at`

### Review (reviews/models.py)
- `swap` — FK vers SwapRequest
- `reviewer` / `reviewee` — FK vers User
- `rating` — entier 1–5
- `comment` — texte optionnel
- Contrainte : une seule review par reviewer par swap

### Notification (notifications/models.py)
- `recipient` — FK vers User
- `kind` — swap_received, swap_accepted, swap_rejected, swap_completed, review_received, message_received
- `title` / `body` / `link`
- `is_read` — booléen

---

## Endpoints API

| Méthode | URL | Description |
|---|---|---|
| POST | /api/auth/register/ | Inscription |
| POST | /api/auth/login/ | Connexion → JWT |
| POST | /api/auth/logout/ | Blacklist du refresh token |
| GET/PATCH | /api/auth/me/ | Profil de l'utilisateur connecté |
| POST | /api/auth/token/refresh/ | Renouvellement du token |
| GET | /api/users/profiles/ | Liste des profils publics |
| GET | /api/users/matching/ | Utilisateurs triés par score de compatibilité |
| GET | /api/skills/ | Catalogue des compétences |
| GET/POST | /api/swaps/ | Liste / création de demandes |
| GET | /api/swaps/{id}/ | Détail d'une demande |
| PATCH | /api/swaps/{id}/accept/ | Accepter |
| PATCH | /api/swaps/{id}/reject/ | Refuser |
| PATCH | /api/swaps/{id}/complete/ | Marquer comme terminé |
| GET/POST | /api/chat/{swap_id}/messages/ | Messages d'une session |
| GET/POST | /api/reviews/ | Notes reçues / créer une note |
| GET | /api/notifications/ | 30 dernières notifications |
| POST | /api/notifications/read-all/ | Tout marquer comme lu |
| POST | /api/notifications/{id}/read/ | Marquer une notification comme lue |

---

## Fonctionnalités principales

### Matching intelligent
Endpoint `GET /api/users/matching/` — calcule un score de compatibilité entre l'utilisateur connecté et chaque autre utilisateur. Le score combine :
- **60%** similarité directe (Jaccard) entre compétences voulues/offertes
- **25%** affinité par catégorie (même domaine même si compétence différente)
- **10%** signal collaboratif (profils similaires aux partenaires passés)
- **5%** bonus de réputation

### Score de réputation
Moyenne des notes reçues (1–5), calculée côté backend via `Avg` Django ORM. Visible sur les cartes Browse et sur la page Profil.

### Notifications
Polling toutes les 15 secondes via `js/notifications.js`. Créées automatiquement à chaque action clé (nouvelle demande, acceptation, refus, complétion, review reçue).

### Session d'échange
Page `chat.html` — polling des messages toutes les 4 secondes. Partage de ressources (URL + label) stocké comme message avec `resource_url`. Bouton "Mark as Complete" déclenche la modal de review.

---

## Installation et lancement

```bash
# 1. Cloner et installer les dépendances
pip install -r requirements.txt

# 2. Configurer les variables d'environnement (.env)
# DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT, SECRET_KEY

# 3. Migrations
python manage.py migrate

# 4. Lancer le serveur
python manage.py runserver

# 5. Frontend — ouvrir index.html avec Live Server (VS Code)
#    ou accéder directement à http://127.0.0.1:8000/
```
