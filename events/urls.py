from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (EventViewSet, ReviewListCreateView, RsvpCreateView, RsvpUpdateView)

router = DefaultRouter()
router.register(r'events', EventViewSet, basename='event')
urlpatterns = [
    path('', include(router.urls)),
    path('events/<int:event_id>/reviews/', ReviewListCreateView.as_view(), name='event-reviews'),
    path('events/<int:event_id>/rsvp/', RsvpCreateView.as_view(), name='event-rsvp-create'),
    path('events/<int:event_id>/rsvp/<int:user_id>/', RsvpUpdateView.as_view(), name='event-rsvp-update'),
]