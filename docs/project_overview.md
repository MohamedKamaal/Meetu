# 📅 MeetU

MeetU is a scheduling and booking backend that helps professionals and organizations automate meeting scheduling without endless back-and-forth messages.

It is designed for use cases such as:
- Companies scheduling interviews with candidates
- Doctors managing patient appointments
- Consultants and service providers managing client meetings

## How It Works

1. The host connects MeetU with their Google account.
2. MeetU uses Google OAuth 2.0 to access the host's calendar availability.
3. The host configures:
   - Weekly availability periods
   - Meeting duration
   - Buffer time between meetings
   - Timezone
   - Reminder preferences
4. MeetU generates a unique booking link.
5. Clients open the link, select an available time slot, and provide their name and email.
6. MeetU creates the booking, sends confirmation emails, and schedules reminders with Google Meet links.

Clients do not need a Google account.

## Core Features

### Authentication & Integration
- Google social login
- JWT authentication
- Google OAuth 2.0 Calendar integration
- Automatic Google Calendar creation for booked meetings

### Availability Management
- Host weekly availability configuration
- Retrieve busy periods from connected calendars
- Availability calculation algorithm:
  - Parse calendar busy events
  - Group events by date
  - Sort intervals
  - Merge overlapping intervals
  - Subtract busy time from available time
  - Split availability into bookable slots
  - Support client timezone conversion

### Booking System
- Unique booking links for hosts
- Client booking without account creation
- Meeting duration configuration
- Buffer time between meetings
- Booking history
- Confirmation emails
- Reminder emails
- Google Meet integration

### Background Processing
- Celery task definitions for event creation, confirmation email, and reminder email
- LocMemCache during development and RedisCache in non-debug mode

## Technologies

- Python
- Django
- Django REST Framework
- SQLite
- Redis (configured for non-debug cache and Celery)
- Celery
- GitHub Actions
- Pytest

## Development Roadmap

- [x] Google social authentication
- [x] JWT authentication
- [x] Google Calendar OAuth integration
- [x] Calendar discovery and event insertion
- [x] Retrieve host calendars and busy periods
- [x] Availability calculation engine
- [x] Booking workflow

- [ ] Fix and complete dedicated Google Calendar creation
- [ ] Complete recurring buffer-time handling
- [ ] Client timezone conversion
- [ ] Fix overlap and concurrency handling
- [ ] Full test coverage
- [ ] Docker setup
- [ ] Align CI dependencies and database settings
- [ ] Performance optimization
- [ ] Production deployment