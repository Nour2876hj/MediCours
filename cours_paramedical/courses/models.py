from django.db import models
from django.conf import settings


class Classroom(models.Model):
    """
    A 
(class/section) — e.g. "Infirmiers — Année 1".
    • Students belong to exactly one classroom.
    • Teachers can teach multiple classrooms (M2M in Lesson).
    • Each classroom has a level (used for display / filtering).
    """

    class Level(models.TextChoices):
        L1 = '1', 'Niveau 1'
        L2 = '2', 'Niveau 2'
        L3 = '3', 'Niveau 3'
        L4 = '4', 'Niveau 4'
        L5 = '5', 'Niveau 5'

    name        = models.CharField(max_length=120, verbose_name="Nom de la Classe")
    level       = models.CharField(
        max_length=1, choices=Level.choices, default=Level.L1, verbose_name="Niveau",
    )
    description = models.TextField(blank=True, verbose_name="Description")
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Classe"
        verbose_name_plural = "Classe"
        ordering = ['level', 'name']

    def __str__(self):
        return f"{self.name} — {self.get_level_display()}"

    @property
    def student_count(self):
        return self.students.count()


class Subject(models.Model):
    """
    A school subject (Matière) — e.g. Anatomie, Pharmacologie.
    Linked to one or more classrooms: the admin assigns which subjects
    each classroom studies. Teachers pick a subject when uploading a lesson.
    """
    name        = models.CharField(max_length=120, verbose_name="Nom de la matière")
    icon        = models.CharField(max_length=10, default='📖', verbose_name="Icône")
    description = models.TextField(blank=True, verbose_name="Description")
    # Which classrooms study this subject
    classrooms  = models.ManyToManyField(
        Classroom, blank=True,
        related_name='subjects',
        verbose_name="Classes concernées",
    )
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Matière"
        verbose_name_plural = "Matières"
        ordering = ['name']

    def __str__(self):
        return f"{self.icon} {self.name}"


class Lesson(models.Model):
    """
    A lesson uploaded by a teacher.
    - Belongs to a Subject (matière).
    - Linked to one or more Classrooms (M2M) — determines who can see it.
    - NO level field — classroom selection is enough.
    - Teachers have NO fixed classroom — they choose per lesson.
    """

    title       = models.CharField(max_length=200, verbose_name="Titre du cours")
    subject     = models.ForeignKey(
        Subject, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='lessons', verbose_name="Matière",
    )
    teacher     = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        limit_choices_to={'role': 'teacher'},
        related_name='lessons', verbose_name="Enseignant",
    )
    # Which classrooms can see this lesson
    classrooms  = models.ManyToManyField(
        Classroom, blank=True,
        related_name='lessons',
        verbose_name="Classes ciblées",
        help_text="Les étudiants de ces classes pourront voir ce cours.",
    )
    description  = models.TextField(verbose_name="Description")
    content      = models.TextField(verbose_name="Contenu du cours")
    file         = models.FileField(
        upload_to='lessons/files/', blank=True, null=True,
        verbose_name="Fichier PDF / Document",
    )
    cover_image  = models.ImageField(
        upload_to='lessons/covers/', blank=True, null=True,
        verbose_name="Image de couverture",
    )
    is_published = models.BooleanField(default=False, verbose_name="Publié")
    created_at   = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    updated_at   = models.DateTimeField(auto_now=True,     verbose_name="Dernière modification")

    class Meta:
        verbose_name = "Cours"
        verbose_name_plural = "Cours"
        ordering = ['subject', '-created_at']

    def __str__(self):
        return self.title


class Announcement(models.Model):
    """
    Notice board post created by admin or teacher.
    - Scoped to specific classrooms (M2M) or global (empty = everyone).
    - Only the author (or admin) can edit/delete their announcement.
    """

    class Priority(models.TextChoices):
        NORMAL    = 'normal',    'Normal'
        IMPORTANT = 'important', '⚠️ Important'
        URGENT    = 'urgent',    '🚨 Urgent'

    title      = models.CharField(max_length=200, verbose_name="Titre")
    content    = models.TextField(verbose_name="Contenu")
    author     = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='announcements', verbose_name="Auteur",
    )
    priority   = models.CharField(
        max_length=10, choices=Priority.choices, default=Priority.NORMAL,
        verbose_name="Priorité",
    )
    # Empty = visible to everyone; set classrooms to restrict.
    classrooms = models.ManyToManyField(
        Classroom, blank=True,
        related_name='announcements',
        verbose_name="Classes ciblées (optionnel)",
        help_text="Laisser vide pour une annonce visible par tous.",
    )
    is_published = models.BooleanField(default=True, verbose_name="Publiée")
    created_at   = models.DateTimeField(auto_now_add=True, verbose_name="Date de publication")
    updated_at   = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Annonce"
        verbose_name_plural = "Annonces"
        ordering = ['-created_at']

    def __str__(self):
        return self.title


# ─── COMMENTS ──────────────────────────────────────────────────────────────────

class LessonComment(models.Model):
    """Comment left on a lesson by any authenticated user."""
    lesson     = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='comments')
    author     = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='lesson_comments')
    content    = models.TextField(verbose_name="Commentaire")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Commentaire (Cours)"
        verbose_name_plural = "Commentaires (Cours)"
        ordering = ['created_at']

    def __str__(self):
        return f"{self.author.username} → {self.lesson.title}"


class AnnouncementComment(models.Model):
    """Comment left on an announcement by any authenticated user."""
    announcement = models.ForeignKey(Announcement, on_delete=models.CASCADE, related_name='comments')
    author       = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='announcement_comments')
    content      = models.TextField(verbose_name="Commentaire")
    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Commentaire (Annonce)"
        verbose_name_plural = "Commentaires (Annonces)"
        ordering = ['created_at']

    def __str__(self):
        return f"{self.author.username} → {self.announcement.title}"


# ─── CLASSROOM CHAT ─────────────────────────────────────────────────────────────

class ChatMessage(models.Model):
    """
    A chat message inside a classroom's chat room.
    Only students belonging to that classroom can send/read messages.
    """
    classroom  = models.ForeignKey(Classroom, on_delete=models.CASCADE, related_name='chat_messages')
    author     = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='chat_messages')
    content    = models.TextField(verbose_name="Message")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Message de chat"
        verbose_name_plural = "Messages de chat"
        ordering = ['created_at']

    def __str__(self):
        return f"[{self.classroom}] {self.author.username}: {self.content[:40]}"
