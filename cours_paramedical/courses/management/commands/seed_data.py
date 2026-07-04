from django.core.management.base import BaseCommand
from courses.models import Classroom, Subject


class Command(BaseCommand):
    help = "Crée des Classes et Matières de base si elles n'existent pas déjà."

    def handle(self, *args, **options):
        classrooms = [
            ("Infirmiers — Promo A",          Classroom.Level.L1),
            ("Infirmiers — Promo B",          Classroom.Level.L2),
            ("Sages-femmes — Promo A",        Classroom.Level.L1),
            ("Techniciens de Laboratoire",    Classroom.Level.L2),
            ("Kinésithérapeutes — Avancé",    Classroom.Level.L3),
        ]
        created_classrooms = []
        for name, level in classrooms:
            obj, created = Classroom.objects.get_or_create(name=name, defaults={'level': level})
            created_classrooms.append(obj)
            status = '✅ Créée' if created else '↪️  Existante'
            self.stdout.write(f"{status} : {obj}")

        subjects = [
            ("Anatomie",       "🫀"),
            ("Pharmacologie",  "💊"),
            ("Hématologie",    "🩸"),
            ("Radiologie",     "🩻"),
            ("Biologie",       "🧬"),
            ("Soins infirmiers","🏥"),
        ]
        for name, icon in subjects:
            obj, created = Subject.objects.get_or_create(name=name, defaults={'icon': icon})
            if created:
                # Link all classrooms to every subject by default
                obj.classrooms.set(created_classrooms)
                obj.save()
            status = '✅ Créée' if created else '↪️  Existante'
            self.stdout.write(f"{status} : {obj}")

        self.stdout.write(self.style.SUCCESS("\n🎉 Données de base prêtes."))
