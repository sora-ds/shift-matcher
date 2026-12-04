from django.db import models
from django.contrib.auth.models import User


class Subject(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class TimeSlot(models.Model):
    DAY_CHOICES = [
        (0, '月'), (1, '火'), (2, '水'), (3, '木'), (4, '金'), (5, '土'),
    ]
    day_of_week = models.IntegerField(choices=DAY_CHOICES)
    period = models.IntegerField()
    start_time = models.TimeField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['day_of_week', 'period'],
                name='unique_day_period',
            )
        ]
        ordering = ['day_of_week', 'period']

    def __str__(self):
        return f"{self.get_day_of_week_display()}曜 {self.period}限"


class Tutor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=50)
    subjects = models.ManyToManyField(Subject, related_name='tutors')
    capacity = models.PositiveSmallIntegerField(default=2)

    def __str__(self):
        return self.name


class Student(models.Model):
    student_code = models.CharField(max_length=20, unique=True)
    real_name = models.CharField(max_length=50)
    grade = models.CharField(max_length=20)
    subjects = models.ManyToManyField(Subject, related_name='students')

    def __str__(self):
        return f"{self.student_code} ({self.grade})"


class TutorAvailability(models.Model):
    tutor = models.ForeignKey(Tutor, on_delete=models.CASCADE)
    time_slot = models.ForeignKey(TimeSlot, on_delete=models.CASCADE)
    assigned_count = models.PositiveSmallIntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['tutor', 'time_slot'],
                name='unique_tutor_slot',
            )
        ]

    @property
    def remaining_seats(self):
        return self.tutor.capacity - self.assigned_count

    def __str__(self):
        return f"{self.tutor.name} - {self.time_slot} (残{self.remaining_seats}席)"


class StudentAvailability(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    time_slot = models.ForeignKey(TimeSlot, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    is_makeup = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['student', 'time_slot'],
                name='unique_student_slot',
            )
        ]

    def __str__(self):
        return f"{self.student.student_code} - {self.time_slot} ({self.subject.name})"