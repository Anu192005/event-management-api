from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Event
from django.utils import timezone
import datetime

class EventAPITests(APITestCase):

    def setUp(self):
        self.organizer = User.objects.create_user(username='organizer', password='password123')
        self.normal_user = User.objects.create_user(username='normaluser', password='password123')
        self.public_event = Event.objects.create(
            title="Public Event",
            description="Everyone can see this.",
            organizer=self.organizer,
            location="Online",
            start_time=timezone.now() + datetime.timedelta(days=5),
            end_time=timezone.now() + datetime.timedelta(days=6),
            is_public=True
        )
        self.private_event = Event.objects.create(
            title="Private Event",
            description="Only organizer can see.",
            organizer=self.organizer,
            location="Secret",
            start_time=timezone.now() + datetime.timedelta(days=10),
            end_time=timezone.now() + datetime.timedelta(days=11),
            is_public=False
        )
        
        response = self.client.post('/api/token/', {'username': 'organizer', 'password': 'password123'}, format='json')
        self.organizer_token = response.data['access']
        response = self.client.post('/api/token/', {'username': 'normaluser', 'password': 'password123'}, format='json')
        self.normal_user_token = response.data['access']


    def test_list_public_events_anonymous(self):
        response = self.client.get('/api/events/', format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['title'], "Public Event")

    def test_retrieve_private_event_anonymous(self):
        response = self.client.get(f'/api/events/{self.private_event.id}/', format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_retrieve_private_event_non_organizer(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.normal_user_token}')
        response = self.client.get(f'/api/events/{self.private_event.id}/', format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
    def test_retrieve_private_event_organizer(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.organizer_token}')
        response = self.client.get(f'/api/events/{self.private_event.id}/', format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], "Private Event")

    def test_create_event_authenticated(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.normal_user_token}')
        event_data = {
            "title": "New Event",
            "description": "A test event.",
            "location": "Test Location",
            "start_time": timezone.now() + datetime.timedelta(days=1),
            "end_time": timezone.now() + datetime.timedelta(days=2)
        }
        response = self.client.post('/api/events/', event_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['title'], "New Event")
        self.assertEqual(response.data['organizer']['username'], "normaluser") # Check organizer is set

    def test_update_event_organizer(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.organizer_token}')
        update_data = {"title": "Public Event Updated"}
        response = self.client.patch(f'/api/events/{self.public_event.id}/', update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], "Public Event Updated")

    def test_update_event_non_organizer(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.normal_user_token}')
        update_data = {"title": "Trying to update"}
        response = self.client.patch(f'/api/events/{self.public_event.id}/', update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
    def test_delete_event_organizer(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.organizer_token}')
        response = self.client.delete(f'/api/events/{self.public_event.id}/', format='json')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Event.objects.filter(id=self.public_event.id).exists())

    def test_delete_event_non_organizer(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.normal_user_token}')
        response = self.client.delete(f'/api/events/{self.public_event.id}/', format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(Event.objects.filter(id=self.public_event.id).exists())
