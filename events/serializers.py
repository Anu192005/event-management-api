from rest_framework import serializers
from .models import Event, RSVP, Review
from users.serializers import UserSerializer 

class ReviewSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    class Meta:
        model = Review
        fields = ['id', 'user', 'rating', 'comment', 'created_at']
        read_only_fields = ['user'] 

class RsvpSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    class Meta:
        model = RSVP
        fields = ['id', 'user', 'status']
        read_only_fields = ['user']

class EventSerializer(serializers.ModelSerializer):
    organizer = UserSerializer(read_only=True)
    class Meta:
        model = Event
        fields = [
            'id', 'title', 'location', 'start_time', 
            'end_time', 'is_public', 'organizer'
        ]

class EventDetailSerializer(serializers.ModelSerializer):
    organizer = UserSerializer(read_only=True)
    reviews = ReviewSerializer(many=True, read_only=True)
    rsvps = RsvpSerializer(many=True, read_only=True)

    class Meta:
        model = Event
        fields = [
            'id', 'title', 'description', 'organizer', 'location', 
            'start_time', 'end_time', 'is_public', 'created_at', 
            'updated_at', 'rsvps', 'reviews'
        ]
    
    def validate(self, data):
        start = data.get('start_time', getattr(self.instance, 'start_time', None))
        end = data.get('end_time', getattr(self.instance, 'end_time', None))
        if start and end and start > end:
            raise serializers.ValidationError("Event end time must be after start time.")
        return data