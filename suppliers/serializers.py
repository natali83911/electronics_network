from rest_framework import serializers

from .models import Contact, Product, Supplier


class ContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = Contact
        fields = "__all__"


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = "__all__"


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = "__all__"
        read_only_fields = ["level", "created_at"]

    def update(self, instance, validated_data):
        """запрет обновления debt через api"""
        if "debt" in validated_data:
            validated_data.pop("debt")
        return super().update(instance, validated_data)
