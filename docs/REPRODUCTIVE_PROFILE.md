# CycleCare — Reproductive Profile & ICT Activation

## Overview

After account creation, the user completes a reproductive profile
onboarding. When enough data is present, the Intelligent Cycle
Tracker (ICT) activates and continuously calculates cycle day,
phase, and next estimated period from the profile + period logs.

Username comes from account creation. Profile completion is
separate from signup.

## Onboarding order (questions asked in this order)

### 1. Birth & age band

- Date of birth (age computed and shown on the profile card)
- Username: prefilled from account creation

### 2. Menstrual history  (asked BEFORE pregnancy — smart skip)

- Having periods
- Irregular periods
- Not yet started
- No period for three months
- Pregnant
- Breastfeeding
- Within 12 months of delivery
- Perimenopause
- After menopause

Smart fill for section 4:

| Menstrual history selection   | Pregnancy/postpartum section                    |
|-------------------------------|-------------------------------------------------|
| Pregnant                      | Auto: pregnant — skip counts/outcomes           |
| Breastfeeding / Within 12 mo  | Auto: postpartum — skip counts/outcomes         |
| Any other option              | Auto: not pregnant, not postpartum — skip       |
| (user can override)           | Full section shown only if they choose to edit  |

Goal: never ask pregnancy questions that the answer above
already determines.

### 3. Menarche & current menstrual status

- Age at first menstruation
- Usual cycle length (optional)
- Usual bleeding duration (optional)
- Current menstrual status:
  - First day of last menstruation (date)
  - Last day of last menstruation (date)
  - "I can't remember my last period" option

### 4. Pregnancy & postpartum (conditional — see smart fill)

- Pregnant / postpartum status (usually auto-filled)
- Number of pregnancies
- Live births
- Miscarriages
- Terminations — PRIVATE, skippable, shown with a privacy notice
- Date of last pregnancy outcome

### 5. Medication history

- Common conventional meds (pick any):
  iron, folic acid, vitamin D, metformin, antimalarials,
  antibiotics, ibuprofen/paracetamol, levothyroxine,
  antihypertensives, insulin, antihistamines, SSRIs,
  calcium, zinc, vitamin B12, aspirin, antifungals,
  other (text)
- Herbal drugs / supplements: free text (name + components)
- "Not on any drugs" (clears the rest)

### 6. Contraceptive methods (ever / currently)

- Combined pills, Injectable, Implants, Hormonal IUDs,
  Copper IUDs, Condoms, Withdrawal, Cycle beads or mucus
  methods, Emergency contraception

### 7. Contraception in the last three months

- Method name (if possible)
- Start date
- Last used
- "Can't remember" option available

### 8. Main goal

- Understand my symptoms
- Manage symptoms
- Avoid pregnancy
- Conceive
- Prepare for clinical visits
- Other (optional free text)

## Profile display (dashboard)

Profile card returns:

- Age + username (age hidden by default, eye toggle)
- Pregnancy status
- Age at first menstruation (eye toggle)
- Usual cycle length, usual bleeding duration,
  current menstrual status
- Contraceptive status: on contraceptives / not
- Used contraceptive methods — hidden by default,
  expandable (with start dates)
- Medication history (per drug):
  - name, start date
  - status: using | discontinued
  - last used (if discontinued)
  - verification: discontinued-not-verified |
    discontinued-verified (user must verify)
  - dosage: incomplete | completed
  - After a medication period elapses the user is
    notified and must verify discontinuation
  - Not all drugs need a medication period; status
    can flip to discontinued when the period ends
- Menstrual history (as recorded)

## ICT activation

ICT activates automatically when profile + logs contain:

- REQUIRED: first day of last menstruation (from section 3
  or a logged period)
- REQUIRED: usual cycle length (or cycle_settings.cycle_length)
- OPTIONAL (improves phase output): bleeding duration

Activation matrix:

| Data available                        | ICT state                            |
|---------------------------------------|--------------------------------------|
| Last period start + cycle length      | ACTIVE — full calculation            |
| Cycle length only                     | LIMITED — no cycle day anchor        |
| Nothing usable                        | INACTIVE — onboarding prompt         |

ICT reads from: `reproductive_profiles`, `cycle_settings`,
`period_logs`. Calculations run on request (no daily rows).
Estimated next period is never a confirmed period; the user
confirms a new period when it starts (`period_logs`).

## Dashboard GUI (Tkinter)

- Profile card: fields above, eye toggles, expandable sections
- ICT card: cycle day, phase, next estimated period,
  status (active/limited/inactive)
- Profile incomplete → CTA to finish onboarding

## Data model (extends existing Supabase tables)

`reproductive_profiles` (existing table — add columns):

- `date_of_birth DATE`
- `menstrual_status TEXT`
- `menarche_age INTEGER`
- `usual_cycle_length INTEGER`
- `usual_bleeding_duration INTEGER`
- `last_period_start DATE`
- `last_period_end DATE`
- `last_period_remembered BOOLEAN`
- `pregnancies INTEGER`, `live_births INTEGER`,
  `miscarriages INTEGER`, `terminations INTEGER`
- `last_pregnancy_outcome_date DATE`
- `pregnant_or_postpartum TEXT` (auto-filled + editable)
- `main_goal TEXT`
- `other_goal TEXT`
- `onboarding_completed BOOLEAN`
- `updated_at`

New tables:

- `profile_medications`:
  `user_id`, `name`, `kind` (conventional|herbal),
  `components TEXT`, `start_date`, `end_date`,
  `status` (using|discontinued),
  `verification` (not_applicable|not_verified|verified),
  `dosage_status` (incomplete|completed)
- `profile_contraceptives`:
  `user_id`, `method`, `start_date`, `last_used`,
  `remember_dates BOOLEAN`

RLS: every table locked to `auth.uid() = user_id`.
No anon access.

## API (FastAPI)

- `GET    /profile`                (auth) → profile + card payload
- `POST   /profile`                (auth) → create/complete onboarding
- `PATCH  /profile`                (auth) → update fields
- `POST   /profile/medications`    (auth)
- `PATCH  /profile/medications/{id}` (auth)
- `DELETE /profile/medications/{id}` (auth)
- `POST   /profile/contraceptives` (auth)
- `DELETE /profile/contraceptives/{id}` (auth)
- `GET    /tracker/status`         (auth) → ICT state + calculations
- `POST   /tracker/log-period`     (auth) → confirm a real period

All endpoints require a verified Supabase JWT
(JWKS configured in `.env`).

## Medication lifecycle

1. User adds a drug → `status=using`, `verification=not_applicable`
2. Optional `end_date` set → when today passes `end_date`, the
   user is notified to confirm they stopped
3. User confirms → `status=discontinued`, `verification=verified`,
   `end_date` recorded as last used
4. If the user marks stopped but has not confirmed details →
   `status=discontinued`, `verification=not_verified`
5. `dosage_status` tracked independently: `incomplete` | `completed`
   (user marks dosage completed when the course is done)

## Implementation phases

1. SQL migration: new columns + tables + RLS policies
2. JWT auth dependency for FastAPI
3. Profile schemas + service + routes
4. Completeness/activation rules
5. ICT service wrapping existing `calculate_cycle_position`
   + `identify_phase`
6. Tkinter onboarding wizard (sections 1–8, smart skip)
7. Dashboard: profile card + ICT card
8. Tests: profile CRUD, activation matrix, ICT math
