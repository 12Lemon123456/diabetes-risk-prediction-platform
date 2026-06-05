from django.core.management.base import BaseCommand
from apps.prediction.models import CoreFactor

DEFAULTS = [
    ('BMI', 0.12),
    ('HighBP', 0.11),
    ('GenHlth', 0.10),
    ('Age', 0.09),
    ('HighChol', 0.08),
    ('PhysHlth', 0.07),
    ('MentHlth', 0.06),
    ('PhysActivity', 0.05),
    ('Smoker', 0.04),
    ('HeartDiseaseorAttack', 0.03),
]

class Command(BaseCommand):
    help = 'Seed CoreFactor with placeholder Top10 (override in admin).'

    def handle(self, *args, **options):
        for i, (name, weight) in enumerate(DEFAULTS):
            CoreFactor.objects.update_or_create(name=name, defaults={'weight': weight, 'order': i})
        self.stdout.write(self.style.SUCCESS('Seeded %d core factors.' % len(DEFAULTS)))
