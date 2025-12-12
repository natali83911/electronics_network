from django.contrib.admin.sites import AdminSite
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.test import RequestFactory, TestCase
from django.urls import reverse
from rest_framework.test import APIClient, APITestCase

from .admin import SupplierAdmin
from .models import Contact, Product, Supplier
from .permissions import IsActiveEmployee
from .serializers import (ContactSerializer, ProductSerializer,
                          SupplierSerializer)

User = get_user_model()


class BaseDataMixin:
    def create_base_objects(self):
        self.contact_factory = Contact.objects.create(
            email="factory@test.ru",
            country="Россия",
            city="Санкт-Петербург",
            street="Промышленная",
            house_number="1",
        )
        self.contact_retail = Contact.objects.create(
            email="retail@test.ru",
            country="Россия",
            city="Москва",
            street="Ленинградский проспект",
            house_number="25",
        )
        self.product_tv = Product.objects.create(
            name="Телевизор LG OLED55C2",
            model="OLED55C26",
            release_date="2022-03-15",
        )
        self.product_phone = Product.objects.create(
            name="Смартфон Samsung Galaxy S23",
            model="SM-S911B",
            release_date="2023-02-01",
        )

        self.factory = Supplier.objects.create(
            name='Завод "ElectroFactory"',
            contact=self.contact_factory,
            debt=0,
        )
        self.factory.products.add(self.product_tv, self.product_phone)

        self.retail = Supplier.objects.create(
            name='Розничная сеть "ТехноМаркет"',
            contact=self.contact_retail,
            supplier=self.factory,
            debt=500000,
        )
        self.retail.products.add(self.product_tv)


# Тесты моделей


class SupplierModelTests(BaseDataMixin, TestCase):
    def setUp(self):
        self.create_base_objects()

    def test_factory_level_and_type(self):
        self.assertEqual(self.factory.level, 0)
        self.assertEqual(self.factory.type, "factory")

    def test_retail_level_and_type_auto_set(self):
        self.retail.refresh_from_db()
        self.assertEqual(self.retail.level, 1)
        self.assertEqual(self.retail.type, "retail")

    def test_max_level_is_2(self):
        contact_ip = Contact.objects.create(
            email="ip@test.ru",
            country="Россия",
            city="Казань",
            street="Центральная",
            house_number="10",
        )
        ip1 = Supplier.objects.create(
            name='ИП "Иванов И.И."',
            contact=contact_ip,
            supplier=self.retail,
            debt=100000,
        )
        self.assertEqual(ip1.level, 2)
        self.assertEqual(ip1.type, "sole_trader")

        contact_deep = Contact.objects.create(
            email="deep@test.ru",
            country="Россия",
            city="Казань",
            street="Центральная",
            house_number="11",
        )
        deep = Supplier.objects.create(
            name="Глубокое звено",
            contact=contact_deep,
            supplier=ip1,
            debt=1,
        )
        # уровень принудительно обрезан до 2
        self.assertEqual(deep.level, 2)
        self.assertEqual(deep.type, "sole_trader")

    def test_str_representation(self):
        self.assertIn("Завод", str(self.factory))
        self.assertIn("ТехноМаркет", str(self.retail))


# Тест admin action clear_debt


class SupplierAdminActionTests(BaseDataMixin, TestCase):
    def setUp(self):
        self.create_base_objects()
        self.site = AdminSite()
        self.admin = SupplierAdmin(Supplier, self.site)
        self.factory_request = RequestFactory()
        self.user = User.objects.create_superuser(
            username="admin", email="admin@test.ru", password="pass"
        )

    def test_clear_debt_action(self):
        url = reverse("admin:suppliers_supplier_changelist")
        request = self.factory_request.post(url, {})
        request.user = self.user

        from django.contrib.messages.storage.fallback import FallbackStorage

        setattr(request, "session", {})
        messages = FallbackStorage(request)
        setattr(request, "_messages", messages)

        qs = Supplier.objects.filter(id__in=[self.retail.id])
        self.assertEqual(self.retail.debt, 500000)

        self.admin.clear_debt(request, qs)

        self.retail.refresh_from_db()
        self.assertEqual(self.retail.debt, 0)


# Тесты permissions IsActiveEmployee


class IsActiveEmployeeTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.permission = IsActiveEmployee()
        self.active_user = User.objects.create_user(
            username="active", password="pass", is_active=True
        )
        self.inactive_user = User.objects.create_user(
            username="inactive", password="pass", is_active=False
        )

    def test_anonymous_denied(self):
        request = self.factory.get("suppliers/")
        request.user = AnonymousUser()
        self.assertFalse(self.permission.has_permission(request, None))

    def test_inactive_user_denied(self):
        request = self.factory.get("/api/suppliers/")
        request.user = self.inactive_user
        self.assertFalse(self.permission.has_permission(request, None))

    def test_active_user_allowed(self):
        request = self.factory.get("/api/suppliers/")
        request.user = self.active_user
        self.assertTrue(self.permission.has_permission(request, None))


# Тесты сериализаторов


class SupplierSerializerTests(BaseDataMixin, TestCase):
    def setUp(self):
        self.create_base_objects()

    def test_contact_serializer(self):
        serializer = ContactSerializer(instance=self.contact_factory)
        self.assertEqual(serializer.data["city"], "Санкт-Петербург")

    def test_product_serializer(self):
        serializer = ProductSerializer(instance=self.product_tv)
        self.assertEqual(serializer.data["name"], "Телевизор LG OLED55C2")

    def test_supplier_serializer_read_only_fields(self):
        serializer = SupplierSerializer(instance=self.retail)
        self.assertIn("created_at", serializer.data)
        self.assertIn("level", serializer.data)

    def test_supplier_serializer_cannot_update_debt(self):
        data = {
            "name": self.retail.name,
            "type": self.retail.type,
            "contact": self.retail.contact_id,
            "supplier": self.retail.supplier_id,
            "debt": 0,  # пытаемся изменить
        }
        serializer = SupplierSerializer(instance=self.retail, data=data, partial=True)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        supplier = serializer.save()
        # долг должен остаться прежним (500000)
        self.assertEqual(supplier.debt, self.retail.debt)


# Пример интеграционного теста API


class SupplierAPITests(BaseDataMixin, APITestCase):
    def setUp(self):
        self.create_base_objects()
        self.user = User.objects.create_user(
            username="apiuser", password="pass", is_active=True
        )
        self.client = APIClient()
        self.client.login(username="apiuser", password="pass")

    def test_list_suppliers(self):
        url = "/suppliers/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertGreaterEqual(len(response.data), 2)

    def test_filter_by_country(self):
        url = "/suppliers/?country=Россия"
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
