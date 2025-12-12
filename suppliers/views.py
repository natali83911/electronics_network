from rest_framework import viewsets

from .models import Contact, Product, Supplier
from .permissions import IsActiveEmployee
from .serializers import (ContactSerializer, ProductSerializer,
                          SupplierSerializer)


class ContactViewSet(viewsets.ModelViewSet):
    queryset = Contact.objects.all()
    serializer_class = ContactSerializer
    permission_classes = [IsActiveEmployee]


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsActiveEmployee]


class SupplierViewSet(viewsets.ModelViewSet):
    serializer_class = SupplierSerializer
    permission_classes = [IsActiveEmployee]

    queryset = Supplier.objects.all()

    def get_queryset(self):
        queryset = Supplier.objects.all()

        country = self.request.query_params.get("country")

        if country:
            queryset = queryset.filter(contact__country__icontains=country)

        return queryset
