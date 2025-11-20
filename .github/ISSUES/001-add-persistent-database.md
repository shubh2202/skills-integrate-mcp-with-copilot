Title: Add persistent database for activities

Replace the in-memory `activities` dict with a persistent store.

Proposal:
- Add a database integration (MongoDB or SQLite) and update `src/app.py` to use it.
- Introduce Pydantic models for `Activity` and related entities.
- Add migration / seed instructions and update `requirements.txt`.

Benefits:
- Data durability (no data loss on restart).
- Better query capabilities and performance for larger datasets.
- Easier to extend with relations (students, instructors, centers).

Labels: enhancement, backend
