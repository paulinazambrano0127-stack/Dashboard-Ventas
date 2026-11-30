-- =========================================================
-- Esquema del Dashboard de Ventas
-- Ejecutar en Supabase: SQL Editor > New query > pegar > Run
-- =========================================================

create table if not exists public.ventas (
    id              bigint generated always as identity primary key,
    user_id         uuid not null default auth.uid() references auth.users (id) on delete cascade,
    fecha           date not null,
    producto        text not null,
    categoria       text not null,
    region          text not null,
    cantidad        integer not null check (cantidad > 0),
    precio_unitario numeric(10, 2) not null check (precio_unitario >= 0),
    created_at      timestamptz not null default now()
);

create index if not exists ventas_user_fecha_idx on public.ventas (user_id, fecha);

-- ---------------------------------------------------------
-- Row Level Security: cada usuario solo ve y modifica SUS ventas
-- ---------------------------------------------------------
alter table public.ventas enable row level security;

drop policy if exists "ver mis ventas" on public.ventas;
create policy "ver mis ventas"
    on public.ventas for select
    to authenticated
    using ((select auth.uid()) = user_id);

drop policy if exists "insertar mis ventas" on public.ventas;
create policy "insertar mis ventas"
    on public.ventas for insert
    to authenticated
    with check ((select auth.uid()) = user_id);

drop policy if exists "borrar mis ventas" on public.ventas;
create policy "borrar mis ventas"
    on public.ventas for delete
    to authenticated
    using ((select auth.uid()) = user_id);
