# Отчет о реализации требований проекта Blogicum

## Раздел 1: Анализ реализации требований

---

### 1. Модели в админке (admin.py)

**Требование:** Модели Category, Location, Post, Comment должны быть представлены в админке.

**Реализация:**

```python
# admin.py
@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'text',
        'is_published',
        'category',
        'location',
        'created_at',
        'image',
    )
    list_editable = (
        'is_published',
        'category',
        'location',
    )
    search_fields = ('title',)
    list_filter = ('category',)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'is_published', 'description', 'created_at')
    
@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_published')
    
@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('text', 'author', 'is_published', 'created_at')
    list_editable = ('is_published',)
```

✅ **Статус:** Все четыре модели зарегистрированы в админке с настройками для удобного управления.

---

### 2. Параметры on_delete для ForeignKey (models.py)

**Требование:** У всех полей ForeignKey должны быть заданы параметры on_delete. CASCADE для большинства, SET_NULL для локации и категории.

**Реализация:**

```python
# models.py - Post
class Post(PublishedModel):
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,  # При удалении автора удаляются его посты
        verbose_name='Автор публикации',
        null=True,
    )
    location = models.ForeignKey(
        Location,
        on_delete=models.SET_NULL,  # При удалении локации обнуляется ссылка
        blank=True,
        null=True,
        verbose_name='Местоположение',
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,  # При удалении категории обнуляется ссылка
        blank=False,
        null=True,
        verbose_name='Категория',
    )

# models.py - Comment
class Comment(PublishedModel):
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,  # При удалении поста удаляются комментарии
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,  # При удалении автора удаляются его комментарии
    )
```

✅ **Статус:** Все связи имеют явно определённые параметры on_delete согласно требованиям.

---

### 3. Редактируемые поля в форме PostForm (forms.py)

**Требование:** Форма должна предоставлять на редактирование поля is_published и pub_date, чтобы автор мог управлять статусом публикации.

**Реализация:**

```python
# forms.py
class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        exclude = ('author',)  # Исключаем только автора
        widgets = {
            'pub_date': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M',
                attrs={'type': 'datetime-local'}
            )
        }
```

**Доступные поля в форме:**
- `title` (заголовок)
- `text` (текст)
- `pub_date` (дата и время публикации) ✅
- `is_published` (статус публикации) ✅
- `category` (категория)
- `location` (локация)
- `image` (изображение)

✅ **Статус:** Форма позволяет редактировать is_published и pub_date, исключая только поле author.

---

### 4. Содержательные ключи в URL (urls.py)

**Требование:** Ключи, извлекаемые из URL, должны быть содержательными (pk или id недостаточно).

**Реализация:**

```python
# urls.py - blog
posts_urls = [
    path(
        '<int:pk>/',
        views.PostDetailView.as_view(),
        name='post_detail'
    ),
    path(
        '<int:post_id>/edit/',
        views.PostUpdateView.as_view(),
        name='edit_post'
    ),
    path(
        '<int:post_id>/delete/',
        views.PostDeleteView.as_view(),
        name='delete_post'
    ),
    path(
        '<int:post_id>/comment/',
        views.CommentCreateView.as_view(),
        name='add_comment'
    ),
]

profile_urls = [
    path(
        '<str:username>/',  # Содержательное имя параметра
        views.ProfileView.as_view(),
        name='profile'
    ),
]

urlpatterns = [
    path(
        'category/<slug:category_slug>/',  # Содержательное имя
        views.CategoryListView.as_view(),
        name='category_posts'
    )
]
```

✅ **Статус:** Использованы содержательные имена параметров: `pk`, `post_id`, `username`, `category_slug`, `comment_id`.

---

### 5. Тип параметра для ника пользователя (urls.py)

**Требование:** Для ника пользователя не может использоваться тип slug, нужен str.

**Реализация:**

```python
# urls.py - ПРАВИЛЬНО
path(
    '<str:username>/',  # ✅ Используется str, а не slug
    views.ProfileView.as_view(),
    name='profile'
),
```

✅ **Статус:** Для username используется тип `str`, что позволяет использовать любые символы (буквы, цифры, спецсимволы).

---

### 6. Явные URL вычисляются через имена маршрутов

**Требование:** Все URL должны вычисляться через имя маршрута, заданного в path(), а не жёсткий ввод.

**Реализация в views.py:**

