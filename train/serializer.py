from rest_framework import serializers
from .models import Train

class TrainSerializer(serializers.ModelSerializer):
    class Meta:
        model = Train
        fields = [
            "id",
            "train_no",
            "name",
            "source",
            "destination",
            "departure_time",
            "arrival_time",
            "available_seats"
        ]
    # train/serializer.py
    def validate(self, data):
        total = data.get("total_seats")
        available = data.get("available_seats")

        if total is not None and available is not None:
            if available > total:
                raise serializers.ValidationError(
                    "available_seats cannot exceed total_seats"
                )
        return data