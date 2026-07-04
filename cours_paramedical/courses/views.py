from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.views import View
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse_lazy, reverse
from django.http import HttpResponseForbidden
from django.db.models import Q

from .models import (
    Lesson, Subject, Announcement,
    LessonComment, AnnouncementComment, ChatMessage, Classroom
)
from .forms import LessonForm, AnnouncementForm, CommentForm


def _is_admin(user):
    return user.is_superuser or getattr(user, 'role', None) == 'admin'

def _is_teacher(user):
    return getattr(user, 'role', None) == 'teacher'

def _is_student(user):
    return getattr(user, 'role', None) == 'student'


def visible_lessons_for(user):
    """
    - admin / teacher : all lessons
    - student with classroom : published lessons targeting their classroom
    - student without classroom : nothing
    """
    qs = Lesson.objects.select_related('subject', 'teacher').prefetch_related('classrooms')
    if _is_admin(user) or _is_teacher(user):
        return qs
    if _is_student(user) and user.classroom_id:
        return qs.filter(is_published=True, classrooms=user.classroom)
    return qs.none()


class TeacherOrAdminMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return _is_admin(self.request.user) or _is_teacher(self.request.user)


# ─── LESSONS ───────────────────────────────────────────────────────────────────

class LessonListView(LoginRequiredMixin, ListView):
    """
    Home page: shows subjects as sections, each with its lessons.
    A student sees only subjects that have lessons targeting their classroom.
    """
    model               = Lesson
    template_name       = 'courses/lesson_list.html'
    context_object_name = 'lessons'
    # No pagination here — we group by subject instead

    def get_queryset(self):
        return None  # unused — we pass subjects+lessons via get_context_data

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user    = self.request.user
        search  = self.request.GET.get('q', '').strip()

        # Base lesson queryset
        lessons_qs = visible_lessons_for(user)
        if _is_student(user):
            lessons_qs = lessons_qs.filter(is_published=True)
        if search:
            lessons_qs = lessons_qs.filter(title__icontains=search)

        # For students: only subjects linked to their classroom
        if _is_student(user) and user.classroom_id:
            subjects = Subject.objects.filter(classrooms=user.classroom).order_by('name')
        elif _is_student(user):
            subjects = Subject.objects.none()
        else:
            subjects = Subject.objects.all().order_by('name')

        # Attach lessons to each subject
        subject_list = []
        for subj in subjects:
            subj_lessons = lessons_qs.filter(subject=subj)
            subject_list.append({
                'subject':  subj,
                'lessons':  subj_lessons,
                'count':    subj_lessons.count(),
            })

        # Lessons with no subject
        no_subject = lessons_qs.filter(subject__isnull=True)

        ctx['subject_list']  = subject_list
        ctx['no_subject']    = no_subject
        ctx['search']        = search

        # Announcements sidebar
        ann_qs = Announcement.objects.filter(is_published=True).select_related('author')
        if _is_student(user) and user.classroom_id:
            ann_qs = ann_qs.filter(Q(classrooms__isnull=True) | Q(classrooms=user.classroom)).distinct()
        elif _is_student(user):
            ann_qs = ann_qs.filter(classrooms__isnull=True)
        ctx['announcements'] = ann_qs[:4]
        return ctx


