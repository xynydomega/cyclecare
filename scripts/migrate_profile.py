import json
import os

import httpx

TOKEN = os.environ.get("SUPABASE_PAT", "")
REF = "ocpcvqhkzhrnnhsileyi"

SQL = r"""
ALTER TABLE public.reproductive_profiles
  ADD COLUMN IF NOT EXISTS date_of_birth DATE,
  ADD COLUMN IF NOT EXISTS menstrual_status TEXT,
  ADD COLUMN IF NOT EXISTS menarche_age INTEGER,
  ADD COLUMN IF NOT EXISTS usual_cycle_length INTEGER,
  ADD COLUMN IF NOT EXISTS usual_bleeding_duration INTEGER,
  ADD COLUMN IF NOT EXISTS last_period_start DATE,
  ADD COLUMN IF NOT EXISTS last_period_end DATE,
  ADD COLUMN IF NOT EXISTS last_period_remembered BOOLEAN DEFAULT TRUE,
  ADD COLUMN IF NOT EXISTS pregnancies INTEGER,
  ADD COLUMN IF NOT EXISTS live_births INTEGER,
  ADD COLUMN IF NOT EXISTS miscarriages INTEGER,
  ADD COLUMN IF NOT EXISTS terminations INTEGER,
  ADD COLUMN IF NOT EXISTS last_pregnancy_outcome_date DATE,
  ADD COLUMN IF NOT EXISTS pregnant_or_postpartum TEXT,
  ADD COLUMN IF NOT EXISTS main_goal TEXT,
  ADD COLUMN IF NOT EXISTS other_goal TEXT,
  ADD COLUMN IF NOT EXISTS onboarding_completed BOOLEAN DEFAULT FALSE;

CREATE TABLE IF NOT EXISTS public.profile_medications (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  kind TEXT NOT NULL DEFAULT 'conventional'
    CHECK (kind IN ('conventional', 'herbal')),
  components TEXT,
  start_date DATE,
  end_date DATE,
  status TEXT NOT NULL DEFAULT 'using'
    CHECK (status IN ('using', 'discontinued')),
  verification TEXT NOT NULL DEFAULT 'not_applicable'
    CHECK (verification IN ('not_applicable', 'not_verified', 'verified')),
  dosage_status TEXT CHECK (dosage_status IN ('incomplete', 'completed')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS public.profile_contraceptives (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  method TEXT NOT NULL,
  start_date DATE,
  last_used DATE,
  remember_dates BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

ALTER TABLE public.profile_medications ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.profile_contraceptives ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS "Users can access their own medications" ON public.profile_medications;
CREATE POLICY "Users can access their own medications"
  ON public.profile_medications
  USING ((SELECT auth.uid()) = user_id)
  WITH CHECK ((SELECT auth.uid()) = user_id);

DROP POLICY IF EXISTS "Users can access their own contraceptives" ON public.profile_contraceptives;
CREATE POLICY "Users can access their own contraceptives"
  ON public.profile_contraceptives
  USING ((SELECT auth.uid()) = user_id)
  WITH CHECK ((SELECT auth.uid()) = user_id);

CREATE INDEX IF NOT EXISTS idx_profile_medications_user
  ON public.profile_medications(user_id);
CREATE INDEX IF NOT EXISTS idx_profile_contraceptives_user
  ON public.profile_contraceptives(user_id);

CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS TRIGGER
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = ''
AS $$
BEGIN
  INSERT INTO public.user_profiles (user_id, username)
  VALUES (
    new.id,
    NULLIF(COALESCE(new.raw_user_meta_data ->> 'username', ''), '')
  );
  INSERT INTO public.reproductive_profiles (user_id) VALUES (new.id);
  INSERT INTO public.cycle_settings (user_id) VALUES (new.id);
  RETURN new;
END;
$$;

-- Keep a single bootstrap trigger. If the project already has
-- handle_new_cyclecare_user, do not add a second trigger.
DROP TRIGGER IF EXISTS on_auth_user_created ON auth.users;
DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM pg_trigger
    WHERE tgrelid = 'auth.users'::regclass
      AND NOT tgisinternal
      AND tgname = 'on_auth_user_created_cyclecare'
  ) THEN
    CREATE TRIGGER on_auth_user_created
      AFTER INSERT ON auth.users
      FOR EACH ROW EXECUTE FUNCTION public.handle_new_user();
  END IF;
END $$;
"""


def main():
    if not TOKEN:
        raise SystemExit("Set SUPABASE_PAT in the environment")
    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json",
    }
    url = f"https://api.supabase.com/v1/projects/{REF}/database/query"
    r = httpx.post(url, headers=headers, json={"query": SQL}, timeout=60)
    print("status:", r.status_code)
    print(json.dumps(r.json(), indent=2)[:3000])


if __name__ == "__main__":
    main()
