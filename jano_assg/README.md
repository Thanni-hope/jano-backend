Assumptions:
- No trusted source for truth
- Conflicts remain unresolved unless manually handled
- Only latest snapshots compared

Trade-offs:
- Denormalized snapshots for simplicity
- String-based dose comparison

Future Improvements:
- Drug class conflict detection
- Resolution workflow
- Better normalization

Collections:

1. snapshots
- patient_id
- clinic_id
- source
- medications [{name, dose, status}]
- timestamp

2. conflicts
- patient_id
- clinic_id
- drug_name
- conflict_type
- sources
- resolved
- created_at

Indexing:
- patient_id (fast lookup)
- clinic_id (for reporting queries)