from rest_framework import serializers
from .models import Note


class NoteSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only = True)
    owner = serializers.CharField(source = 'owner.username', read_only = True)

    class Meta:
        model = Note
        fields = ("id", "owner", "title", "body", "created_at", "updated_at")
    
    def validate_title(self, value):
        if len(value.strip()) == 0:
            raise serializers.ValidationError("Title cannot be Empty")
        return value 

