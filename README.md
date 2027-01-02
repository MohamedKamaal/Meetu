# MeetU

MeetU is a scheduling API built with **Django REST Framework** that enables businesses, freelancers, and professionals to share a personalized booking page where clients can schedule meetings based on real-time Google Calendar availability.

The platform authenticates hosts using **Google OAuth 2.0 with PKCE**, retrieves availability from Google Calendar using the **FreeBusy API**, calculates conflict-free meeting slots, creates Google Calendar events with **Google Meet** links, and automates confirmation and reminder emails through **Celery** background tasks.

Designed with a layered, service-oriented architecture, MeetU separates API endpoints, business logic, domain models, and asynchronous workflows, resulting in a clean, maintainable, and testable backend codebase.

> **Project Status**
>
> MeetU is an actively developed portfolio project that showcases modern backend engineering practices. The current implementation covers the complete scheduling workflow and backend architecture. For local development, the project uses SQLite and eager Celery execution in debug mode, while Redis is configured for production-style caching and asynchronous task processing.

---

## ✨ Features

- Google OAuth 2.0 authentication with PKCE
- JWT authentication with refresh token support
- Custom Django Host user model
- Public booking pages with unique booking links
- Weekly availability management
- Real-time Google Calendar availability lookup
- Intelligent meeting slot generation
- Conflict-safe booking validation
- Automatic Google Calendar event creation
- Google Meet link generation
- Booking confirmation and reminder emails
- Celery background task processing
- Redis caching for Google API responses
- OpenAPI documentation with Swagger & ReDoc
- Automated testing with Pytest and Factory Boy
- GitHub Actions continuous integration

---

## 🛠 Tech Stack

| Category | Technology |
|----------|------------|
| Language | Python 3 |
| Framework | Django, Django REST Framework |
| Authentication | Google OAuth 2.0, OpenID Connect, Simple JWT |
| Database | SQLite (Development), PostgreSQL Ready |
| Cache | Redis |
| Background Tasks | Celery |
| API Documentation | drf-spectacular (Swagger, ReDoc, OpenAPI) |
| Testing | Pytest, pytest-django, Factory Boy |
| CI/CD | GitHub Actions |

---

## 🏗 Architecture

MeetU follows a layered architecture with a clear separation of responsibilities.

- **Views** handle HTTP requests and responses.
- **Serializers** validate and transform request data.
- **Services** encapsulate business logic such as scheduling, bookings, and Google integrations.
- **Models** represent the application's domain and persistence layer.
- **Celery Tasks** execute asynchronous operations including Google Calendar synchronization and email delivery.

The project is organized into domain-focused Django applications:

- **hosts** – Authentication, Google OAuth, JWT issuance, and host management.
- **bookings** – Scheduling, availability calculation, bookings, Google Calendar integration, and notifications.
- **on_this_day** – Experimental historical events service.
- **common** – Shared utilities, cache helpers, HTTP clients, and email utilities.
- **config** – Project configuration, routing, logging, and Celery setup.