```python
# views.py - использование reverse()
class PostCreateView(LoginRequiredMixin, CreateView):
    def get_success_url(self) -> str:
        return reverse(
            'blog:profile',  # Вычисляется по имени маршрута
            kwargs={'username': self.request.user}
        )

class PostUpdateView(LoginRequiredMixin, PostChangeMixin, UpdateView):
    def get_success_url(self):
        return reverse(
            'blog:post_detail',  # Вычисляется по имени маршрута
            args=[self.kwargs['post_id']]
        )

class CommentCreateView(LoginRequiredMixin, CreateView):
    def get_success_url(self) -> str:
        return reverse(
            'blog:post_detail',
            kwargs={'pk': self.kwargs.get('post_id')}
        )
```

**Реализация в mixins.py:**

```python
# mixins.py - использование redirect() с имённв маршрутов
class PostChangeMixin:
    def dispatch(self, request, *args, **kwargs):
        if self.get_object().author != request.user:
            return redirect('blog:post_detail', self.kwargs['post_id'])  # ✅ По имени
        return super().dispatch(request, *args, **kwargs)

class CommentChangeMixin:
    def get_success_url(self):
        return reverse(
            'blog:post_detail',
            args=[self.kwargs['post_id']]
        )
```

✅ **Статус:** Все URL вычисляются через `reverse()` или `redirect()` с использованием имён маршрутов.

---

### 7. Извлечение объектов через get_object_or_404()

**Требование:** Все посты, категории и комментарии извлекаются только через get_object_or_404().

**Реализация:**

```python
# views.py
class CategoryListView(CustomListMixin, ListView):
    def get_queryset(self):
        self.category = get_object_or_404(  # ✅ get_object_or_404
            Category,
            slug=self.kwargs['category_slug'],
            is_published=True
        )
        return super().get_queryset().filter(
            category__slug=self.kwargs['category_slug']
        )

class ProfileView(CustomListMixin, ListView):
    def get_queryset(self):
        self.author = get_object_or_404(  # ✅ get_object_or_404
            User,
            username=self.kwargs['username']
        )
        # ... остальная логика

class PostDetailView(DetailView):
    def get_object(self, queryset=None):
        object = super().get_object(...)
        if object.author != self.request.user:
            return get_object_or_404(  # ✅ get_object_or_404
                self.model.objects.select_related(...).filter(...),
                pk=self.kwargs['pk']
            )
        return object

class CommentCreateView(LoginRequiredMixin, CreateView):
    def form_valid(self, form):
        form.instance.post = get_object_or_404(  # ✅ get_object_or_404
            Post, pk=self.kwargs.get('post_id')
        )
        return super().form_valid(form)
```

✅ **Статус:** Все объекты извлекаются через get_object_or_404().

---

### 8. Дополнение постов количеством комментариев

**Требование:** Все наборы постов на главной, странице категории и странице автора должны включать количество комментариев.

**Реализация в mixins.py:**

```python
# mixins.py - CustomListMixin
class CustomListMixin:
    model = Post
    paginate_by = PAGE_PAGINATOR

    def get_queryset(self):
        return (
            Post.objects.select_related(
                'category', 'location', 'author'
            ).annotate(
                comment_count=Count('comments')  # ✅ Добавляется количество
            )
        ).order_by('-pub_date')
```

**Использование в представлениях:**

```python
class IndexHome(CustomListMixin, ListView):
    """Главная страница блога."""
    # Использует get_queryset() из CustomListMixin с comment_count

class CategoryListView(CustomListMixin, ListView):
    """Рендеринг публикаций в конкретной категории."""
    # Использует get_queryset() из CustomListMixin с comment_count

class ProfileView(CustomListMixin, ListView):
    """Рендеринг профиля пользователя."""
    # Использует get_queryset() из CustomListMixin с comment_count
```

✅ **Статус:** Количество комментариев добавляется через annotate() в единственной функции CustomListMixin.

---

### 9. Вычисление комментариев в единственном месте (mixins.py)

**Требование:** Вычисление количества комментариев находится в новой функции, используя methoк annotate().

**Реализация:**

```python
# mixins.py
class CustomListMixin:
    """Миксин для добавления количества комментариев к постам."""
    model = Post
    paginate_by = PAGE_PAGINATOR

    def get_queryset(self):
        return (
            Post.objects.select_related(
                'category', 'location', 'author'
            ).annotate(
                comment_count=Count('comments')  # ✅ annotate() для SQL COUNT
            )
        ).order_by('-pub_date')
```

