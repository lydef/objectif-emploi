-- Base de l'appli Objectif emploi.
-- Une seule table : une ligne par document JSON (path = "<collection>/<id>", col = la collection).
-- À exécuter une fois dans un projet Supabase neuf (outil apply_migration du connecteur Supabase,
-- ou éditeur SQL du tableau de bord Supabase).

create table if not exists public.emploi_docs (
  path text primary key,
  col text not null,
  data jsonb not null default '{}'::jsonb,
  updated_at timestamptz not null default now()
);
create index if not exists emploi_docs_col_idx on public.emploi_docs (col);

create or replace function public.emploi_docs_touch() returns trigger
language plpgsql set search_path = '' as $$
begin new.updated_at = now(); return new; end $$;
drop trigger if exists emploi_docs_touch on public.emploi_docs;
create trigger emploi_docs_touch before update on public.emploi_docs
  for each row execute function public.emploi_docs_touch();

-- Qui peut lire et écrire : les adresses de connexion listées dans emploi_acces.
-- Cette table n'a aucune règle d'accès : l'appli ne peut ni la lire ni la modifier.
create table if not exists public.emploi_acces (email text primary key);
alter table public.emploi_acces enable row level security;

create or replace function public.emploi_autorise() returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (
    select 1 from public.emploi_acces a
    where lower(a.email) = lower(coalesce(auth.jwt() ->> 'email', ''))
  )
$$;
revoke all on function public.emploi_autorise() from public;
grant execute on function public.emploi_autorise() to authenticated;

alter table public.emploi_docs enable row level security;
drop policy if exists "lecture" on public.emploi_docs;
drop policy if exists "ajout" on public.emploi_docs;
drop policy if exists "modification" on public.emploi_docs;
drop policy if exists "suppression" on public.emploi_docs;
create policy "lecture" on public.emploi_docs for select to authenticated using (public.emploi_autorise());
create policy "ajout" on public.emploi_docs for insert to authenticated with check (public.emploi_autorise());
create policy "modification" on public.emploi_docs for update to authenticated using (public.emploi_autorise()) with check (public.emploi_autorise());
create policy "suppression" on public.emploi_docs for delete to authenticated using (public.emploi_autorise());

-- Mises à jour en direct dans l'appli
do $$ begin
  alter publication supabase_realtime add table public.emploi_docs;
exception when duplicate_object then null; end $$;

-- Ensuite (requête à part, avec la vraie adresse) :
-- insert into public.emploi_acces (email) values ('adresse.de.connexion@exemple.fr');
