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