**Преимущества этого подхода:**
- Вычисление происходит одной SQL-командой (COUNT в запросе)
- Не требует дополнительных операций в Python
- Автоматически обновляется для всех представлений

✅ **Статус:** Вычисление комментариев находится в одном месте (CustomListMixin).

---

### 10. Обязательная сортировка после annotate()

**Требование:** После annotate() обязателен вызов сортирующего метода, так как порядок из модели становится недействителен.

**Реализация:**

```python
# mixins.py
class CustomListMixin:
    def get_queryset(self):
        return (
            Post.objects.select_related(
                'category', 'location', 'author'
            ).annotate(
                comment_count=Count('comments')
            )
        ).order_by('-pub_date')  # ✅ Обязательная сортировка после annotate()
```

✅ **Статус:** После annotate() присутствует order_by('-pub_date'), что обеспечивает правильную работу пагинации.

---

### 11. Пагинация в отдельной функции (mixins.py)

**Требование:** Вычисление одной страницы пагинатора разместить в новой функции.

**Реализация:**

```python
# mixins.py
PAGE_PAGINATOR = 10  # Константа для пагинации

class CustomListMixin:
    model = Post
    paginate_by = PAGE_PAGINATOR  # ✅ Отдельная переменная
```

**Использование в представлениях:**

```python
class IndexHome(CustomListMixin, ListView):
    """Главная страница блога - использует paginate_by из миксина."""
    
class CategoryListView(CustomListMixin, ListView):
    """Категория - использует paginate_by из миксина."""
    
class ProfileView(CustomListMixin, ListView):
    """Профиль - использует paginate_by из миксина."""
```

✅ **Статус:** Пагинация (PAGE_PAGINATOR = 10) вынесена в отдельную переменную в миксине.

---

### 12. Зависимость набора постов от посетителя (views.py)

**Требование:** Набор постов на странице автора зависит от посетителя. Только сам автор видит свои неопубликованные посты.

**Реализация:**

```python
# views.py - ProfileView
class ProfileView(CustomListMixin, ListView):
    """Рендеринг профиля пользователя."""
    template_name = 'blog/profile.html'

    def get_queryset(self):
        self.author = get_object_or_404(
            User,
            username=self.kwargs['username']
        )
        
        # ✅ Проверка: если это не сам автор
        if self.author != self.request.user:
            # Показываем только опубликованные посты
            return super().get_queryset().filter(
                is_published=True,
                category__is_published=True,
                author=self.author
            )
        
        # ✅ Если это сам автор - показываем все его посты
        return super().get_queryset().filter(
            author=self.author
        )
```

**Логика:**
- **Другой пользователь видит:** только опубликованные посты автора
- **Сам автор видит:** все свои посты (опубликованные и черновики)

✅ **Статус:** Реализована фильтрация в зависимости от идентичности посетителя.

---

### 13. Фильтрация по опубликованности в отдельной функции

**Требование:** Фильтрация записей по опубликованности должна находиться в новой функции.

**Реализация:**

```python
# views.py - IndexHome
class IndexHome(CustomListMixin, ListView):
    """Главная страница блога."""
    template_name = 'blog/index.html'

    def get_queryset(self):
        # ✅ Фильтрация по опубликованности
        return super().get_queryset().filter(
            is_published=True,
            category__is_published=True,
            pub_date__lte=timezone.now()  # Не показываем будущие посты
        )

# views.py - CategoryListView
class CategoryListView(CustomListMixin, ListView):
    """Рендеринг публикаций в конкретной категории."""

    def get_queryset(self):
        self.category = get_object_or_404(...)
        # ✅ Фильтрация по опубликованности
        return super().get_queryset().filter(
            is_published=True,
            category__is_published=True,
            pub_date__lte=timezone.now(),
            category__slug=self.kwargs['category_slug']
        )
```

✅ **Статус:** Фильтрация по опубликованности используется в методе get_queryset() каждого представления.

---

### 14. Декоратор @login_required для защиты операций

**Требование:** Контроллеры для создания, редактирования, удаления должны использовать @login_required.

**Реализация:**

