from django.urls import include, path

from blog import views

app_name = 'blog'


posts_urls = [
    path(
        '<int:pk>/',  # Используем pk для идентификации поста
        views.PostDetailView.as_view(),
        name='post_detail'  # Имя маршрута для reverse()
    ),

    path(
        'create/',
        views.PostCreateView.as_view(),
        name='create_post'
    ),

    path(
        '<int:post_id>/edit/',  # Содержательное имя post_id
        views.PostUpdateView.as_view(),
        name='edit_post'
    ),

    path(
        '<int:post_id>/delete/', # Содержательное имя post_id
        views.PostDeleteView.as_view(),
        name='delete_post'
    ),

    path(
        '<int:post_id>/comment/', # Содержательное имя post_id
        views.CommentCreateView.as_view(),
        name='add_comment'
    ),

    path(
        '<int:post_id>/edit_comment/<int:comment_id>/',
        views.CommentUpdateView.as_view(),
        name='edit_comment'
    ),
    path(
        '<int:post_id>/delete_comment/<int:comment_id>/',
        views.CommentDeleteView.as_view(),
        name='delete_comment',
    ),
]

profile_urls = [
    path(
        'edit/',
        views.ProfileUpdateView.as_view(),
        name='edit_profile'
    ),

        # Страница профиля пользователя
    path(
        '<str:username>/', #используем str, а не slug
        views.ProfileView.as_view(),
        name='profile' # Имя маршрута
    ),
]

urlpatterns = [
    path(
        '',
        views.IndexHome.as_view(),
        name='index'
    ),
    path('posts/', include(posts_urls)),  # Подключаем URL постов
    path('profile/', include(profile_urls)),  # Подключаем URL профилей
    path(
        'category/<slug:category_slug>/', # Содержательное имя category_slug
        views.CategoryListView.as_view(),
        name='category_posts' # Имя маршрута
    )
]
