from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from unfold.admin import ModelAdmin
from unfold.forms import AdminPasswordChangeForm, UserChangeForm, UserCreationForm
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin, ModelAdmin):
    """
    Admin panel for user management (Unfold-styled).
    The admin creates all users and assigns their role:
    admin / teacher / student. Students must also be assigned
    to a Classroom (Shu3ba) so they only see matching-level lessons.
    """

    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm

    list_display  = ('username', 'full_name_display', 'email', 'role_badge', 'classroom_display', 'is_active', 'date_joined')
    list_filter   = ('role', 'classroom', 'is_active')
    search_fields = ('username', 'first_name', 'last_name', 'email')
    ordering      = ('-date_joined',)

    list_editable = ('is_active',)
    list_filter_submit = True

    fieldsets = (
        (None, {
            'fields': ('username', 'password'),
        }),
        ('Informations personnelles', {
            'fields': ('first_name', 'last_name', 'email', 'bio'),
        }),
        ('Rôle & Classe', {
            'fields': ('role', 'classroom'),
            'classes': ('tab',),
            'description': 'Le champ "Classe" ne concerne que les étudiants : il détermine quels cours leur sont visibles.',
        }),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
            'classes': ('tab',),
        }),
        ('Dates importantes', {
            'fields': ('last_login', 'date_joined'),
            'classes': ('tab',),
        }),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'username', 'first_name', 'last_name', 'email',
                'password1', 'password2',
                'role', 'classroom', 'is_active',
            ),
        }),
    )

    @admin.display(description='Rôle')
    def role_badge(self, obj):
        colors = {
            'admin':   ('#fdeaea', '#c0392b'),
            'teacher': ('#ede8f8', '#7c5cbf'),
            'student': ('#e6f6ee', '#2a9d6f'),
        }
        bg, color = colors.get(obj.role, ('#eee', '#555'))
        return format_html(
            '<span style="background:{};color:{};padding:3px 10px;border-radius:999px;'
            'font-size:12px;font-weight:600;">{}</span>',
            bg, color, obj.get_role_display(),
        )

    @admin.display(description='Classe')
    def classroom_display(self, obj):
        if obj.classroom:
            return format_html(
                '<span style="background:#e8f0fa;color:#3a6abf;padding:3px 10px;'
                'border-radius:999px;font-size:12px;font-weight:600;">{}</span>',
                obj.classroom,
            )
        return '—'

    @admin.display(description='Nom complet')
    def full_name_display(self, obj):
        return obj.get_full_name() or '—'

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == 'classroom':
            from courses.models import Classroom
            kwargs['queryset'] = Classroom.objects.all().order_by('level', 'name')
        return super().formfield_for_foreignkey(db_field, request, **kwargs)
