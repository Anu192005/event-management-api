# Event Management System API

This is a Django REST Framework API for managing events, RSVPs, and reviews, built as an assignment (PYTHONIIP01010).

## Features

* **JWT Authentication**: Secure API endpoints using JSON Web Tokens.
* **Event Management**: Full CRUD operations for events (`/api/events/`).
* **Custom Permissions**:
    * Only event organizers can update or delete their events.
    * Private events are only visible to their organizer.
* **Event RSVPs**:
    * Users can RSVP to an event (`POST /api/events/{id}/rsvp/`).
    * Organizers can update a user's RSVP status (`PATCH /api/events/{id}/rsvp/{user_id}/`).
* **Event Reviews**:
    * Users can post a review for an event (`POST /api/events/{id}/reviews/`).
    * All reviews for an event can be listed (`GET /api/events/{id}/reviews/`).
* **Pagination**: All list endpoints are paginated.
* **Search & Filtering**: The main `/api/events/` endpoint supports searching by `title`, `location`, and `organizer__username`.

## Project Structure

* `event_manager/`: Main Django project configuration.
* `users/`: Django app for `UserProfile` and user registration.
* `events/`: Django app for `Event`, `RSVP`, and `Review` models and API logic.
* `media/`: (Git-ignored) Directory for user-uploaded profile pictures.

## Setup and Installation

1.  **Clone the repository:**
    ```bash
    git clone <your-repo-url>
    cd event-management-system
    ```

2.  **Create a virtual environment and activate it:**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
    *(Note: You will need to create a `requirements.txt` file)*
    ```bash
    pip freeze > requirements.txt
    ```
    *At a minimum, it will need: `django`, `djangorestframework`, `djangorestframework-simplejwt`*

4.  **Run database migrations:**
    ```bash
    python manage.py migrate
    ```

5.  **Create a superuser (optional, for admin access):**
    ```bash
    python manage.py createsuperuser
    ```

6.  **Run the development server:**
    ```bash
    python manage.py runserver
    ```
    The API will be available at `http://127.0.0.1:8000/`.

## API Endpoints

### Authentication

* `POST /api/auth/register/`: Register a new user.
    * **Body**: `{ "username": "newuser", "email": "user@example.com", "password": "pass", "password2": "pass" }`
* `POST /api/token/`: Obtain JWT access and refresh tokens.
    * **Body**: `{ "username": "newuser", "password": "pass" }`
* `POST /api/token/refresh/`: Refresh an expired access token.
    * **Body**: `{ "refresh": "<refresh_token>" }`

### Events

* `POST /api/events/`: Create a new event. (Auth required)
* `GET /api/events/`: List all public events. Supports search:
    * `?search=Test`
    * `?ordering=start_time`
* `GET /api/events/{id}/`: Get details for a specific event. (Auth required, respects private event permissions)
* `PUT /api/events/{id}/`: Update an event. (Organizer only)
* `PATCH /api/events/{id}/`: Partially update an event. (Organizer only)
* `DELETE /api/events/{id}/`: Delete an event. (Organizer only)

### Reviews

* `POST /api/events/{event_id}/reviews/`: Add a review for an event. (Auth required)
    * **Body**: `{ "rating": 5, "comment": "Great event!" }`
* `GET /api/events/{event_id}/reviews/`: List all reviews for an event.

### RSVPs

* `POST /api/events/{event_id}/rsvp/`: RSVP for an event. (Auth required)
    * **Body**: `{ "status": "Going" }` (Choices: 'Going', 'Maybe', 'Not Going')
* `PATCH /api/events/{event_id}/rsvp/{user_id}/`: Update a user's RSVP status. (Organizer only)
    * **Body**: `{ "status": "Not Going" }`