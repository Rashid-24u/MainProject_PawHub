from django.core.management.base import BaseCommand
from app.models import Category


class Command(BaseCommand):
    help = "Remove duplicate Category rows by name (case-insensitive, trimmed). Keeps the earliest created."

    def handle(self, *args, **options):
        seen_keys = set()
        deleted = 0
        kept = 0

        for category in Category.objects.all().order_by('id'):
            key = (category.name or '').strip().lower()
            if not key:
                category.delete()
                deleted += 1
                continue
            if key in seen_keys:
                category.delete()
                deleted += 1
            else:
                seen_keys.add(key)
                kept += 1

        self.stdout.write(self.style.SUCCESS(
            f"Cleanup complete. Kept: {kept}, Deleted duplicates/empties: {deleted}, Total now: {Category.objects.count()}"
        ))





