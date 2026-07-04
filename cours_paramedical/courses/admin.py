from django.contrib import admin
from django.utils.html import format_html
from unfold.admin import ModelAdmin
from unfold.contrib.filters.admin import (
    ChoicesDropdownFilter,
    RelatedDropdownFilter,
    BooleanRadioFilter,
)
from .models import Subject, Classroom, Lesson, Announcement, LessonComment, AnnouncementComment, ChatMessage


def _is_admin(user):
    return user.is_superuser or getattr(user, 'role', None) == 'admin'


def _is_teacher(user):
    return getattr(user, 'role', None) == 'teacher'


# ─── SUBJECT (MATIÈRE) ─────────────────────────────────────────────────────────

@admin.register(Subject)
class SubjectAdmin(ModelAdmin):
    list_display      = ('icon', 'name', 'classrooms_display', 'lesson_count', 'created_at')
    search_fields     = ('name',)
    list_filter_submit = True
    filter_horizontal = ('classrooms',)

    fieldsets = (
        ('Matière', {
            'fields': ('name', 'icon', 'description'),
        }),
        ('Classes concernées', {
            'fields': ('classrooms',),
            'description': 'Cochez les classes qui étudient cette matière.',
        }),
    )

    @admin.display(description='Cours')
    def lesson_count(self, obj):
        count = obj.lessons.count()
        return format_html(
            '<span style="background:#ede8f8;color:#7c5cbf;padding:3px 10px;'
            'border-radius:999px;font-size:12px;font-weight:600;">{} cours</span>', count,
        )

    @admin.display(description='Classes')
    def classrooms_display(self, obj):
        names = obj.classrooms.values_list('name', flat=True)[:3]
        if not names:
            return '—'
        result = ', '.join(names)
        if obj.classrooms.count() > 3:
            result += '…'
        return result

    def has_module_permission(self, request):
        return _is_admin(request.user)
    has_add_permission = has_change_permission = has_delete_permission = (
        lambda self, request, obj=None: _is_admin(request.user)
    )


# ─── CLASSROOM ─────────────────────────────────────────────────────────────────

@admin.register(Classroom)
class ClassroomAdmin(ModelAdmin):
    list_display  = ('name', 'level_badge', 'student_count_display', 'created_at')
    list_filter   = (('level', ChoicesDropdownFilter),)
    list_filter_submit = True
    search_fields = ('name',)

    @admin.display(description='Niveau')
    def level_badge(self, obj):
        return format_html(
            '<span style="background:#e8f0fa;color:#3a6abf;padding:3px 10px;'
            'border-radius:999px;font-size:12px;font-weight:600;">{}</span>',
            obj.get_level_display(),
        )

    @admin.display(description='Étudiants')
    def student_count_display(self, obj):
        return format_html(
            '<span style="background:#e6f6ee;color:#2a9d6f;padding:3px 10px;'
            'border-radius:999px;font-size:12px;font-weight:600;">{} étudiant(s)</span>',
            obj.student_count,
        )

    def has_module_permission(self, request):
        return _is_admin(request.user)
    has_add_permission = has_change_permission = has_delete_permission = (
        lambda self, request, obj=None: _is_admin(request.user)
    )


# ─── LESSON ────────────────────────────────────────────────────────────────────

class LessonCommentInline(admin.TabularInline):
    model  = LessonComment
    extra  = 0
    fields = ('author', 'content', 'created_at')
    readonly_fields = ('created_at',)


@admin.register(Lesson)
class LessonAdmin(ModelAdmin):
    list_display   = ('title', 'subject', 'teacher', 'classrooms_display', 'status_badge', 'created_at', 'cover_preview')
    list_filter    = (
        ('is_published', BooleanRadioFilter),
        ('subject', RelatedDropdownFilter),
        ('teacher', RelatedDropdownFilter),
        ('classrooms', RelatedDropdownFilter),
    )
    list_filter_submit = True
    search_fields  = ('title', 'description', 'teacher__username')
    date_hierarchy = 'created_at'
    ordering       = ('-created_at',)
    compressed_fields = True
    filter_horizontal = ('classrooms',)
    inlines        = [LessonCommentInline]

    fieldsets = (
        ('Informations générales', {
            'fields': ('title', 'subject', 'teacher', 'is_published'),
            'classes': ('tab',),
        }),
        ('Classes ciblées', {
            'fields': ('classrooms',),
            'classes': ('tab',),
            'description': 'Choisissez les classes qui pourront voir ce cours.',
        }),
        ('Contenu', {
            'fields': ('description', 'content'),
            'classes': ('tab',),
        }),
        ('Médias', {
            'fields': ('cover_image', 'file'),
            'classes': ('tab',),
        }),
    )

    @admin.display(description='Classes')
    def classrooms_display(self, obj):
        names = obj.classrooms.values_list('name', flat=True)[:3]
        if not names:
            return '—'
        result = ', '.join(names)
        if obj.classrooms.count() > 3:
            result += '…'
        return result

    @admin.display(description='Aperçu')
    def cover_preview(self, obj):
        if obj.cover_image:
            return format_html(
                '<img src="{}" width="44" height="44" style="object-fit:cover;border-radius:8px;" />',
                obj.cover_image.url,
            )
        return '—'

    @admin.display(description='Statut')
    def status_badge(self, obj):
        if obj.is_published:
            return format_html('<span style="background:#e6f6ee;color:#2a9d6f;padding:3px 10px;border-radius:999px;font-size:12px;font-weight:600;">✅ Publié</span>')
        return format_html('<span style="background:#fff4e0;color:#b8770a;padding:3px 10px;border-radius:999px;font-size:12px;font-weight:600;">📝 Brouillon</span>')

    def has_module_permission(self, request):
        return _is_admin(request.user) or _is_teacher(request.user)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if _is_admin(request.user):
            return qs
        if _is_teacher(request.user):
            return qs.filter(teacher=request.user)
        return qs.none()

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == 'teacher':
            from accounts.models import User
            kwargs['queryset'] = User.objects.filter(role='teacher')
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def has_add_permission(self, request):
        return _is_admin(request.user) or _is_teacher(request.user)

    def has_change_permission(self, request, obj=None):
        if _is_admin(request.user): return True
        if obj and _is_teacher(request.user): return obj.teacher == request.user
        return _is_teacher(request.user)

    def has_delete_permission(self, request, obj=None):
        if _is_admin(request.user): return True
        if obj and _is_teacher(request.user): return obj.teacher == request.user
        return False

    def save_model(self, request, obj, form, change):
        if not _is_admin(request.user) and _is_teacher(request.user):
            obj.teacher = request.user
        super().save_model(request, obj, form, change)


