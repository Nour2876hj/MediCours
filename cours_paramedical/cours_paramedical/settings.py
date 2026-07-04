"""
Django settings for Cours Paramédical
"""
from pathlib import Path
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = 'django-insecure-change-me-in-production-xyz123'
DEBUG = True
ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    # Unfold MUST be before django.contrib.admin
    'unfold',
    'unfold.contrib.filters',
    'unfold.contrib.forms',

    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sitemaps',
    # Our apps
    'accounts',
    'courses',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'cours_paramedical.urls'
AUTH_USER_MODEL = 'accounts.User'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'cours_paramedical.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'fr-fr'
TIME_ZONE = 'Africa/Algiers'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

LOGIN_URL = '/login/'
LOGIN_REDIRECT_URL = '/courses/'
LOGOUT_REDIRECT_URL = '/login/'


# ─── UNFOLD SETTINGS ──────────────────────────────────────────────────────────
def badge_unpublished_lessons(request):
    """Badge showing the count of unpublished lessons in the sidebar."""
    from courses.models import Lesson
    return Lesson.objects.filter(is_published=False).count()


UNFOLD = {
    "SITE_TITLE": "MediCours Admin",
    "SITE_HEADER": "🩺 MediCours",
    "SITE_SUBHEADER": "Administration des cours paramédicaux",
    "SITE_URL": "/courses/",
    "SITE_ICON": None,
    "SITE_SYMBOL": "medical_services",  # Material symbol shown in sidebar header
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "SHOW_BACK_BUTTON": True,

    "THEME": None,  # None lets the user toggle light / dark mode
    "BORDER_RADIUS": "10px",

    "COLORS": {
        "base": {
            "50":  "250 250 252",
            "100": "244 243 248",
            "200": "229 226 240",
            "300": "204 198 224",
            "400": "166 154 200",
            "500": "124 92 191",
            "600": "108 76 175",
            "700": "90 62 148",
            "800": "70 48 117",
            "900": "52 36 88",
            "950": "33 22 58",
        },
        "primary": {
            "50":  "250 248 255",
            "100": "240 234 252",
            "200": "224 212 248",
            "300": "200 180 240",
            "400": "172 144 224",
            "500": "124 92 191",
            "600": "108 76 175",
            "700": "90 62 148",
            "800": "70 48 117",
            "900": "52 36 88",
            "950": "33 22 58",
        },
        "font": {
            "subtle-light": "107 114 128",
            "subtle-dark": "156 163 175",
            "default-light": "55 65 81",
            "default-dark": "229 231 235",
            "important-light": "17 24 39",
            "important-dark": "243 244 246",
        },
    },

    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": True,
        "navigation": [
            {
                "title": _("Tableau de bord"),
                "separator": True,
                "items": [
                    {
                        "title": _("Accueil"),
                        "icon": "dashboard",
                        "link": "/admin/"
                    },
                    {
                        "title": _("Voir le site"),
                        "icon": "open_in_new",
                        "link": "/courses/",
                    },
                ],
            },
            {
                "title": _("Utilisateurs"),
                "separator": True,
                "items": [
                    {
                        "title": _("Tous les utilisateurs"),
                        "icon": "group",
                        "link": "/admin/accounts/user/"
                    },
                ],
            },
            {
                "title": _("Cours"),
                "separator": True,
                "items": [
                    {
                        "title": _("Matières"),
                        "icon": "science",
                        "link": "/admin/courses/subject/"
                    },
                    {
                        "title": _("Classes"),
                        "icon": "meeting_room",
                        "link": "/admin/courses/classroom/"
                    },
                    {
                        "title": _("Tous les cours"),
                        "icon": "menu_book",
                        "link": "/admin/courses/lesson/"
                    },
                    {
                        "title": _("Cours non publiés"),
                        "icon": "edit_note",
                        "link": "/admin/courses/lesson/?is_published__exact=0",
                        "badge": badge_unpublished_lessons,
                    },
                ],
            },
            {
                "title": _("Annonces"),
                "separator": True,
                "items": [
                    {
                        "title": _("Panneau d'annonces"),
                        "icon": "campaign",
                        "link": "/admin/courses/announcement/"
                    },
                    {
                        "title": _("Commentaires annonces"),
                        "icon": "comment",
                        "link": "/admin/courses/announcementcomment/"
                    },
                ],
            },
            {
                "title": _("Commentaires Cours"),
                "separator": True,
                "items": [
                    {
                        "title": _("Tous les commentaires"),
                        "icon": "forum",
                        "link": "/admin/courses/lessoncomment/"
                    },
                ],
            },
            {
                "title": _("Chat des Classes"),
                "separator": True,
                "items": [
                    {
                        "title": _("Messages de chat"),
                        "icon": "chat",
                        "link": "/admin/courses/chatmessage/"
                    },
                    {
                        "title": _("Accéder aux chats"),
                        "icon": "chat_bubble",
                        "link": "/courses/chat/",
                    },
                ],
            },
        ],
    },

    "TABS": [],

    "DASHBOARD_CALLBACK": "courses.dashboard.dashboard_callback",
}
