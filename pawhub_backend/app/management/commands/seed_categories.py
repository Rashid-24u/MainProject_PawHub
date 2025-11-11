from django.core.management.base import BaseCommand
from app.models import Category


EMOJI_CATEGORIES = [
    ("🐶 Dogs", ["dog", "dogs"]),
    ("🐱 Cats", ["cat", "cats"]),
    ("🐦 Birds", ["bird", "birds"]),
    ("🐢 Reptiles", ["reptile", "reptiles", "turtle", "snake", "lizard"]),
    ("🐠 Fish", ["fish"]),
    ("🐇 Rabbits", ["rabbit", "rabbits"]),
    ("🐹 Hamsters", ["hamster", "hamsters", "guinea"]),
    ("🐄 Farm Animals", ["farm", "cow", "goat", "horse", "sheep"]),
]


class Command(BaseCommand):
    help = "Seed standard emoji-prefixed categories for buyers/sellers. Idempotent (safe to run multiple times)."

    def handle(self, *args, **options):
        created, updated = 0, 0

        # Map of normalized base names to emoji label we want
        desired = {label: label for label, _ in EMOJI_CATEGORIES}
        synonyms = {}
        for label, keys in EMOJI_CATEGORIES:
            for k in keys:
                synonyms[k.strip().lower()] = label

        # Ensure all desired categories exist with emoji label
        for label in desired.keys():
            obj, was_created = Category.objects.get_or_create(name=label)
            if was_created:
                created += 1

        # Upgrade any existing non-emoji variants to emoji labels
        for cat in list(Category.objects.all()):
            key = (cat.name or "").strip().lower()
            if key in synonyms and cat.name != synonyms[key]:
                target_label = synonyms[key]
                # If target exists, delete this duplicate; else rename
                if Category.objects.filter(name=target_label).exists():
                    cat.delete()
                else:
                    cat.name = target_label
                    cat.save(update_fields=["name"])
                    updated += 1

        total = Category.objects.count()
        self.stdout.write(self.style.SUCCESS(
            f"Seeded categories. Created: {created}, Updated: {updated}, Total: {total}"
        ))





