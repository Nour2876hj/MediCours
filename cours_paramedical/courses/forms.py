from django import forms
from .models import Lesson, Announcement, Classroom, Subject


class LessonForm(forms.ModelForm):
    classrooms = forms.ModelMultipleChoiceField(
        queryset=Classroom.objects.all().order_by('level', 'name'),
        widget=forms.CheckboxSelectMultiple(),
        required=False,
        label='Classes ciblées',
        help_text='Cochez les classes qui pourront voir ce cours.',
    )

    class Meta:
        model  = Lesson
        fields = [
            'title', 'subject', 'classrooms',
            'description', 'content',
            'cover_image', 'file', 'is_published',
        ]
        widgets = {
            'title':        forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Titre du cours'}),
            'subject':      forms.Select(attrs={'class': 'form-select'}),
            'description':  forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'content':      forms.Textarea(attrs={'class': 'form-control', 'rows': 10}),
            'cover_image':  forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'file':         forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'is_published': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'title':        'Titre',
            'subject':      'Matière',
            'description':  'Description courte',
            'content':      'Contenu complet',
            'cover_image':  'Image de couverture',
            'file':         'Fichier (PDF / DOCX)',
            'is_published': 'Publier maintenant',
        }


class AnnouncementForm(forms.ModelForm):
    classrooms = forms.ModelMultipleChoiceField(
        queryset=Classroom.objects.all().order_by('level', 'name'),
        widget=forms.CheckboxSelectMultiple(),
        required=False,
        label='Classes ciblées (optionnel)',
        help_text='Laisser vide pour une annonce visible par tous.',
    )

    class Meta:
        model  = Announcement
        fields = ['title', 'content', 'priority', 'classrooms', 'is_published']
        widgets = {
            'title':        forms.TextInput(attrs={'class': 'form-control', 'placeholder': "Titre de l'annonce"}),
            'content':      forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'priority':     forms.Select(attrs={'class': 'form-select'}),
            'is_published': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'title':        'Titre',
            'content':      'Contenu',
            'priority':     'Priorité',
            'is_published': 'Publier maintenant',
        }


class CommentForm(forms.Form):
    content = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 2,
            'placeholder': 'Écrire un commentaire…',
        }),
        label='',
        max_length=1000,
    )
