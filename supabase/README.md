# Ratings backend (Supabase, free tier)

- `schema.sql` creates one table (`votes`) that the public key cannot read or write directly,
  plus three functions the page calls: `cast_vote`, `remove_vote`, `get_counts`.
- Only the public publishable key is in `index.html`. No secret key is in this repo.
- One vote per browser per item (a random id is kept in that browser's localStorage).
  The number is approximate: clearing site data or using another browser/device gives a new vote.
- `.github/workflows/supabase-keepalive.yml` pings the project twice a week so the free project does not pause.
