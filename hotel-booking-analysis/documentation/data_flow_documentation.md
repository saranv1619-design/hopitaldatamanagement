# Data Flow

```text
Source CSV
  -> header normalization and required-column validation
  -> non-destructive text/date cleaning
  -> quality profile (missing values, duplicates, consistency)
  -> derived arrival, stay, guest, and lead-time fields
  -> booking/cancellation/revenue/customer/room/channel/season metrics
  -> aggregate-only JSON, cleaned CSV, Markdown, and PDF outputs
  -> static dashboard fetches dashboard_data.json
```

## Processing guarantees

1. The source CSV is never rewritten.
2. No row is automatically dropped, including exact duplicate records.
3. Missing values are retained; rate calculations use explicit denominators and undefined zero-denominator rates are represented as `null`.
4. Invalid source dates remain visible in quality checks and are omitted only from date-grouped charts.
5. Derived columns are recalculated from source fields, so stale precomputed values cannot drive the analysis.
6. Revenue is marked as a proxy and counts only completed stays with non-negative ADR.
7. Dashboard JSON contains group-level metrics, not booking-level guest rows.
