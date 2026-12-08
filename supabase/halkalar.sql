-- Me First · Halkalar (ilgi halkaları: kitap kulübü, sabah koşucuları, pati sahipleri…)
-- Supabase > SQL Editor'e yapıştırıp bir kez "Run" de. Tekrar çalıştırmak zararsızdır.
-- Önce Sahaf ve Yol arkadaşı SQL'leri çalışmış olmalı (engelleme ve kısıtlama ortaktır).
-- Tablolara uygulamadan doğrudan erişim yok; her şey aşağıdaki güvenli fonksiyonlardan geçer.

create table if not exists halka_members(
  halka text not null check (char_length(halka) between 2 and 20),
  user_id uuid not null references auth.users on delete cascade,
  seen timestamptz not null default now(),
  created_at timestamptz not null default now(),
  primary key(halka, user_id));
create index if not exists halka_mem_user on halka_members(user_id);

create table if not exists halka_msgs(
  id bigint generated always as identity primary key,
  halka text not null check (char_length(halka) between 2 and 20),
  user_id uuid not null references auth.users on delete cascade,
  body text not null check (char_length(body) between 1 and 600),
  sys boolean not null default false,
  hidden boolean not null default false,
  reports int not null default 0,
  created_at timestamptz not null default now());
create index if not exists halka_msgs_h on halka_msgs(halka, id);
create index if not exists halka_msgs_user on halka_msgs(user_id, created_at desc);

create table if not exists halka_reports(
  id bigint generated always as identity primary key,
  user_id uuid not null references auth.users on delete cascade,
  msg_id bigint not null references halka_msgs on delete cascade,
  reason text not null default '' check (char_length(reason) <= 200),
  created_at timestamptz not null default now(),
  unique(user_id, msg_id));

alter table halka_members enable row level security;
alter table halka_msgs enable row level security;
alter table halka_reports enable row level security;
revoke all on halka_members, halka_msgs, halka_reports from anon, authenticated;

-- Geçerli halkalar (uygulamadaki listeyle aynı). Kadınlara özel olanlar ikinci listede.
create or replace function halka_ok(h text) returns boolean language sql immutable as $$
  select h = any(array['kitap','kosu','pati','film','doga','mutfak','yildiz','foto','anne','kizkiza']); $$;
create or replace function halka_kadin(h text) returns boolean language sql immutable as $$
  select h = any(array['anne','kizkiza']); $$;

create or replace function halka_in(h text, u uuid) returns boolean
language sql stable security definer set search_path = public as $$
  select exists(select 1 from halka_members where halka = h and user_id = u); $$;

-- Liste: her halkada kaç kişi var, ben üye miyim, okunmamış ve son mesaj (son mesaj sadece üyeye)
create or replace function halka_list() returns json
language plpgsql stable security definer set search_path = public as $$
declare u uuid := auth.uid();
begin
  return coalesce((select json_object_agg(h, x) from (
    select h, json_build_object(
      'n', (select count(*) from halka_members m where m.halka = h)::int,
      'in', u is not null and halka_in(h, u),
      'at', (select max(y.created_at) from halka_msgs y where y.halka = h and not y.hidden and not y.sys),
      'unread', case when u is not null and halka_in(h, u) then (select count(*) from halka_msgs y where y.halka = h and not y.hidden and y.user_id <> u
          and y.created_at > (select m.seen from halka_members m where m.halka = h and m.user_id = u) and not sahaf_blocked(u, y.user_id))::int else 0 end,
      'last', case when u is not null and halka_in(h, u) then (select json_build_object('body', y.body, 'sys', y.sys, 'mine', y.user_id = u, 'name', coalesce(p.name, 'Me First'))
          from halka_msgs y left join profiles p on p.id = y.user_id where y.halka = h and not y.hidden and not sahaf_blocked(u, y.user_id) order by y.id desc limit 1) end) as x
    from unnest(array['kitap','kosu','pati','film','doga','mutfak','yildiz','foto','anne','kizkiza']) h) t), '{}'::json);
end $$;

-- Katıl (kadınlara özel halkalarda kişinin kendi beyanı p_cins = 'k' olmalı)
create or replace function halka_join(p_h text, p_cins text default '') returns boolean
language plpgsql security definer set search_path = public as $$
declare u uuid := yol_me();
begin
  if not halka_ok(p_h) then raise exception 'halka yok'; end if;
  if halka_kadin(p_h) and coalesce(p_cins, '') <> 'k' then raise exception 'kadinlara ozel'; end if;
  if halka_in(p_h, u) then return true; end if;
  if (select count(*) from halka_members where user_id = u) >= 10 then raise exception 'cok halka'; end if;
  insert into halka_members(halka, user_id) values (p_h, u) on conflict do nothing;
  insert into halka_msgs(halka, user_id, body, sys) values (p_h, u, 'katildi', true);
  return true;
end $$;

create or replace function halka_leave(p_h text) returns boolean
language plpgsql security definer set search_path = public as $$
declare u uuid := auth.uid(); n int;
begin
  if u is null then return false; end if;
  delete from halka_members where halka = p_h and user_id = u;
  get diagnostics n = row_count;
  if n > 0 then insert into halka_msgs(halka, user_id, body, sys) values (p_h, u, 'ayrildi', true); end if;
  return true;