# ─── ANNOUNCEMENT ───────────────────────────────────────────────────────────────

class AnnouncementCommentInline(admin.TabularInline):
    model  = AnnouncementComment
    extra  = 0
    fields = ('author', 'content', 'created_at')
    readonly_fields = ('created_at',)


@admin.register(Announcement)
class AnnouncementAdmin(ModelAdmin):
    list_display   = ('title', 'author', 'priority_badge', 'classrooms_display', 'is_published', 'created_at')
    list_filter    = (
        ('priority', ChoicesDropdownFilter),
        ('is_published', BooleanRadioFilter),
        ('classrooms', RelatedDropdownFilter),
    )
    list_filter_submit = True
    search_fields  = ('title', 'content')
    date_hierarchy = 'created_at'
    ordering       = ('-created_at',)
    filter_horizontal = ('classrooms',)
    inlines        = [AnnouncementCommentInline]

    fieldsets = (
        ('Annonce', {
            'fields': ('title', 'content', 'priority', 'is_published'),
        }),
        ('Classes ciblées', {
            'fields': ('classrooms',),
            'description': 'Laisser vide pour une annonce visible par tous.',
        }),
    )

    @admin.display(description='Priorité')
    def priority_badge(self, obj):
        colors = {
            'normal':     ('#eef2f5', '#516170'),
            'important':  ('#fff4e0', '#b8770a'),
            'urgent':     ('#fdeaea', '#c0392b'),
        }
        bg, color = colors.get(obj.priority, ('#eee', '#555'))
        return format_html(
            '<span style="background:{};color:{};padding:3px 10px;border-radius:999px;font-size:12px;font-weight:600;">{}</span>',
            bg, color, obj.get_priority_display(),
        )

    @admin.display(description='Classes')
    def classrooms_display(self, obj):
        names = obj.classrooms.values_list('name', flat=True)[:2]
        if not names:
            return format_html('<span style="color:#888;">🌍 Tous</span>')
        result = ', '.join(names)
        if obj.classrooms.count() > 2:
            result += '…'
        return result

    def has_module_permission(self, request):
        return _is_admin(request.user) or _is_teacher(request.user)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if _is_admin(request.user): return qs
        if _is_teacher(request.user): return qs.filter(author=request.user)
        return qs.none()

    def has_add_permission(self, request):
        return _is_admin(request.user) or _is_teacher(request.user)

    def has_change_permission(self, request, obj=None):
        if _is_admin(request.user): return True
        if obj and _is_teacher(request.user): return obj.author == request.user
        return _is_teacher(request.user)

    def has_delete_permission(self, request, obj=None):
        if _is_admin(request.user): return True
        if obj and _is_teacher(request.user): return obj.author == request.user
        return False

    def save_model(self, request, obj, form, change):
        if not change:
            obj.author = request.user
        super().save_model(request, obj, form, change)


# ─── COMMENTS & CHAT ────────────────────────────────────────────────────────────

@admin.register(LessonComment)
class LessonCommentAdmin(ModelAdmin):
    list_display  = ('author', 'lesson', 'content_preview', 'created_at')
    search_fields = ('author__username', 'content', 'lesson__title')
    list_filter   = (('lesson', RelatedDropdownFilter),)
    list_filter_submit = True

    @admin.display(description='Contenu')
    def content_preview(self, obj):
        return obj.content[:60] + '…' if len(obj.content) > 60 else obj.content

    def has_module_permission(self, request): return _is_admin(request.user)
    has_add_permission = has_change_permission = has_delete_permission = (
        lambda self, request, obj=None: _is_admin(request.user)
    )


@admin.register(AnnouncementComment)
class AnnouncementCommentAdmin(ModelAdmin):
    list_display  = ('author', 'announcement', 'content_preview', 'created_at')
    search_fields = ('author__username', 'content', 'announcement__title')
    list_filter_submit = True

    @admin.display(description='Contenu')
    def content_preview(self, obj):
        return obj.content[:60] + '…' if len(obj.content) > 60 else obj.content

    def has_module_permission(self, request): return _is_admin(request.user)
    has_add_permission = has_change_permission = has_delete_permission = (
        lambda self, request, obj=None: _is_admin(request.user)
    )


@admin.register(ChatMessage)
class ChatMessageAdmin(ModelAdmin):
    list_display  = ('classroom', 'author', 'content_preview', 'created_at')
    list_filter   = (('classroom', RelatedDropdownFilter),)
    list_filter_submit = True
    search_fields = ('author__username', 'content')

    @admin.display(description='Message')
    def content_preview(self, obj):
        return obj.content[:60] + '…' if len(obj.content) > 60 else obj.content

    def has_module_permission(self, request): return _is_admin(request.user)
    has_add_permission = has_change_permission = has_delete_permission = (
        lambda self, request, obj=None: _is_admin(request.user)
    )
