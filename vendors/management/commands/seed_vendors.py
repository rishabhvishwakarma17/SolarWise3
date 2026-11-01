# Django management command to seed initial vendor data
from django.core.management.base import BaseCommand
from vendors.seed_vendors import seed_database

class Command(BaseCommand):
    help = 'Populates the database with initial solar vendors and demo account'

    def handle(self, *args, **options):
        self.stdout.write("Starting database seeding process...")
        seed_database()
        self.stdout.write(self.style.SUCCESS("Vendors seeded successfully!"))
