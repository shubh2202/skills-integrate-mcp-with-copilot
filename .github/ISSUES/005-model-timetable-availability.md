Title: Model timetable & availability with validation

Description:
Move `schedule` from free-text to a structured `timetable` (day, start, end) and add validation for conflicts.

Tasks:
- Update `Activity` model to include `timetable: List[{day: str, start: str, end: str}]`.
- Implement validation to ensure `start < end` and no overlapping schedules for the same participants.
- Add a small JS component in `static/` for editing timetables.

Labels: enhancement, backend, frontend
