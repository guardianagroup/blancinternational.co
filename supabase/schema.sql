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


-- ---------------------------------------------------------------------------
-- Blanc International · apoyos de «¿Cómo se arregla?»
-- Un apoyo por dispositivo y por cambio. No se guarda nombre, correo ni cédula:
-- solo el identificador del cambio, un código al azar del dispositivo y una
-- huella técnica anónima de la conexión para frenar abusos.
-- No tiene valor legal: es una medición de qué cambios pide más la gente.
create table if not exists public.votes (
  item text not null check (item ~ '^[a-z0-9-]{1,80}$'),
  device text not null check (device ~ '^[a-z0-9]{16,40}$'),
  ip_hash text not null,
  created_at timestamptz not null default now(),
  primary key (item, device)
);
create index if not exists votes_ip_created on public.votes (ip_hash, created_at);

alter table public.votes enable row level security;
revoke all on public.votes from anon, authenticated;

create or replace function public.cast_vote(p_item text, p_device text)
returns integer
language plpgsql
security definer
set search_path = public
as $$
declare
  v_hdr json;
  v_ip text;
  v_hash text;
  v_n int;
begin
  if p_item !~ '^[a-z0-9-]{1,80}$' then raise exception 'item'; end if;
  if p_device !~ '^[a-z0-9]{16,40}$' then raise exception 'device'; end if;
  begin
    v_hdr := current_setting('request.headers', true)::json;
  exception when others then v_hdr := null;
  end;
  v_ip := coalesce(split_part(v_hdr->>'x-forwarded-for', ',', 1), v_hdr->>'cf-connecting-ip', 'desconocida');
  v_hash := md5(v_ip || ':blanc:votos:2026');

  -- Muchas personas comparten conexión (un barrio, una empresa, un operador móvil):
  -- se permiten varios apoyos por conexión, pero con tope para frenar abusos.
  select count(*) into v_n from votes where ip_hash = v_hash and item = p_item and created_at > now() - interval '1 day';
  if v_n >= 30 then raise exception 'rapido'; end if;
  select count(*) into v_n from votes where ip_hash = v_hash and created_at > now() - interval '1 hour';
  if v_n >= 120 then raise exception 'rapido'; end if;

  insert into votes (item, device, ip_hash) values (p_item, p_device, v_hash)
  on conflict (item, device) do nothing;

  select count(*) into v_n from votes where item = p_item;
  return v_n;
end;
$$;

create or replace function public.vote_counts()
returns table (item text, n bigint)
language sql
stable
security definer
set search_path = public
as $$
  select v.item, count(*) from votes v group by v.item;
$$;

revoke all on function public.cast_vote(text, text) from public;
revoke all on function public.vote_counts() from public;
grant execute on function public.cast_vote(text, text) to anon, authenticated;
grant execute on function public.vote_counts() to anon, authenticated;
