from django.contrib import admin
from .models import (
    Subject,
    TimeSlot,
    Tutor,
    Student,
    TutorAvailability,
    StudentAvailability,
)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name',)


@admin.register(TimeSlot)
class TimeSlotAdmin(admin.ModelAdmin):
    list_display = ('day_of_week', 'period', 'start_time')
    list_filter = ('day_of_week',)


@admin.register(Tutor)
class TutorAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'capacity')
    filter_horizontal = ('subjects',)


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('student_code', 'real_name', 'grade')
    list_filter = ('grade',)
    filter_horizontal = ('subjects',)


@admin.register(TutorAvailability)
class TutorAvailabilityAdmin(admin.ModelAdmin):
    list_display = ('tutor', 'time_slot', 'assigned_count', 'remaining_seats')
    list_filter = ('time_slot__day_of_week', 'tutor')


@admin.register(StudentAvailability)
class StudentAvailabilityAdmin(admin.ModelAdmin):
    list_display = ('student', 'time_slot', 'subject', 'is_makeup')
    list_filter = ('time_slot__day_of_week', 'subject', 'is_makeup')