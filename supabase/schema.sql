-- Blanc International · comentarios
-- Cualquiera comenta sin registro. Lectura pública solo de comentarios aprobados.
-- Las escrituras pasan por funciones con límites anti-spam.

create table if not exists public.comments (
  id uuid primary key default gen_random_uuid(),
  slug text not null check (char_length(slug) between 1 and 200),
  parent_id uuid references public.comments(id) on delete cascade,
  name text not null check (char_length(name) between 2 and 60),
  body text not null check (char_length(body) between 3 and 2000),
  created_at timestamptz not null default now(),
  approved boolean not null default true,
  reports integer not null default 0,
  ip_hash text
);
create index if not exists comments_slug_created on public.comments (slug, created_at);
create index if not exists comments_ip_created on public.comments (ip_hash, created_at);

alter table public.comments enable row level security;
drop policy if exists "leer aprobados" on public.comments;
create policy "leer aprobados" on public.comments for select to anon, authenticated using (approved);

revoke all on public.comments from anon, authenticated;
grant select (id, slug, parent_id, name, body, created_at, approved) on public.comments to anon, authenticated;

create or replace function public.post_comment(p_slug text, p_name text, p_body text, p_parent uuid default null)
returns text
language plpgsql
security definer
set search_path = public
as $$
declare
  v_hdr json;
  v_ip text;
  v_hash text;
  v_n int;
  v_ok boolean := true;
  v_low text;
  v_bad text[] := array['hijueputa','hijo de puta','hp ','malparid','gonorrea','pirobo','careverga','carechimba','hijueperra','mamaguevo','marica ','maricon','maricón','puta ','perra ','zorra ','sapa ','te voy a matar','lo voy a matar'];
  w text;
begin
  begin
    v_hdr := current_setting('request.headers', true)::json;
  exception when others then v_hdr := null;
  end;
  v_ip := coalesce(split_part(v_hdr->>'x-forwarded-for', ',', 1), v_hdr->>'cf-connecting-ip', 'desconocida');
  v_hash := md5(v_ip || ':blanc:2026');

  select count(*) into v_n from comments where ip_hash = v_hash and created_at > now() - interval '30 seconds';
  if v_n > 0 then raise exception 'rapido'; end if;
  select count(*) into v_n from comments where ip_hash = v_hash and created_at > now() - interval '1 hour';
  if v_n >= 20 then raise exception 'rapido'; end if;

  p_name := btrim(coalesce(p_name, ''));
  p_body := btrim(coalesce(p_body, ''));
  if char_length(p_name) < 2 or char_length(p_body) < 3 then raise exception 'vacio'; end if;
  if p_slug !~ '^[a-z0-9-]{1,200}$' then raise exception 'slug'; end if;
  if p_parent is not null and not exists (select 1 from comments where id = p_parent and slug = p_slug and parent_id is null) then
    raise exception 'padre';
  end if;

  v_low := ' ' || lower(p_body || ' ' || p_name) || ' ';
  foreach w in array v_bad loop
    if position(w in v_low) > 0 then v_ok := false; end if;
  end loop;
  if (select count(*) from regexp_matches(p_body, 'https?://', 'g')) > 2 then v_ok := false; end if;

  insert into comments (slug, parent_id, name, body, approved, ip_hash)
  values (p_slug, p_parent, left(p_name, 60), left(p_body, 2000), v_ok, v_hash);

  return case when v_ok then 'ok' else 'revision' end;
end;
$$;

create or replace function public.report_comment(p_id uuid)
returns void
language sql
security definer
set search_path = public
as $$
  update comments
     set reports = reports + 1,
         approved = case when reports + 1 >= 5 then false else approved end
   where id = p_id;
$$;

revoke all on function public.post_comment(text, text, text, uuid) from public;
revoke all on function public.report_comment(uuid) from public;
grant execute on function public.post_comment(text, text, text, uuid) to anon, authenticated;
grant execute on function public.report_comment(uuid) to anon, authenticated;
