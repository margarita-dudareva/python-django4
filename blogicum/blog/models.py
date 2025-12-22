from django.contrib.auth import get_user_model
from django.db import models

from core.models import PublishedModel

User = get_user_model()
SYMBOL_CONSTRAINT = 30
LIMIT_FOR_COMMENT_TITLE = 20


class Location(PublishedModel):
    name = models.CharField(
        max_length=256,
        verbose_name='Название места'
    )

    class Meta:
        verbose_name = 'местоположение'
        verbose_name_plural = 'Местоположения'

    def __str__(self):
        return self.name[:SYMBOL_CONSTRAINT]


class Category(PublishedModel):
    title = models.CharField(
        max_length=256,
        verbose_name='Заголовок',
    )
    description = models.TextField('Описание')
    slug = models.SlugField(
        unique=True,
        verbose_name='Идентификатор',
        help_text=(
            'Идентификатор страницы для URL; '
            'разрешены символы латиницы, цифры, дефис и подчёркивание.'
        )
    )

    class Meta:
        verbose_name = 'категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        return self.title[:SYMBOL_CONSTRAINT]


class Post(PublishedModel):
    title = models.CharField(
        max_length=256,
        verbose_name='Заголовок',
    )
    text = models.TextField('Текст')
    pub_date = models.DateTimeField(
        'Дата и время публикации',
        help_text=(
            'Если установить дату и время в будущем — можно делать '
            'отложенные публикации.'
        )
    )

    # Связь с моделью User (автор поста)
    # При удалении автора все его посты также удаляются
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE, # CASCADE: каскадное удаление
        verbose_name='Автор публикации',
        null=True, # Разрешаем null для случаев, когда автор удалён
    )

    # Связь с моделью Location (место публикации)
    # При удалении локации поле обнуляется, пост сохраняется
    location = models.ForeignKey(
        Location,
        on_delete=models.SET_NULL, # SET_NULL: устанавливает NULL
        blank=True, # Поле может быть пустым в формах
        null=True, # Разрешаем NULL в базе данных
        verbose_name='Местоположение',
    )

    # Связь с моделью Category (категория поста)
    # При удалении категории поле обнуляется
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL, # SET_NULL: устанавливает NULL
        blank=False, # В форме обязательно для заполнения
        null=True, # Но в БД может быть NULL
        verbose_name='Категория',
    )
    image = models.ImageField(
        'Изображение',
        upload_to='post_images',
        blank=True,
    )

    class Meta:
        verbose_name = 'публикация'
        verbose_name_plural = 'Публикации'
        ordering = ('-pub_date',)
        default_related_name = 'posts'

    def __str__(self):
        return self.title[:SYMBOL_CONSTRAINT]


class Comment(PublishedModel):
    # Связь с моделью Post (комментируемый пост)
    # При удалении поста все комментарии к нему удаляются
    text = models.TextField('Комментарий')
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE, # CASCADE: каскадное удаление
    )
    # Связь с моделью User (автор комментария)
    # При удалении пользователя все его комментарии удаляются
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
    )

    class Meta:
        ordering = ('created_at',)
        verbose_name = 'комментарий'
        verbose_name_plural = 'Комментарии'
        default_related_name = 'comments'

    def __str__(self):
        return (f'Пост {self.pk}, комментарий от пользователя {self.author}, '
                f'текст: {self.text[:LIMIT_FOR_COMMENT_TITLE]}')
