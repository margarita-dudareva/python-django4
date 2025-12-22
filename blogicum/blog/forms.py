from django import forms

from blog.models import Comment, Post, User


class PostForm(forms.ModelForm):

    class Meta:
        model = Post  # Связываем форму с моделью Post
        
        # Исключаем только поле author - оно заполняется автоматически
        # Все остальные поля модели будут включены в форму
        exclude = ('author',)
        
        # Настраиваем виджеты для полей
        widgets = {
            # Настраиваем поле даты публикации
            # Используем datetime-local для удобного выбора даты и времени
            'pub_date': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M',  
                attrs={'type': 'datetime-local'})
        }



class CommentForm(forms.ModelForm):

    class Meta:
        model = Comment
        fields = ('text',)
        widgets = {
            'text': forms.Textarea(attrs={'cols': 10, 'rows': 10})
        }


class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email',)