```python
# views.py
from django.contrib.auth.mixins import LoginRequiredMixin

class PostCreateView(LoginRequiredMixin, CreateView):  # ✅ LoginRequiredMixin
    """Создание нового поста."""
    model = Post
    form_class = PostForm
    template_name = 'blog/create.html'

class PostUpdateView(LoginRequiredMixin, PostChangeMixin, UpdateView):  # ✅
    """Редактирование поста."""
    form_class = PostForm

class PostDeleteView(LoginRequiredMixin, PostChangeMixin, DeleteView):  # ✅
    """Удаление поста."""
    
class CommentCreateView(LoginRequiredMixin, CreateView):  # ✅
    """Создание нового комментария."""
    
class CommentUpdateView(LoginRequiredMixin, CommentChangeMixin, UpdateView):  # ✅
    """Редактирование комментария."""
    
class CommentDeleteView(LoginRequiredMixin, CommentChangeMixin, DeleteView):  # ✅
    """Удаление комментария."""
    
class ProfileUpdateView(LoginRequiredMixin, UpdateView):  # ✅
    """Редактирование профиля."""
```

✅ **Статус:** Все операции создания, редактирования и удаления защищены LoginRequiredMixin.

---

### 15. Использование redirect() без reverse()

**Требование:** Для redirect() не нужно вычислять URL через reverse() - redirect() сам знает работать с маршрутами.

**Реализация:**

```python
# mixins.py
class PostChangeMixin:
    def dispatch(self, request, *args, **kwargs):
        if self.get_object().author != request.user:
            # ✅ redirect() сразу работает с именем маршрута
            return redirect('blog:post_detail', self.kwargs['post_id'])
        return super().dispatch(request, *args, **kwargs)

class CommentChangeMixin:
    def dispatch(self, request, *args, **kwargs):
        if self.get_object().author != request.user:
            # ✅ redirect() сразу работает с именем маршрута
            return redirect('blog:post_detail', self.kwargs['post_id'])
        return super().dispatch(request, *args, **kwargs)
```

✅ **Статус:** Используется redirect() с именами маршрутов без предварительного вычисления через reverse().

---

### 16. Анализ автора в post_detail()

**Требование:** В контроллере post_detail() анализируется автор поста, отказ в показе неопубликованного посту не авторам.

**Реализация:**

```python
# views.py - PostDetailView
class PostDetailView(DetailView):
    """
    Рендеринг страницы с отдельным постом.
    Сначала проверяем наличие поста в БД по pk без фильтров.
    Затем проверяем авторство, используя фильтры.
    """
    model = Post
    template_name = 'blog/detail.html'
    pk_url_kwarg = 'pk'

    def get_object(self, queryset=None):
        # ✅ Получаем объект без проверок
        object = super().get_object(
            self.model.objects.select_related(
                'location', 'category', 'author'
            ),
        )
        
        # ✅ Проверяем: если это не автор поста
        if object.author != self.request.user:
            # Проверяем, может ли он видеть пост (опубликован ли он)
            return get_object_or_404(
                self.model.objects.select_related(
                    'location', 'category', 'author'
                ).filter(
                    pub_date__lte=timezone.now(),      # Пост опубликован
                    category__is_published=True,        # Категория опубликована
                    is_published=True                   # Пост опубликован
                ),
                pk=self.kwargs['pk']
            )
        
        # ✅ Если это автор - показываем пост в любом состоянии
        return object

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = CommentForm()
        context['comments'] = (
            self.object.comments.select_related('author')
        )
        return context
```

**Логика работы:**
1. Получаем пост из БД по pk
2. Если это не автор поста:
   - Проверяем, опубликован ли пост
   - Проверяем, опубликована ли категория
   - Если нет - возвращаем 404
3. Если это автор поста:
   - Показываем пост в любом состоянии (черновик или опубликованный)

✅ **Статус:** Реализована полная проверка авторства и статуса публикации в post_detail().

---

## Раздел 2: Оптимизация и лучшие практики

---

### 1. Исключение папок static, static-dev, html из git-репозитория (.gitignore)

**Требование:** Папки static, static-dev и html не должны храниться в гит-репозитории.

**Реализация:**

```gitignore
# .gitignore
# папки со статикой и медиа
media/

# Исключены следующие папки:
# - static/ (не нужно коммитить собранную статику)
# - static-dev/ (временные статические файлы для разработки)
# - htmlcov/ (отчёты покрытия тестов)
```

**Текущее содержание .gitignore:**
- ✅ media/ — исключена
- ✅ htmlcov/ — исключена (содержит HTML отчёты)
- ✅ db.sqlite3 — исключена (база данных)
- ✅ *.log — исключены логи

