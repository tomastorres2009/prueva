-- YA APLICADO el 25 de diciembre de 2026 (migracion onda_ajustes_de_la_cuenta). No toca ninguna tabla que existiera.
create table public.onda_ajustes (
  dueno uuid primary key default auth.uid() references auth.users (id) on delete cascade,
  paquete jsonb not null check (jsonb_typeof(paquete) = 'object' and octet_length(paquete::text) < 65536),
  cambio timestamptz not null default now()
);
alter table public.onda_ajustes enable row level security;
revoke all on table public.onda_ajustes from public, anon, authenticated;
grant select, insert, update, delete on table public.onda_ajustes to authenticated;
create policy "sus ajustes de onda" on public.onda_ajustes for all to authenticated
  using (dueno = (select auth.uid()) and (select public.cuenta_activa()))
  with check (dueno = (select auth.uid()) and (select public.cuenta_activa()));
create policy sin_recuperacion_pendiente on public.onda_ajustes as restrictive for all to authenticated
  using ((select not public.recuperacion_bloquea())) with check ((select not public.recuperacion_bloquea()));

create function public.tg_onda_ajustes_cambio() returns trigger language plpgsql set search_path = '' as $$
begin new.cambio := now(); return new; end $$;
revoke all on function public.tg_onda_ajustes_cambio() from public, anon, authenticated;
create trigger onda_ajustes_cambio before insert or update on public.onda_ajustes for each row execute function public.tg_onda_ajustes_cambio();

create function public.onda_perfil() returns json language sql stable security invoker set search_path = '' as $$
  select json_build_object('nombre', p.name, 'usuario', p.username, 'foto', p.avatar_url, 'activa', public.cuenta_activa())
  from public.profiles p where p.id = (select auth.uid())::text
$$;
revoke all on function public.onda_perfil() from public, anon;
grant execute on function public.onda_perfil() to authenticated;