end $$;

-- Halka sayfası: üyeler (ilk 30) + mesajlar (sadece üyeye). Okundu işaretler.
create or replace function halka_thread(p_h text, p_after bigint default 0) returns json
language plpgsql security definer set search_path = public as $$
declare u uuid := auth.uid(); ins boolean; o json;
begin
  if not halka_ok(p_h) then return null; end if;
  ins := u is not null and halka_in(p_h, u);
  if ins then update halka_members set seen = now() where halka = p_h and user_id = u; end if;
  select json_build_object('h', p_h, 'in', ins,
    'n', (select count(*) from halka_members where halka = p_h)::int,
    'members', coalesce((select json_agg(x) from (
        select coalesce(p.name, 'Me First') as name, p.avatar from halka_members m left join profiles p on p.id = m.user_id
        where m.halka = p_h and not (u is not null and sahaf_blocked(u, m.user_id)) order by m.created_at desc limit 30) x), '[]'::json),
    'msgs', case when ins then coalesce((select json_agg(m order by m.id) from (
        select y.id, y.body, y.sys, y.user_id = u as mine, y.user_id as uid, y.created_at, coalesce(p.name, 'Me First') as name, p.avatar
        from halka_msgs y left join profiles p on p.id = y.user_id
        where y.halka = p_h and not y.hidden and y.id > coalesce(p_after, 0) and not sahaf_blocked(u, y.user_id)
        order by y.id desc limit 200) m), '[]'::json) else '[]'::json end)
  into o;
  return o;
end $$;

create or replace function halka_send(p_h text, p_body text) returns bigint
language plpgsql security definer set search_path = public as $$
declare u uuid := yol_me(); b text := btrim(coalesce(p_body, '')); i bigint;
begin
  if not halka_in(p_h, u) then raise exception 'halkada degilsin'; end if;
  if char_length(b) < 1 then raise exception 'mesaj bos'; end if;
  if (select count(*) from halka_msgs where user_id = u and created_at > now() - interval '1 minute') >= 15 then raise exception 'yavas'; end if;
  insert into halka_msgs(halka, user_id, body) values (p_h, u, left(b, 600)) returning id into i;
  update halka_members set seen = now() where halka = p_h and user_id = u;
  return i;
end $$;

create or replace function halka_del(p_id bigint) returns boolean
language plpgsql security definer set search_path = public as $$
begin
  delete from halka_msgs where id = p_id and user_id = auth.uid() and not sys;
  return found;
end $$;

-- Şikâyet: 3 şikâyet alan mesaj otomatik gizlenir
create or replace function halka_report(p_id bigint, p_reason text default '') returns boolean
language plpgsql security definer set search_path = public as $$
declare u uuid := auth.uid(); n int;
begin
  if u is null or p_id is null then return false; end if;
  insert into halka_reports(user_id, msg_id, reason) values (u, p_id, left(coalesce(p_reason, ''), 200)) on conflict do nothing;
  get diagnostics n = row_count;
  if n > 0 then update halka_msgs set reports = reports + 1, hidden = hidden or reports + 1 >= 3 where id = p_id; end if;
  return true;
end $$;

-- Rozet: üye olduğum halkalarda okunmamış mesaj
create or replace function halka_badge() returns json
language sql stable security definer set search_path = public as $$
  select json_build_object('unread', (select count(*) from halka_members m join halka_msgs y on y.halka = m.halka
     where m.user_id = auth.uid() and y.user_id <> auth.uid() and not y.hidden and not y.sys and y.created_at > m.seen
       and not sahaf_blocked(auth.uid(), y.user_id))::int);
$$;

-- Yönetim: şikâyet alan mesajlar
create or replace function admin_halka() returns json
language plpgsql stable security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'yetki yok'; end if;
  return coalesce((select json_agg(t) from (
    select y.id, y.halka, y.user_id, y.body, y.hidden, y.reports, y.created_at, coalesce(p.name, 'Me First') as name,
      (select json_agg(x.reason) from halka_reports x where x.msg_id = y.id and x.reason <> '') as reasons
    from halka_msgs y left join profiles p on p.id = y.user_id where y.reports > 0
    order by y.hidden asc, y.reports desc, y.created_at desc limit 100) t), '[]'::json);
end $$;

create or replace function admin_halka_act(p_id bigint, p_act text) returns boolean
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'yetki yok'; end if;
  if p_act = 'hide' then update halka_msgs set hidden = true where id = p_id;
  elsif p_act = 'restore' then delete from halka_reports where msg_id = p_id; update halka_msgs set hidden = false, reports = 0 where id = p_id;
  elsif p_act = 'delete' then delete from halka_msgs where id = p_id;
  else return false; end if;
  return true;
end $$;

revoke all on function halka_in(text,uuid), halka_list(), halka_join(text,text), halka_leave(text), halka_thread(text,bigint),
  halka_send(text,text), halka_del(bigint), halka_report(bigint,text), halka_badge(), admin_halka(), admin_halka_act(bigint,text) from public, anon;
grant execute on function halka_list(), halka_join(text,text), halka_leave(text), halka_thread(text,bigint),
  halka_send(text,text), halka_del(bigint), halka_report(bigint,text), halka_badge(), admin_halka(), admin_halka_act(bigint,text) to authenticated;
