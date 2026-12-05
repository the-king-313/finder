-- Finder ratings. Run once in the Supabase SQL editor.
-- One row = one "useful" vote from one browser (random id kept in that browser).
create table if not exists public.votes (
  id         bigint generated always as identity primary key,
  target     text not null check (target ~ '^[a-z0-9._/-]{1,100}$'),
  voter      uuid not null,
  created_at timestamptz not null default now(),
  unique (target, voter)
);

-- Lock the table: the public (anon) key can never read or write it directly.
alter table public.votes enable row level security;
revoke all on public.votes from anon, authenticated;

-- The only two doors: cast/remove one vote, and read the totals.
create or replace function public.cast_vote(p_target text, p_voter uuid)
returns void language plpgsql security definer set search_path = public as $$
begin
  if p_target !~ '^[a-z0-9._/-]{1,100}$' then raise exception 'bad target'; end if;
  if (select count(*) from votes where voter = p_voter) >= 60 then return; end if;
  insert into votes(target, voter) values (p_target, p_voter) on conflict do nothing;
end $$;

create or replace function public.remove_vote(p_target text, p_voter uuid)
returns void language sql security definer set search_path = public as $$
  delete from votes where target = p_target and voter = p_voter;
$$;

create or replace function public.get_counts()
returns table(target text, n bigint) language sql stable security definer set search_path = public as $$
  select target, count(*) from votes group by target order by 2 desc limit 5000;
$$;

revoke execute on function public.cast_vote(text, uuid), public.remove_vote(text, uuid), public.get_counts() from public;
grant  execute on function public.cast_vote(text, uuid), public.remove_vote(text, uuid), public.get_counts() to anon;
