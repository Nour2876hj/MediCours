from django.urls import path
from . import views

urlpatterns = [
    # Lessons
    path('',                        views.LessonListView.as_view(),   name='lesson-list'),
    path('mes-cours/',              views.MyLessonsView.as_view(),    name='my-lessons'),
    path('nouveau/',                views.LessonCreateView.as_view(), name='lesson-create'),
    path('<int:pk>/',               views.LessonDetailView.as_view(), name='lesson-detail'),
    path('<int:pk>/modifier/',      views.LessonUpdateView.as_view(), name='lesson-update'),
    path('<int:pk>/supprimer/',     views.LessonDeleteView.as_view(), name='lesson-delete'),

    # Lesson comments
    path('commentaire/<int:pk>/supprimer/', views.delete_lesson_comment, name='lesson-comment-delete'),

    # Announcements
    path('annonces/',                          views.AnnouncementListView.as_view(),   name='announcement-list'),
    path('annonces/nouvelle/',                 views.AnnouncementCreateView.as_view(), name='announcement-create'),
    path('annonces/<int:pk>/',                 views.AnnouncementDetailView.as_view(), name='announcement-detail'),
    path('annonces/<int:pk>/modifier/',        views.AnnouncementUpdateView.as_view(), name='announcement-update'),
    path('annonces/<int:pk>/supprimer/',       views.AnnouncementDeleteView.as_view(), name='announcement-delete'),

    # Announcement comments
    path('annonces/commentaire/<int:pk>/supprimer/', views.delete_announcement_comment, name='announcement-comment-delete'),

    # Chat
    path('chat/',         views.MyChatView.as_view(), name='my-chat'),
    path('chat/<int:pk>/', views.ChatView.as_view(),  name='chat'),
]
