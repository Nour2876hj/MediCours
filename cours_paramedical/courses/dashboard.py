"""
Custom dashboard data shown on the Unfold admin home page.
Provides KPI cards and chart data (rendered via Chart.js in the
custom admin/index.html template) for: student/teacher ratio,
lesson counts, and lessons published per level / per classroom.
"""
import json
from django.db.models import Count
from django.db.models.functions import TruncMonth
from accounts.models import User
from courses.models import Lesson, Subject, Classroom, Announcement


def dashboard_callback(request, context):
    teacher_count = User.objects.filter(role=User.Role.TEACHER).count()
    student_count = User.objects.filter(role=User.Role.STUDENT).count()
    admin_count   = User.objects.filter(role=User.Role.ADMIN).count() or User.objects.filter(is_superuser=True).count()

    published_count   = Lesson.objects.filter(is_published=True).count()
    unpublished_count = Lesson.objects.filter(is_published=False).count()

    # ── KPI cards ──────────────────────────────────────────────────────────
    context.update({
        "kpi": [
            {"title": "Cours publiés",      "metric": published_count,         "icon": "menu_book"},
            {"title": "Cours en brouillon", "metric": unpublished_count,       "icon": "edit_note"},
            {"title": "Enseignants",        "metric": teacher_count,           "icon": "school"},
            {"title": "Étudiants",          "metric": student_count,           "icon": "group"},
            {"title": "Classes",   "metric": Classroom.objects.count(), "icon": "meeting_room"},
            {"title": "Matières",            "metric": Subject.objects.count(),   "icon": "science"},
        ],

        # ── Pie/Doughnut chart: répartition des utilisateurs ────────────────
        "users_chart": json.dumps({
            "labels": ["Étudiants", "Enseignants", "Admins"],
            "datasets": [{
                "data": [student_count, teacher_count, admin_count],
                "backgroundColor": ["#7c5cbf", "#3a6abf", "#c0392b"],
            }],
        }),

        # ── Bar chart: cours par matière ─────────────────────────────────────
        "lessons_by_level_chart": json.dumps(_lessons_by_subject_chart()),

        # ── Line chart: cours créés par mois ─────────────────────────────────
        "lessons_over_time_chart": json.dumps(_lessons_over_time_chart()),

        # ── Bar chart: étudiants par Shu3ba ──────────────────────────────────
        "students_by_classroom_chart": json.dumps(_students_by_classroom_chart()),
    })
    return context


def _lessons_by_subject_chart():
    qs = (
        Lesson.objects.values('subject__name', 'subject__icon')
        .annotate(count=Count('id'))
        .order_by('-count')
    )
    labels = [f"{row['subject__icon'] or ''} {row['subject__name'] or 'Sans matière'}".strip() for row in qs]
    data   = [row['count'] for row in qs]
    return {
        "labels": labels or ["Aucune donnée"],
        "datasets": [{
            "label": "Cours",
            "data": data or [0],
            "backgroundColor": "#7c5cbf",
        }],
    }


def _lessons_over_time_chart():
    qs = (
        Lesson.objects.annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(count=Count('id'))
        .order_by('month')
    )
    labels = [row['month'].strftime('%b %Y') for row in qs if row['month']]
    data   = [row['count'] for row in qs if row['month']]
    return {
        "labels": labels or ["Aucune donnée"],
        "datasets": [{
            "label": "Cours créés",
            "data": data or [0],
            "borderColor": "#7c5cbf",
            "backgroundColor": "rgba(124,92,191,0.15)",
            "fill": True,
            "tension": 0.35,
        }],
    }


def _students_by_classroom_chart():
    qs = (
        Classroom.objects.annotate(count=Count('students'))
        .values('name', 'count')
        .order_by('-count')
    )
    labels = [row['name'] for row in qs]
    data   = [row['count'] for row in qs]
    return {
        "labels": labels or ["Aucune Classe"],
        "datasets": [{
            "label": "Étudiants",
            "data": data or [0],
            "backgroundColor": "#3a6abf",
        }],
    }
