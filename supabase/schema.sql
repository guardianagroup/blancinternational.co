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
-- Blanc International · apoyos de «¿Cómo se arregla?» y compromisos de La Gran Colombia
-- Un apoyo por teléfono y por cosa apoyada. No se guarda nombre, correo, cédula ni teléfono:
-- solo qué se apoya y un código al azar que crea el teléfono del lector.
-- Contra abusos se usa una huella cifrada de la conexión que cambia cada día (con una clave
-- al azar que se borra al día siguiente) y que se borra sola a las 24 horas. Así nadie puede
-- saber después quién apoyó qué (las opiniones políticas son datos sensibles, Ley 1581 de 2012).
-- No tiene valor legal: es una medición de qué cambios pide más la gente.
create table if not exists public.votes (
  item text not null check (item ~ '^[a-z0-9-]{1,80}$'),
  device text not null check (device ~ '^[a-z0-9]{16,40}$'),
  created_at timestamptz not null default now(),
  primary key (item, device)
);
alter table public.votes enable row level security;
revoke all on public.votes from anon, authenticated;

create table if not exists public.vote_limits (
  ip_hash text not null,
  item text not null,
  created_at timestamptz not null default now()
);
create index if not exists vote_limits_ip_created on public.vote_limits (ip_hash, created_at);
alter table public.vote_limits enable row level security;
revoke all on public.vote_limits from anon, authenticated;

create table if not exists public.vote_salt (
  day date primary key,
  salt text not null
);
alter table public.vote_salt enable row level security;
revoke all on public.vote_salt from anon, authenticated;

-- 10 dic. 2026 (pedido del dueño: «pude firmar dos veces desde el mismo móvil»). Safari, la app instalada
-- y los navegadores de WhatsApp o Instagram guardan sus datos por separado, así que un mismo teléfono
-- podía contar dos compromisos. Ahora, para el compromiso de firmar (lgc-compromiso), si desde la misma
-- conexión y el mismo tipo de teléfono ya se contó uno en las últimas 24 horas, se pregunta antes de
-- contar otro («¿Eres otra persona?»): no se bloquea a nadie, porque una familia o un operador móvil
-- comparten conexión. No se guarda nada nuevo sobre nadie: la huella va cifrada con la clave del día
-- y se borra sola a las 24 horas, como la de siempre.
alter table public.vote_limits add column if not exists ua_hash text;
drop function if exists public.cast_vote(text, text);
create or replace function public.cast_vote(p_item text, p_device text, p_confirm boolean default false)
returns integer
language plpgsql
security definer
set search_path = public
as $$
declare
  v_hdr json;
  v_ip text;
  v_ua text;
  v_salt text;
  v_hash text;
  v_ua_hash text;
  v_n int;
begin
  if p_item !~ '^[a-z0-9-]{1,80}$' then raise exception 'item'; end if;
  if p_device !~ '^[a-z0-9]{16,40}$' then raise exception 'device'; end if;
  begin
    v_hdr := current_setting('request.headers', true)::json;
  exception when others then v_hdr := null;
  end;
  v_ip := coalesce(nullif(split_part(v_hdr->>'x-forwarded-for', ',', 1), ''), v_hdr->>'cf-connecting-ip', 'desconocida');
  -- Del navegador solo se mira el tipo de teléfono y su sistema (no el navegador):
  -- así Safari, la app instalada y el navegador de WhatsApp cuentan como el mismo teléfono.
  v_ua := coalesce(substring(coalesce(v_hdr->>'user-agent', '') from '(iPhone OS [0-9_]+|CPU OS [0-9_]+|Android [^;)]*(?:;[^;)]*)?|Windows NT [0-9.]+|Mac OS X [0-9_.]+|CrOS|Linux)'), 'otro');

  -- Clave del día: se crea al azar y la de días anteriores se borra.
  delete from vote_salt where day < current_date;
  insert into vote_salt (day, salt) values (current_date, md5(random()::text || clock_timestamp()::text))
  on conflict (day) do nothing;
  select salt into v_salt from vote_salt where day = current_date;
  v_hash := md5(v_ip || ':' || v_salt);
  v_ua_hash := md5(v_ip || '|' || v_ua || '|' || v_salt);

  -- Las huellas de más de 24 horas se borran.
  delete from vote_limits where created_at < now() - interval '1 day';

  -- Muchas personas comparten conexión (un barrio, una empresa, un operador móvil):
  -- se permiten varios apoyos por conexión, pero con tope para frenar abusos.
  select count(*) into v_n from vote_limits where ip_hash = v_hash and item = p_item;
  if v_n >= 30 then raise exception 'rapido'; end if;
  select count(*) into v_n from vote_limits where ip_hash = v_hash and created_at > now() - interval '1 hour';
  if v_n >= 120 then raise exception 'rapido'; end if;

  -- El compromiso de firmar: si este teléfono (misma conexión y mismo tipo de teléfono) ya lo contó hoy
  -- desde otro navegador, se pregunta antes de contar otro.
  if p_item = 'lgc-compromiso' and not coalesce(p_confirm, false)
     and not exists (select 1 from votes where item = p_item and device = p_device)
     and exists (select 1 from vote_limits where item = p_item and ua_hash = v_ua_hash) then
    raise exception 'repetido';
  end if;

  insert into votes (item, device) values (p_item, p_device)
  on conflict (item, device) do nothing;
  if found then
    insert into vote_limits (ip_hash, item, ua_hash) values (v_hash, p_item, v_ua_hash);
  end if;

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

revoke all on function public.cast_vote(text, text, boolean) from public;
revoke all on function public.vote_counts() from public;
grant execute on function public.cast_vote(text, text, boolean) to anon, authenticated;
grant execute on function public.vote_counts() to anon, authenticated;
