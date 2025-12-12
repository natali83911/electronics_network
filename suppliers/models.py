from django.db import models


class Contact(models.Model):
    """Модель контактной информации поставщика"""

    email = models.EmailField(verbose_name="Email", max_length=255)
    country = models.CharField(verbose_name="Страна", max_length=100)
    city = models.CharField(verbose_name="Город", max_length=100)
    street = models.CharField(verbose_name="Улица", max_length=100)
    house_number = models.CharField(verbose_name="Номер дома", max_length=20)

    class Meta:
        verbose_name = "Контакт"
        verbose_name_plural = "Контакты"

    def __str__(self):
        """Возвращает контакты для удобного отображения."""
        return f"{self.country}, {self.city}, {self.street}, {self.house_number}"


class Product(models.Model):
    """Модель товара"""

    name = models.CharField(verbose_name="Название", max_length=255)
    model = models.CharField(verbose_name="Модель", max_length=255)
    release_date = models.DateField(verbose_name="Дата выпуска продукта")

    class Meta:
        verbose_name = "Продукт"
        verbose_name_plural = "Продукты"

    def __str__(self):
        """Возвращает данные по товару для удобного отображения."""
        return f"{self.name}, {self.model}, {self.release_date}"


class Supplier(models.Model):
    """Модель поставщика"""

    # Тип звена в цепи поставок
    TYPE_CHOICE = [
        ("factory", "Завод"),
        ("retail", "Розничная сеть"),
        ("sole_trader", "Индивидуальный предприниматель"),
    ]

    name = models.CharField(verbose_name="Название", max_length=255, unique=True)

    type = models.CharField(
        verbose_name="Тип звена", choices=TYPE_CHOICE, max_length=20, default="factory"
    )

    level = models.PositiveSmallIntegerField(
        verbose_name="Уровень звена", default=0, editable=False
    )

    contact = models.OneToOneField(
        Contact,
        verbose_name="Контактная информация",
        on_delete=models.CASCADE,
        related_name="supplier",
    )

    products = models.ManyToManyField(
        Product, verbose_name="Продукты", related_name="suppliers", blank=True
    )

    supplier = models.ForeignKey(
        "self",
        verbose_name="Поставщик",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="clients",
    )

    debt = models.DecimalField(
        verbose_name="Задолженность перед поставщиком",
        max_digits=15,
        decimal_places=2,
        default=0.00,
    )

    created_at = models.DateTimeField(verbose_name="Дата создания", auto_now_add=True)

    class Meta:
        verbose_name = "Звено сети поставок"
        verbose_name_plural = "Звенья сети поставок"
        ordering = ["name"]

    def __str__(self):
        """Возвращает данные поставщика для удобного отображения."""
        return f"{self.get_type_display()}: {self.name}"

    def save(self, *args, **kwargs):
        """Автоматическое вычисление уровня звена в сети поставок"""
        if self.supplier is None:
            self.level = 0
            self.type = "factory"
        else:
            self.level = self.supplier.level + 1
            if self.level > 2:
                self.level = 2
            if self.type == "factory":
                if self.level == 1:
                    self.type = "retail"
                elif self.level == 2:
                    self.type = "sole_trader"

        super().save(*args, **kwargs)

    @property
    def display_with_level(self):
        """ "Возвращает модель с уровнем звена"""
        return f'{self.get_type_display()} "{self.name}" (Уровень{self.level})'
