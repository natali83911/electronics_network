# Электронная сеть поставщиков
Веб‑приложение для управления сетью поставщиков электроники: заводы, розничные сети и индивидуальные предприниматели.
Проект включает админ‑панель и REST API для работы с поставщиками, контактами и продуктами.

### Стек технологий
* Python 3.12
* Django 6.x
* Django REST Framework
* PostgreSQL
* django-filter
* python-decouple

## Функциональность
### Модели
1. Contact
* email
* страна
* город
* улица
* номер дома

2. Product
* название
* модель
* дата выхода продукта на рынок

3. Supplier (звено сети поставок)
* название
* тип звена: завод / розничная сеть / индивидуальный предприниматель
* уровень в иерархии (0 – завод, 1 – розница, 2 – ИП; считается автоматически от поставщика)
* контактная информация (OneToOne с Contact)
* продукты (ManyToMany с Product)
* поставщик (ForeignKey на Supplier)
* задолженность перед поставщиком (Decimal, с точностью до копеек)
* дата создания (auto_now_add)

Логика модели Supplier:

если поставщик не указан → уровень 0, тип factory (завод);

при наличии поставщика уровень = уровень поставщика + 1, но не выше 2;

тип автоматически подстраивается под уровень:

уровень 1 → retail;

уровень 2 → sole_trader.

### Админ‑панель
Для моделей Contact, Product, Supplier настроена админка.

Для SupplierAdmin реализовано:

отображение:

- название,

- тип звена,

- уровень (в виде «Уровень N»),

- город и страна через связанные контакты,

- поставщик (ссылка на объект в админке),

- задолженность,

- дата создания;

- фильтры:

- по типу звена,

- по уровню,

- по городу (кастомный CityFilter по contact__city);

- поиск по названию поставщика;

- action «Очистить задолженность перед поставщиком»:

- обнуляет поле debt у выбранных объектов.

### API
Реализованы три ModelViewSet:

1. ContactViewSet — CRUD для контактов.

2. ProductViewSet — CRUD для продуктов.

3. SupplierViewSet — CRUD для поставщиков:

Поле debt нельзя обновить через API (логика в SupplierSerializer.update);

Поддерживается фильтрация по стране через query‑параметр country
(производится фильтрация по contact__country__icontains).

Маршруты (через DefaultRouter):

GET /contacts/, POST /contacts/, и т.д.

GET /products/, POST /products/, и т.д.

GET /suppliers/, POST /suppliers/, и т.д.

GET /suppliers/?country=Россия — фильтрация по стране.

### Права доступа
Создан кастомный класс прав IsActiveEmployee:

Доступ к API разрешен только аутентифицированным и активным пользователям (user.is_authenticated and user.is_active);

Класс используется в permission_classes всех ViewSet’ов.

Установка и запуск
1. Клон репозитория
~~~
git clone https://github.com/natali83911/electronics_network
cd electronics_network
~~~

2. Активируйте виртуальное окружение и установите зависимости
~~~
poetry install
poetry shell
~~~

3. Выполните миграции и запустите сервер:
~~~
python manage.py migrate
python manage.py runserver
~~~

4. Настройка окружения
Создайте файл .env рядом с settings.py (или в корне проекта, если так настроено):

~~~
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
POSTGRES_DB=electronics_network
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
~~~
5. Миграции и суперпользователь
~~~
python manage.py migrate
python manage.py createsuperuser
~~~
6. Запуск сервера
~~~
python manage.py runserver
~~~
Приложение будет доступно по адресу:

админка: http://127.0.0.1:8000/admin/

API: http://127.0.0.1:8000/suppliers/

### Как пользоваться
Админ‑панель
Зайдите в /admin/ под суперпользователем.

Создайте несколько объектов Contact и Product.

Создайте Supplier:

завод — без указания поставщика;

розничная сеть — с поставщиком = завод;

ИП — с поставщиком = розничная сеть.

В списке поставщиков:

проверьте фильтр по городу/типу/уровню;

выберите несколько записей с ненулевой задолженностью и примените action
«Очистить задолженность перед поставщиком».

API
Примеры запросов (через curl или Postman):

~~~
# Получить список поставщиков
curl -u user:password http://127.0.0.1:8000/api/suppliers/

# Фильтрация по стране
curl -u user:password "http://127.0.0.1:8000/api/suppliers/?country=Россия"

# Создать поставщика (пример тела зависит от структуры сериализатора)
~~~

### Тесты
Для приложения suppliers написаны unit‑тесты (модели, admin‑action, permissions, serializers, API).

Запуск:

~~~
python manage.py test suppliers
~~~

Тесты проверяют:

корректный расчёт level и type в модели Supplier;

работу admin‑action по очистке долга;

поведение класса прав IsActiveEmployee;

невозможность обновления поля debt через SupplierSerializer;

работу API‑эндпоинта списка и фильтрации по стране.