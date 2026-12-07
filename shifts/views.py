import csv
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import F
from .models import Subject, TimeSlot, Tutor, TutorAvailability, StudentAvailability


def _build_shift_context(request):
    day = request.GET.get('day', '')
    period = request.GET.get('period', '')
    subject_id = request.GET.get('subject', '')
    only_open = request.GET.get('only_open') == '1'
    only_makeup = request.GET.get('only_makeup') == '1'

    slots = TimeSlot.objects.all()
    if day != '' and day.isdigit():
        slots = slots.filter(day_of_week=int(day))
    if period != '' and period.isdigit():
        slots = slots.filter(period=int(period))

    tutor_qs = TutorAvailability.objects.select_related('tutor').prefetch_related('tutor__subjects')
    student_qs = StudentAvailability.objects.select_related('student', 'subject')

    if subject_id != '' and subject_id.isdigit():
        tutor_qs = tutor_qs.filter(tutor__subjects__id=int(subject_id)).distinct()
        student_qs = student_qs.filter(subject_id=int(subject_id))

    if only_open:
        tutor_qs = tutor_qs.filter(assigned_count__lt=F('tutor__capacity'))

    if only_makeup:
        student_qs = student_qs.filter(is_makeup=True)

    tutor_by_slot = {}
    for ta in tutor_qs:
        tutor_by_slot.setdefault(ta.time_slot_id, []).append(ta)

    student_by_slot = {}
    for sa in student_qs:
        student_by_slot.setdefault(sa.time_slot_id, []).append(sa)

    slot_rows = []
    for slot in slots:
        t_list = tutor_by_slot.get(slot.id, [])
        s_list = student_by_slot.get(slot.id, [])

        open_subject_ids = set()
        for ta in t_list:
            if ta.remaining_seats > 0:
                for sub in ta.tutor.subjects.all():
                    open_subject_ids.add(sub.id)

        match_count = 0
        for sa in s_list:
            if sa.subject_id in open_subject_ids:
                match_count += 1

        slot_rows.append({
            'slot': slot,
            'tutors': t_list,
            'students': s_list,
            'match_count': match_count,
        })

    return {
        'slot_rows': slot_rows,
        'subjects': Subject.objects.all(),
        'day_choices': TimeSlot.DAY_CHOICES,
        'periods': [1, 2, 3, 4],
        'selected_day': day,
        'selected_period': period,
        'selected_subject': subject_id,
        'only_open': only_open,
        'only_makeup': only_makeup,
    }


def shift_list(request):
    context = _build_shift_context(request)
    return render(request, 'shifts/shift_list.html', context)


def export_shifts_csv(request):
    context = _build_shift_context(request)
    response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
    response['Content-Disposition'] = 'attachment; filename="shifts_export.csv"'

    writer = csv.writer(response)
    writer.writerow(['曜日・コマ', '開始時間', '出勤可能講師（残席）', '生徒一覧', 'マッチング候補数'])

    is_staff = request.user.is_staff
    for row in context['slot_rows']:
        slot = row['slot']
        tutors_str = ' / '.join(
            (f"{ta.tutor.name}(T-{ta.tutor.id:02d})(残{ta.remaining_seats})" if is_staff else f"T-{ta.tutor.id:02d}(残{ta.remaining_seats})")
            for ta in row['tutors']
        )
        students_parts = []
        for sa in row['students']:
            label = (
                f"{sa.student.real_name}({sa.student.student_code})"
                if is_staff
                else sa.student.student_code
            )
            makeup = '[振替]' if sa.is_makeup else ''
            students_parts.append(f"{label}:{sa.subject.name}{makeup}")
        students_str = ' / '.join(students_parts)

        writer.writerow([
            str(slot),
            slot.start_time.strftime('%H:%M'),
            tutors_str,
            students_str,
            row['match_count'],
        ])

    return response


@login_required
def shift_edit(request):
    tutor = Tutor.objects.filter(user=request.user).prefetch_related('subjects').first()
    if tutor is None:
        return render(request, 'shifts/shift_edit.html', {'tutor': None})

    if request.method == 'POST':
        selected_raw = request.POST.getlist('slots')
        selected_ids = set()
        for val in selected_raw:
            if val.isdigit():
                selected_ids.add(int(val))

        valid_slot_ids = set(
            TimeSlot.objects.filter(id__in=selected_ids).values_list('id', flat=True)
        )
        existing_ids = set(
            TutorAvailability.objects.filter(tutor=tutor).values_list('time_slot_id', flat=True)
        )

        to_delete = existing_ids - valid_slot_ids
        if to_delete:
            TutorAvailability.objects.filter(tutor=tutor, time_slot_id__in=to_delete).delete()

        to_create = valid_slot_ids - existing_ids
        for slot_id in to_create:
            TutorAvailability.objects.create(
                tutor=tutor,
                time_slot_id=slot_id,
                assigned_count=0,
            )

        messages.success(request, 'シフトを保存しました。空き枠一覧に反映されています。')
        return redirect('shift_edit')

    slot_map = {}
    for s in TimeSlot.objects.all():
        slot_map[(s.day_of_week, s.period)] = s

    existing_map = {}
    for ta in TutorAvailability.objects.filter(tutor=tutor):
        existing_map[ta.time_slot_id] = ta

    grid_rows = []
    for period in [1, 2, 3, 4]:
        cells = []
        for day_val, day_label in TimeSlot.DAY_CHOICES:
            slot = slot_map.get((day_val, period))
            ta = existing_map.get(slot.id) if slot else None
            cells.append({
                'slot': slot,
                'checked': ta is not None,
                'assigned_count': ta.assigned_count if ta else 0,
            })
        grid_rows.append({
            'period': period,
            'cells': cells,
        })

    context = {
        'tutor': tutor,
        'day_choices': TimeSlot.DAY_CHOICES,
        'grid_rows': grid_rows,
    }
    return render(request, 'shifts/shift_edit.html', context)