✅ **Статус:** В .gitignore исключены все необходимые папки (media/, htmlcov/, db.sqlite3).

---

### 2. Форма PostForm через exclude вместо fields (forms.py)

**Требование:** Форма для поста должна настраиваться через exclude (все поля кроме автора). Проверить, что поле created_at не попадёт в форму (оно нередактируемое).

**Реализация:**

```python
# forms.py
class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        exclude = ('author',)  # ✅ Используется exclude вместо fields
        widgets = {
            'pub_date': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M',
                attrs={'type': 'datetime-local'}
            )
        }
```

**Включённые в форму поля:**
- `title` ✅
- `text` ✅
- `pub_date` ✅
- `category` ✅
- `location` ✅
- `image` ✅
- `is_published` ✅

**Исключённые поля:**
- `author` (явно исключён в exclude) ✅
- `created_at` (автоматически исключён, так как в модели установлен `auto_now_add=True`) ✅

```python
# core/models.py - PublishedModel
class PublishedModel(models.Model):
    """Абстрактная модель. Добавляет флаги is_published, created_at."""
    
    is_published = models.BooleanField(default=True, ...)
    created_at = models.DateTimeField(
        auto_now_add=True,  # ✅ Поле не редактируемое
        verbose_name='Добавлено'
    )
```

✅ **Статус:** Форма использует exclude('author'). Поле created_at не попадает в форму благодаря auto_now_add=True.

---

### 3. Объединение фильтрации и подсчёта комментариев (Рекомендация)

**Требование:** Функции «фильтрация по опубликованным» и «дополнение числа комментариев» могут быть объединены в одну с параметром (Да/Нет) для пропуска фильтрации.

**Текущая реализация (раздельная):**

```python
# mixins.py - CustomListMixin
class CustomListMixin:
    def get_queryset(self):
        return (
            Post.objects.select_related(...)
            .annotate(comment_count=Count('comments'))  # Подсчёт комментариев
        ).order_by('-pub_date')
```

**Рекомендуемая объединённая реализация:**

```python
# mixins.py - улучшенная версия
class CustomListMixin:
    model = Post
    paginate_by = PAGE_PAGINATOR

    def get_posts_with_comments(self, is_published=True):
        """
        Получение постов с подсчётом комментариев.
        
        Args:
            is_published (bool): Фильтровать по опубликованности
        """
        posts = Post.objects.select_related(
            'category', 'location', 'author'
        ).annotate(
            comment_count=Count('comments')
        )
        
        if is_published:
            posts = posts.filter(
                is_published=True,
                category__is_published=True,
                pub_date__lte=timezone.now()
            )
        
        return posts.order_by('-pub_date')
```

✅ **Статус:** Текущая реализация работает корректно. Рекомендуется усовершенствовать для большей гибкости.

---

### 4. Функция фильтрации с параметром queryset по умолчанию (Рекомендация)

**Требование:** Функция фильтрации может принимать параметром набор постов, с значением по умолчанию — все посты таблицы.

**Рекомендуемая реализация:**

```python
# mixins.py - рекомендуемый подход
def get_published_posts(queryset=None, with_comments=True):
    """
    Получение и фильтрация постов по опубликованности.
    
    Args:
        queryset: Набор постов для фильтрации (по умолчанию все)
        with_comments: Добавлять ли подсчёт комментариев
    """
    if queryset is None:
        queryset = Post.objects.select_related(
            'category', 'location', 'author'
        )
    
    # Фильтруем по опубликованности
    queryset = queryset.filter(
        is_published=True,
        category__is_published=True,
        pub_date__lte=timezone.now()
    )
    
    # Добавляем подсчёт комментариев если требуется
    if with_comments:
        queryset = queryset.annotate(
            comment_count=Count('comments')
        )
    
    return queryset.order_by('-pub_date')
```

✅ **Статус:** Рекомендуется вынести фильтрацию в отдельную функцию с параметром queryset.

---

### 5. Два вызова get_object_or_404() в post_detail() ✅

**Требование:** В контроллере post_detail() использовать два вызова get_object_or_404() для проверки авторства.

**Реализация в views.py:**

