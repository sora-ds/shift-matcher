from datetime import time
import random
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from shifts.models import (
    Subject,
    TimeSlot,
    Tutor,
    Student,
    TutorAvailability,
    StudentAvailability,
)


class Command(BaseCommand):
    help = 'シフト・マッチングアプリ用のダミーデータを投入します'

    def handle(self, *args, **options):
        random.seed(42)

        subject_names = ['数学', '英語', '国語', '理科', '社会', '算数']
        subjects = {}
        for name in subject_names:
            obj, _ = Subject.objects.get_or_create(name=name)
            subjects[name] = obj

        period_times = [
            (1, time(15, 0)),
            (2, time(16, 30)),
            (3, time(18, 0)),
            (4, time(19, 30)),
        ]
        slots = []
        for day in range(6):
            for period, start_t in period_times:
                slot, _ = TimeSlot.objects.get_or_create(
                    day_of_week=day,
                    period=period,
                    defaults={'start_time': start_t},
                )
                slots.append(slot)

        tutors_data = [
            ('tutor1', '佐藤 講師', ['数学', '理科', '算数']),
            ('tutor2', '鈴木 講師', ['英語', '国語']),
            ('tutor3', '高橋 講師', ['数学', '英語']),
            ('tutor4', '田中 講師', ['国語', '社会', '英語']),
            ('tutor5', '伊藤 講師', ['数学', '算数', '理科']),
            ('tutor6', '渡辺 講師', ['英語', '数学', '社会']),
        ]
        tutors = []
        for username, name, sub_names in tutors_data:
            user, created = User.objects.get_or_create(username=username)
            if created:
                user.set_password('pass1234')
                user.save()
            tutor, _ = Tutor.objects.get_or_create(
                user=user,
                defaults={'name': name, 'capacity': 2},
            )
            tutor.subjects.set([subjects[s] for s in sub_names])
            tutors.append(tutor)

        students_data = [
            ('S-001', '山田 太郎', '中3', ['数学', '英語']),
            ('S-002', '小林 花子', '中2', ['英語', '国語']),
            ('S-003', '加藤 健太', '中3', ['数学', '理科']),
            ('S-004', '吉田 美咲', '小6', ['算数', '国語']),
            ('S-005', '山本 翔太', '中1', ['数学', '英語']),
            ('S-006', '中村 陽菜', '中2', ['英語', '社会']),
            ('S-007', '松本 陸', '小5', ['算数', '理科']),
            ('S-008', '井上 さくら', '中3', ['数学', '英語', '理科']),
            ('S-009', '木村 蓮', '中1', ['数学', '国語']),
            ('S-010', '林 結衣', '中2', ['英語', '数学']),
            ('S-011', '清水 悠斗', '小6', ['算数', '英語']),
            ('S-012', '森 葵', '中3', ['国語', '社会', '英語']),
        ]
        students = []
        for code, real_name, grade, sub_names in students_data:
            student, _ = Student.objects.get_or_create(
                student_code=code,
                defaults={'real_name': real_name, 'grade': grade},
            )
            student.subjects.set([subjects[s] for s in sub_names])
            students.append(student)

        for tutor in tutors:
            chosen_slots = random.sample(slots, k=8)
            for slot in chosen_slots:
                assigned = random.choice([0, 0, 1, 1, 2])
                TutorAvailability.objects.get_or_create(
                    tutor=tutor,
                    time_slot=slot,
                    defaults={'assigned_count': assigned},
                )

        for student in students:
            chosen_slots = random.sample(slots, k=3)
            stu_subs = list(student.subjects.all())
            for idx, slot in enumerate(chosen_slots):
                StudentAvailability.objects.get_or_create(
                    student=student,
                    time_slot=slot,
                    defaults={
                        'subject': random.choice(stu_subs),
                        'is_makeup': (idx == 0),
                    },
                )

        self.stdout.write(self.style.SUCCESS('ダミーデータの投入が完了しました！'))