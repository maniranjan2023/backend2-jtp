import csv
from django.core.management.base import BaseCommand
from jobs.models import Job

class Command(BaseCommand):
    help = "Import jobs from CSV"

    def add_arguments(self, parser):
        parser.add_argument('csv_file', type=str, help="Path to the jobs CSV file")

    def handle(self, *args, **kwargs):
        file_path = kwargs['csv_file']
        # Use utf-8-sig to handle BOM in CSV header
        with open(file_path, newline='', encoding='utf-8-sig') as csvfile:
            reader = csv.DictReader(csvfile)
            jobs = []
            for row in reader:
                if 'applicationsCount' in row and row['applicationsCount']:
                    try:
                        row['applicationsCount'] = int(row['applicationsCount'])
                    except Exception:
                        row['applicationsCount'] = None
                job = Job(**row)
                jobs.append(job)
            Job.objects.bulk_create(jobs)
        self.stdout.write(self.style.SUCCESS("Jobs imported successfully!"))