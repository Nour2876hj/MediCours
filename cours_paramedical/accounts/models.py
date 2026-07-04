from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Custom user model.
    Role is set by the admin:
      - admin   : full control via the dashboard
      - teacher : uploads lessons, manages own lessons, can post announcements
      - student : read-only access, restricted to lessons matching their class's level
    """

    class Role(models.TextChoices):
        ADMIN   = 'admin',   '🛡️ Administrateur'
        TEACHER = 'teacher', '👩‍🏫 Enseignant'
        STUDENT = 'student', '🎓 Étudiant'

    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.STUDENT,
        verbose_name="Rôle",
    )

    bio = models.TextField(
        blank=True,
        verbose_name="Biographie",
    )

    # Only meaningful for students — which class (Shu3ba) they belong to.
    classroom = models.ForeignKey(
        'courses.Classroom',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='students',
        limit_choices_to={},
        verbose_name="Classe",
        help_text="Uniquement pour les étudiants — détermine les cours visibles selon le niveau de la classe.",
    )

    class Meta:
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    @property
    def is_admin_role(self):
        return self.role == self.Role.ADMIN or self.is_superuser

    @property
    def is_teacher(self):
        return self.role == self.Role.TEACHER

    @property
    def is_student(self):
        return self.role == self.Role.STUDENT
