import csv
from datetime import time
from pathlib import Path
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from shifts.models import Subject, TimeSlot, Student, StudentAvailability


class Command(BaseCommand):
    help = 'CSVファイルから生徒情報と通塾可能枠を一括インポートします'

    def add_arguments(self, parser):
        parser.add_argument(
            'csv_path',
            nargs='?',
            default='dummy_students.csv',
            help='インポートするCSVファイルのパス（省略時: dummy_students.csv）',
        )

    def handle(self, *args, **options):
        csv_path = Path(options['csv_path'])
        if not csv_path.exists():
            raise CommandError(f'ファイルが見つかりません: {csv_path}')

        day_map = {'月': 0, '火': 1, '水': 2, '木': 3, '金': 4, '土': 5}
        period_times = {
            1: time(15, 0),
            2: time(16, 30),
            3: time(18, 0),
            4: time(19, 30),
        }

        created_students = 0
        updated_students = 0
        slot_count = 0

        with csv_path.open('r', encoding='utf-8-sig', newline='') as f:
            reader = csv.DictReader(f)

            with transaction.atomic():
                for row_num, row in enumerate(reader, start=2):
                    code = row['student_code'].strip()
                    real_name = row['real_name'].strip()
                    grade = row['grade'].strip()

                    student, created = Student.objects.update_or_create(
                        student_code=code,
                        defaults={'real_name': real_name, 'grade': grade},
                    )
                    if created:
                        created_students += 1
                    else:
                        updated_students += 1

                    subject_names = [
                        s.strip() for s in row['subjects'].split('|') if s.strip()
                    ]
                    subject_objs = []
                    for name in subject_names:
                        sub_obj, _ = Subject.objects.get_or_create(name=name)
                        subject_objs.append(sub_obj)
                    student.subjects.set(subject_objs)

                    is_makeup_row = row['is_makeup'].strip().lower() == 'true'
                    makeup_sub_name = row.get('makeup_subject', '').strip()
                    makeup_sub_obj = None
                    if makeup_sub_name:
                        makeup_sub_obj, _ = Subject.objects.get_or_create(
                            name=makeup_sub_name
                        )

                    raw_slots = [
                        s.strip()
                        for s in row['available_slots'].split('|')
                        if s.strip()
                    ]
                    for idx, slot_str in enumerate(raw_slots):
                        try:
                            day_label, period_str = slot_str.split('-')
                            day_val = day_map[day_label]
                            period = int(period_str)
                        except (ValueError, KeyError) as exc:
                            raise CommandError(
                                f'{row_num}行目の枠指定が不正です: {slot_str}'
                            ) from exc

                        time_slot, _ = TimeSlot.objects.get_or_create(
                            day_of_week=day_val,
                            period=period,
                            defaults={
                                'start_time': period_times.get(period, time(15, 0))
                            },
                        )

                        if is_makeup_row and idx == 0:
                            slot_subject = makeup_sub_obj or subject_objs[0]
                            slot_is_makeup = True
                        else:
                            slot_subject = subject_objs[idx % len(subject_objs)]
                            slot_is_makeup = False

                        StudentAvailability.objects.update_or_create(
                            student=student,
                            time_slot=time_slot,
                            defaults={
                                'subject': slot_subject,
                                'is_makeup': slot_is_makeup,
                            },
                        )
                        slot_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'インポート完了: 新規 {created_students}名 / 更新 {updated_students}名 / 通塾枠 {slot_count}件'
            )
        )