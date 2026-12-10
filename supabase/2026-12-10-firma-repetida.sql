-- Pegar en Supabase → SQL Editor → Run. Cambio del 10 dic. 2026: un teléfono ya no cuenta dos compromisos sin preguntar.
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
revoke all on function public.cast_vote(text, text, boolean) from public;
grant execute on function public.cast_vote(text, text, boolean) to anon, authenticated;
notify pgrst, 'reload schema';
