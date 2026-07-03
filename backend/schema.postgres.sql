-- PostgreSQL schema for the Personal Fitness OS MVP.
-- The current local service uses SQLite for dependency-free development; this file mirrors the same core tables for Neon.

create extension if not exists pgcrypto;

create table if not exists users (
  id uuid primary key default gen_random_uuid(),
  email text not null unique,
  password_hash text not null,
  display_name text not null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  deleted_at timestamptz
);

create table if not exists auth_tokens (
  token text primary key,
  user_id uuid not null references users(id),
  token_type text not null,
  created_at timestamptz not null default now()
);

create table if not exists user_profiles (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null unique references users(id),
  gender text,
  age integer,
  height_cm numeric,
  timezone text,
  weight_unit text,
  length_unit text,
  notes text,
  updated_at timestamptz
);

create table if not exists fitness_goals (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references users(id),
  goal_type text not null,
  target_value numeric,
  current_start_value numeric,
  target_date date,
  is_active boolean not null default true,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists food_items (
  id uuid primary key default gen_random_uuid(),
  user_id uuid references users(id),
  name text not null,
  category text,
  default_unit text,
  calories_per_unit numeric,
  protein_g numeric,
  carbs_g numeric,
  fat_g numeric
);

create table if not exists routine_templates (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references users(id),
  name text not null,
  starts_on_weekday text not null,
  is_active boolean not null default false,
  version integer not null default 1,
  notes text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists routine_days (
  id uuid primary key default gen_random_uuid(),
  routine_template_id uuid not null references routine_templates(id),
  weekday text not null,
  focus text not null,
  intensity_level text not null,
  sort_order integer not null
);

create table if not exists routine_exercises (
  id uuid primary key default gen_random_uuid(),
  routine_day_id uuid not null references routine_days(id),
  order_index integer not null,
  exercise_name text not null,
  category text not null,
  planned_sets text,
  planned_reps text,
  planned_duration_min text,
  notes text,
  source_type text not null
);

create table if not exists workout_sessions (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references users(id),
  routine_day_id uuid references routine_days(id),
  session_date date not null,
  focus text,
  status text not null,
  started_at timestamptz,
  completed_at timestamptz,
  notes text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique(user_id, session_date)
);

create table if not exists exercise_logs (
  id uuid primary key default gen_random_uuid(),
  workout_session_id uuid not null references workout_sessions(id),
  routine_exercise_id uuid references routine_exercises(id),
  exercise_name text not null,
  status text not null,
  actual_sets integer,
  actual_reps text,
  actual_weight_kg numeric,
  actual_duration_min numeric,
  skip_reason text,
  notes text
);

create table if not exists meal_templates (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references users(id),
  meal_type text not null,
  name text not null,
  planned_time time,
  is_active boolean not null default true,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists meal_template_items (
  id uuid primary key default gen_random_uuid(),
  meal_template_id uuid not null references meal_templates(id),
  food_item_id uuid references food_items(id),
  custom_name text,
  quantity numeric,
  unit text
);

create table if not exists meal_logs (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references users(id),
  log_date date not null,
  meal_type text not null,
  meal_time time,
  notes text,
  photo_url text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists meal_log_items (
  id uuid primary key default gen_random_uuid(),
  meal_log_id uuid not null references meal_logs(id),
  food_item_id uuid references food_items(id),
  custom_name text,
  quantity numeric,
  unit text,
  calories_est numeric,
  protein_est numeric
);

create table if not exists cardio_logs (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references users(id),
  workout_session_id uuid references workout_sessions(id),
  log_date date not null,
  cardio_type text not null,
  duration_min numeric,
  distance_km numeric,
  speed_kmh numeric,
  incline numeric,
  resistance numeric,
  rpm numeric,
  intensity_level text,
  notes text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists body_metric_logs (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references users(id),
  log_date date not null,
  weight_kg numeric,
  waist_navel_in numeric,
  waist_narrowest_in numeric,
  chest_in numeric,
  arm_in numeric,
  thigh_in numeric,
  notes text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique(user_id, log_date)
);

create table if not exists progress_photos (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references users(id),
  log_date date not null,
  photo_type text not null,
  file_url text not null,
  thumbnail_url text,
  notes text
);

create table if not exists daily_checkins (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references users(id),
  log_date date not null,
  sleep_hours numeric,
  energy_score integer,
  mood_score integer,
  hunger_score integer,
  pain_score integer,
  notes text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique(user_id, log_date)
);

create index if not exists idx_meal_logs_user_date on meal_logs(user_id, log_date);
create index if not exists idx_workout_sessions_user_date on workout_sessions(user_id, session_date);
create index if not exists idx_cardio_logs_user_created on cardio_logs(user_id, created_at);
create index if not exists idx_routine_days_template_weekday on routine_days(routine_template_id, weekday);
create index if not exists idx_exercise_logs_session on exercise_logs(workout_session_id);
