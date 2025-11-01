from rest_framework import viewsets, generics, permissions, filters, status
from rest_framework.pagination import PageNumberPagination
from rest_framework.exceptions import PermissionDenied, ValidationError
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User
from .models import Event, RSVP, Review
from .serializers import (
    EventSerializer, EventDetailSerializer, 
    RsvpSerializer, ReviewSerializer
)
from .permissions import IsOrganizerOrReadOnly, IsPublicOrOrganizer

class StandardResultsSetPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100

class EventViewSet(viewsets.ModelViewSet):
    pagination_class = StandardResultsSetPagination
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'location', 'organizer__username'] 
    ordering_fields = ['start_time', 'created_at']

    def get_queryset(self):
        if self.action == 'list':
            return Event.objects.filter(is_public=True).order_by('start_time')
        return Event.objects.all().order_by('start_time')

    def get_serializer_class(self):
        if self.action in ['retrieve', 'create', 'update', 'partial_update']:
            return EventDetailSerializer
        return EventSerializer

    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'destroy']:
            self.permission_classes = [permissions.IsAuthenticated, IsOrganizerOrReadOnly]
        elif self.action == 'retrieve':
            self.permission_classes = [permissions.IsAuthenticated, IsPublicOrOrganizer]
        elif self.action == 'create':
            self.permission_classes = [permissions.IsAuthenticated]
        else:
            self.permission_classes = [permissions.AllowAny]
        return super().get_permissions()

    def perform_create(self, serializer):
        serializer.save(organizer=self.request.user)

class ReviewListCreateView(generics.ListCreateAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    pagination_class = StandardResultsSetPagination

    def get_queryset(self):
        event_id = self.kwargs['event_id']
        return Review.objects.filter(event_id=event_id).order_by('-created_at')

    def perform_create(self, serializer):
        event = get_object_or_404(Event, id=self.kwargs['event_id'])
        if Review.objects.filter(event=event, user=self.request.user).exists():
             raise ValidationError("You have already reviewed this event.")    
        serializer.save(user=self.request.user, event=event)

class RsvpCreateView(generics.CreateAPIView):
    serializer_class = RsvpSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        event = get_object_or_404(Event, id=self.kwargs['event_id'])
        if RSVP.objects.filter(event=event, user=self.request.user).exists():
            raise ValidationError("You have already RSVP'd to this event.")
        if event.organizer == self.request.user:
            raise ValidationError("You cannot RSVP to your own event.")
        serializer.save(user=self.request.user, event=event)

class RsvpUpdateView(generics.UpdateAPIView):
    serializer_class = RsvpSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'user_id'
     
    def get_queryset(self):
        event = get_object_or_404(Event, id=self.kwargs['event_id'])
        if event.organizer != self.request.user:
            raise PermissionDenied("You are not the organizer of this event.")
        return RSVP.objects.filter(event=event)