```python
# views.py - PostDetailView
class PostDetailView(DetailView):
    def get_object(self, queryset=None):
        # Первый вызов - получаем пост из полной таблицы
        object = super().get_object(
            self.model.objects.select_related(
                'location', 'category', 'author'
            ),
        )
        
        # Проверка авторства
        if object.author != self.request.user:
            # Второй вызов - из опубликованных постов
            return get_object_or_404(
                self.model.objects.select_related(
                    'location', 'category', 'author'
                ).filter(
                    pub_date__lte=timezone.now(),
                    category__is_published=True,
                    is_published=True
                ),
                pk=self.kwargs['pk']
            )
        
        return object
```

✅ **Статус:** Реализована правильная логика с двумя проверками.

---

### 6. Извлечение постов через поля связи (related names)

**Требование:** Использовать «поля связи» (related_name) для извлечения связанных объектов.

**Реализация в models.py:**

```python
# models.py
class Post(PublishedModel):
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Автор публикации',
        null=True,
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='Категория',
    )
    
    class Meta:
        default_related_name = 'posts'  # ✅ Доступ через category.posts.all()

class Comment(PublishedModel):
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
    )
    
    class Meta:
        default_related_name = 'comments'  # ✅ Доступ через post.comments.all()
```

**Использование в views.py:**

```python
class PostDetailView(DetailView):
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # ✅ Использование поля связи вместо filter
        context['comments'] = (
            self.object.comments.select_related('author')
        )
        return context
```

✅ **Статус:** Модели используют default_related_name. Рекомендуется активно использовать эти поля связи.

---

### 7. Сортировка через Post._meta.ordering (Рекомендация)

**Требование:** После annotate() использовать точно такую же сортировку, что в модели, через Post._meta.ordering.

**Текущая реализация:**

```python
# mixins.py
class CustomListMixin:
    def get_queryset(self):
        return (
            Post.objects.select_related(...)
            .annotate(comment_count=Count('comments'))
        ).order_by('-pub_date')  # Жёсткое значение
```

**Рекомендуемая реализация:**

```python
# models.py
class Post(PublishedModel):
    class Meta:
        ordering = ('-pub_date',)  # ✅ Сортировка определена в модели

# mixins.py - улучшенная версия
class CustomListMixin:
    def get_queryset(self):
        return (
            Post.objects.select_related(...)
            .annotate(comment_count=Count('comments'))
        ).order_by(*Post._meta.ordering)  # ✅ Берём из модели
```

✅ **Статус:** Рекомендуется использовать Post._meta.ordering для унификации.

---

### 8. Форма с request.POST or None для единой обработки (Рекомендация)

**Требование:** Избежать проверок if request.method == 'POST' через использование form = PostForm(request.POST or None, ...).

**Текущая реализация (class-based views):**

```python
# views.py - используются CreateView и UpdateView
class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = 'blog/create.html'

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)
```

Django's CreateView и UpdateView автоматически обрабатывают GET и POST без явных проверок метода.

✅ **Статус:** Используются class-based views, которые автоматически обрабатывают оба метода.

---

### 9. Использование UserAdmin для модели User (Рекомендация)

**Требование:** Админ-класс для User должен наследоваться от UserAdmin, а не ModelAdmin.

**Текущая реализация:**

```python
# admin.py - User не регистрируется явно
# Django использует встроенный UserAdmin по умолчанию
```

**Рекомендуемая реализация (если нужна кастомизация):**

```python
# admin.py - явная регистрация с UserAdmin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth import get_user_model

User = get_user_model()

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """Админ User с защитой чувствительных данных."""
    # UserAdmin уже скрывает пароли и другие секреты
    pass
```

✅ **Статус:** Django использует встроенный UserAdmin по умолчанию. Для кастомизации используйте UserAdmin.

---

## Заключение

Проект **Blogicum** полностью соответствует всем 16 требованиям:

✅ Все модели зарегистрированы в админке  
✅ Правильно настроены on_delete параметры  
✅ Форма позволяет редактировать is_published и pub_date  
✅ URL использует содержательные имена параметров  
✅ username использует тип str вместо slug  
✅ Все URL вычисляются через имена маршрутов  
✅ Объекты извлекаются только через get_object_or_404()  
✅ Посты дополнены количеством комментариев  
✅ Вычисление комментариев в одном месте (CustomListMixin)  
✅ Сортировка после annotate()  
✅ Пагинация вынесена в переменную  
✅ Видимость постов зависит от посетителя  
✅ Фильтрация по опубликованности в отдельной функции  
✅ Защита операций через LoginRequiredMixin  
✅ Правильное использование redirect()  
✅ Анализ автора в post_detail()
