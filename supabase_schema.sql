-- Supabase SQL Editor에서 한 번 실행하면 전 세계 통합 랭킹 테이블이 생성됩니다.
create table if not exists public.quiz_scores (
  id bigint generated always as identity primary key,
  game_id text not null check (game_id in ('1990s', '2000s', 'modern', 'choseong', 'gayotopten')),
  name text not null,
  level_id int not null default 1,
  score int not null check (score >= 0 and score <= 50),
  total int not null default 12,
  correct_time_sum double precision not null default 0,
  avg_time double precision not null default 99.99,
  created_at timestamptz not null default now()
);

create index if not exists quiz_scores_rank_idx
  on public.quiz_scores (game_id, score desc, avg_time asc, id asc);

alter table public.quiz_scores enable row level security;

create policy "Anyone can read quiz scores"
  on public.quiz_scores for select
  using (true);

create policy "Anyone can submit quiz scores"
  on public.quiz_scores for insert
  with check (char_length(name) <= 12 and score >= 0 and score <= total);

grant select, insert on public.quiz_scores to anon;
grant usage, select on all sequences in schema public to anon;