class LessonDetailView(LoginRequiredMixin, DetailView):
    model               = Lesson
    template_name       = 'courses/lesson_detail.html'
    context_object_name = 'lesson'

    def get_queryset(self):
        return visible_lessons_for(self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['comments']     = self.object.comments.select_related('author').all()
        ctx['comment_form'] = CommentForm()
        return ctx

    def post(self, request, *args, **kwargs):
        """Handle comment submission."""
        self.object = self.get_object()
        form = CommentForm(request.POST)
        if form.is_valid():
            LessonComment.objects.create(
                lesson=self.object,
                author=request.user,
                content=form.cleaned_data['content'],
            )
            messages.success(request, '💬 Commentaire ajouté.')
        return redirect('lesson-detail', pk=self.object.pk)


class LessonCreateView(TeacherOrAdminMixin, CreateView):
    model         = Lesson
    form_class    = LessonForm
    template_name = 'courses/lesson_form.html'
    success_url   = 'lesson-list'

    def form_valid(self, form):
        if not _is_admin(self.request.user):
            form.instance.teacher = self.request.user
        messages.success(self.request, '✅ Cours ajouté avec succès !')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['form_title'] = 'Nouveau cours'
        return ctx


class LessonUpdateView(TeacherOrAdminMixin, UpdateView):
    model         = Lesson
    form_class    = LessonForm
    template_name = 'courses/lesson_form.html'
    success_url   = 'lesson-list'

    def get_queryset(self):
        if _is_admin(self.request.user):
            return Lesson.objects.all()
        return Lesson.objects.filter(teacher=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, '✏️ Cours mis à jour !')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['form_title'] = 'Modifier le cours'
        return ctx


class LessonDeleteView(TeacherOrAdminMixin, DeleteView):
    model        = Lesson
    template_name = 'courses/confirm_delete.html'
    success_url   = 'my-lessons'

    def get_queryset(self):
        if _is_admin(self.request.user):
            return Lesson.objects.all()
        return Lesson.objects.filter(teacher=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, '🗑️ Cours supprimé.')
        return super().form_valid(form)


class MyLessonsView(TeacherOrAdminMixin, ListView):
    model               = Lesson
    template_name       = 'courses/my_lessons.html'
    context_object_name = 'lessons'

    def get_queryset(self):
        if _is_admin(self.request.user):
            return Lesson.objects.all()
        return Lesson.objects.filter(teacher=self.request.user).order_by('-created_at')


# ─── LESSON COMMENT DELETE ──────────────────────────────────────────────────────

@login_required
def delete_lesson_comment(request, pk):
    comment = get_object_or_404(LessonComment, pk=pk)
    if request.user != comment.author and not _is_admin(request.user):
        return HttpResponseForbidden()
    lesson_pk = comment.lesson.pk
    comment.delete()
    messages.success(request, '🗑️ Commentaire supprimé.')
    return redirect('lesson-detail', pk=lesson_pk)


# ─── ANNOUNCEMENTS ─────────────────────────────────────────────────────────────

class AnnouncementListView(LoginRequiredMixin, ListView):
    model               = Announcement
    template_name       = 'courses/announcement_list.html'
    context_object_name = 'announcements'
    paginate_by         = 10

    def get_queryset(self):
        qs = Announcement.objects.filter(is_published=True).select_related('author').prefetch_related('classrooms')
        user = self.request.user
        if _is_student(user):
            if user.classroom_id:
                qs = qs.filter(Q(classrooms__isnull=True) | Q(classrooms=user.classroom)).distinct()
            else:
                qs = qs.filter(classrooms__isnull=True)
        return qs


class AnnouncementDetailView(LoginRequiredMixin, DetailView):
    model               = Announcement
    template_name       = 'courses/announcement_detail.html'
    context_object_name = 'announcement'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['comments']     = self.object.comments.select_related('author').all()
        ctx['comment_form'] = CommentForm()
        ctx['can_edit'] = (
            _is_admin(self.request.user)
            or self.object.author == self.request.user
        )
        return ctx

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = CommentForm(request.POST)
        if form.is_valid():
            AnnouncementComment.objects.create(
                announcement=self.object,
                author=request.user,
                content=form.cleaned_data['content'],
            )
            messages.success(request, '💬 Commentaire ajouté.')
        return redirect('announcement-detail', pk=self.object.pk)


class AnnouncementCreateView(TeacherOrAdminMixin, CreateView):
    model         = Announcement
    form_class    = AnnouncementForm
    template_name = 'courses/announcement_form.html'
    success_url   = 'announcement-list'

    def form_valid(self, form):
        form.instance.author = self.request.user
        messages.success(self.request, '📢 Annonce publiée !')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['form_title'] = 'Publier une annonce'
        return ctx


class AnnouncementUpdateView(TeacherOrAdminMixin, UpdateView):
    model         = Announcement
    form_class    = AnnouncementForm
    template_name = 'courses/announcement_form.html'

    def get_queryset(self):
        if _is_admin(self.request.user):
            return Announcement.objects.all()
        return Announcement.objects.filter(author=self.request.user)

    def get_success_url(self):
        return reverse('announcement-detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, '✏️ Annonce mise à jour !')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['form_title'] = 'Modifier l\'annonce'
        return ctx


class AnnouncementDeleteView(TeacherOrAdminMixin, DeleteView):
    model        = Announcement
    template_name = 'courses/confirm_delete.html'
    success_url   = 'announcement-list'

    def get_queryset(self):
        if _is_admin(self.request.user):
            return Announcement.objects.all()
        return Announcement.objects.filter(author=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, '🗑️ Annonce supprimée.')
        return super().form_valid(form)


@login_required
def delete_announcement_comment(request, pk):
    comment = get_object_or_404(AnnouncementComment, pk=pk)
    if request.user != comment.author and not _is_admin(request.user):
        return HttpResponseForbidden()
    ann_pk = comment.announcement.pk
    comment.delete()
    messages.success(request, '🗑️ Commentaire supprimé.')
    return redirect('announcement-detail', pk=ann_pk)


# ─── CLASSROOM CHAT ─────────────────────────────────────────────────────────────

class ChatView(LoginRequiredMixin, View):
    template_name = 'courses/chat.html'

    def _get_classroom(self, pk):
        return get_object_or_404(Classroom, pk=pk)

    def _check_access(self, request, classroom):
        """Only students of this classroom can access its chat."""
        user = request.user
        if _is_admin(user):
            return True
        if _is_student(user) and user.classroom_id == classroom.pk:
            return True
        return False

    def get(self, request, pk):
        classroom = self._get_classroom(pk)
        if not self._check_access(request, classroom):
            return HttpResponseForbidden('Vous n\'avez pas accès à ce chat.')
        messages_qs = ChatMessage.objects.filter(classroom=classroom).select_related('author').order_by('created_at')
        return render(request, self.template_name, {
            'classroom':  classroom,
            'chat_messages': messages_qs,
        })

    def post(self, request, pk):
        classroom = self._get_classroom(pk)
        if not self._check_access(request, classroom):
            return HttpResponseForbidden()
        content = request.POST.get('content', '').strip()
        if content:
            ChatMessage.objects.create(
                classroom=classroom,
                author=request.user,
                content=content,
            )
        return redirect('chat', pk=pk)


class MyChatView(LoginRequiredMixin, View):
    """Redirect student to their own classroom's chat."""
    def get(self, request):
        user = request.user
        if _is_student(user) and user.classroom_id:
            return redirect('chat', pk=user.classroom_id)
        if _is_admin(user):
            classrooms = Classroom.objects.all()
            return render(request, 'courses/chat_select.html', {'classrooms': classrooms})
        return render(request, 'courses/chat_select.html', {'classrooms': []})
