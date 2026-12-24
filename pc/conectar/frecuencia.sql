-- PROPUESTA, SIN APLICAR. Lo que hace falta en el servidor de Frecuencia para enchufar la cuenta en Onda.
-- No toca ninguna tabla que ya exista. Revisar los nombres marcados con «REVISAR» antes de correrlo.

create table if not exists public.onda_equipos (
  id uuid primary key,
  dueno uuid not null default auth.uid() references auth.users (id) on delete cascade,
  nombre text not null check (char_length(nombre) between 1 and 60),
  modelo text not null default '' check (char_length(modelo) <= 80),
  tipo text not null default 'pc' check (tipo in ('pc', 'celular')),
  visto timestamptz not null default now()
);
create index if not exists onda_equipos_dueno on public.onda_equipos (dueno, visto desc);
alter table public.onda_equipos enable row level security;
create policy "sus equipos" on public.onda_equipos for all to authenticated
  using (dueno = (select auth.uid())) with check (dueno = (select auth.uid()));

create table if not exists public.onda_ajustes (
  dueno uuid primary key default auth.uid() references auth.users (id) on delete cascade,
  paquete jsonb not null check (pg_column_size(paquete) < 65536),
  cambio timestamptz not null default now()
);
alter table public.onda_ajustes enable row level security;
create policy "sus ajustes" on public.onda_ajustes for all to authenticated
  using (dueno = (select auth.uid())) with check (dueno = (select auth.uid()));

create or replace function public.onda_toca() returns trigger language plpgsql set search_path = '' as $$
begin
  if tg_table_name = 'onda_equipos' then new.visto := now(); else new.cambio := now(); end if;
  return new;
end $$;
create trigger onda_equipos_toca before insert or update on public.onda_equipos for each row execute function public.onda_toca();
create trigger onda_ajustes_toca before insert or update on public.onda_ajustes for each row execute function public.onda_toca();

-- REVISAR: «perfiles», «nombre», «usuario» y «foto» son nombres supuestos; poner los de Frecuencia.
create or replace function public.onda_perfil() returns json language sql stable security invoker set search_path = '' as $$
  select json_build_object('nombre', p.nombre, 'usuario', p.usuario, 'foto', p.foto) from public.perfiles p where p.id = (select auth.uid())
$$;
revoke all on function public.onda_perfil() from public, anon;
grant execute on function public.onda_perfil() to authenticated;
