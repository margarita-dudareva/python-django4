from django.contrib import admin

from blog.models import Category, Comment, Location, Post

TEXT = 'Описание публикации.'


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = (
        'title',          # Заголовок поста
        'text',           # Содержание поста (первые символы)
        'is_published',   # Статус публикации (чекбокс)
        'category',       # Категория поста
        'location',       # Локация
        'created_at',     # Дата создания
        'image',          # Изображение поста

    )
    list_editable = (
        'is_published',   # Можно менять статус публикации
        'category',       # Можно менять категорию
        'location',       # Можно менять локацию

    )
    search_fields = ('title',)  # Поиск по заголовку
    # Фильтры для быстрой навигации
    list_filter = ('category',)  # Фильтр по категориям

    list_display_links = ('title',)
    fieldsets = (
        ('Блок-1', {
            'fields': ('title', 'author', 'is_published',),
            'description': '%s' % TEXT,
        }),
        ('Доп. информация', {
            'classes': ('wide', 'extrapretty'),
            'fields': ('text', 'category', 'location', 'pub_date', 'image',),
        }),
    )


class PostInline(admin.TabularInline):
    model = Post
    extra = 0

# Регистрируем модель Category
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    inlines = (
        PostInline,
    )
    list_display = (
        'title',
        'slug',
        'is_published',
        'description',
        'created_at',
    )
    list_filter = ('title',)

# Регистрируем модель Location
@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    inlines = (
        PostInline,
    )
    list_display = (
        'name',
        'is_published',
    )
    list_filter = ('name',)

# Регистрируем модель Comment
@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = (
        'text',
        'author',
        'is_published',
        'created_at',
    )
    list_filter = ('author',)
    list_editable = ('is_published',) # Можно менять статус публикации комментария
