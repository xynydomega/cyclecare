import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from tkcalendar import DateEntry

from gui.api_client import ApiError, api

CONVENTIONAL_MEDS = [
    "Iron",
    "Folic acid",
    "Vitamin D",
    "Metformin",
    "Antimalarials",
    "Antibiotics",
    "Ibuprofen/Paracetamol",
    "Levothyroxine",
    "Antihypertensives",
    "Insulin",
    "Antihistamines",
    "SSRIs / Antidepressants",
    "Calcium",
    "Zinc",
    "Vitamin B12",
    "Aspirin",
    "Antifungals",
    "Antacids / PPIs",
    "Asthma inhalers",
]

CONTRACEPTIVE_METHODS = [
    "Combined pills",
    "Injectable",
    "Implants",
    "Hormonal IUDs",
    "Copper IUDs",
    "Condoms",
    "Withdrawal",
    "Cycle beads or mucus methods",
    "Emergency contraception",
]

MENSTRUAL_STATUS_OPTIONS = [
    ("Having periods", "having_periods"),
    ("Irregular periods", "irregular_periods"),
    ("Not yet started", "not_yet_started"),
    ("No period for three months", "no_period_three_months"),
    ("Pregnant", "pregnant"),
    ("Breastfeeding", "breastfeeding"),
    ("Within 12 months of delivery", "within_12_months_of_delivery"),
    ("Perimenopause", "perimenopause"),
    ("After menopause", "after_menopause"),
]

PREGNANCY_AUTO = {
    "pregnant": "pregnant",
    "breastfeeding": "postpartum",
    "within_12_months_of_delivery": "postpartum",
}

GOAL_OPTIONS = [
    ("Understand my symptoms", "understand_symptoms"),
    ("Manage symptoms", "manage_symptoms"),
    ("Avoid pregnancy", "avoid_pregnancy"),
    ("Conceive", "conceive"),
    ("Prepare for clinical visits", "clinical_visits"),
    ("Other", "other"),
]

STEP_TITLES = [
    "Birth",
    "Menstrual history",
    "Menarche & last period",
    "Pregnancy & postpartum",
    "Medication history",
    "Contraceptive methods",
    "Recent contraception",
    "Main goal",
]


class OnboardingWizard:
    def __init__(self, root: tk.Tk, username: str, on_complete):
        self.root = root
        self.username = username
        self.on_complete = on_complete
        self.step = 0
        self.meds_chosen: dict[str, dict] = {}
        self.contra_chosen: set[str] = set()

        self.root.title("CycleCare - Complete Your Profile")
        self.root.geometry("520x640")
        self.root.minsize(480, 580)

        self.container = ttk.Frame(root, padding=20)
        self.container.pack(fill="both", expand=True)
        self.profile_fields: dict = {}

        self.title_label = ttk.Label(
            self.container, text="", font=("Arial", 15, "bold")
        )
        self.title_label.pack(anchor="w")

        self.progress = ttk.Progressbar(
            self.container, length=400, mode="determinate"
        )
        self.progress.pack(fill="x", pady=(8, 14))

        self.body = ttk.Frame(self.container)
        self.body.pack(fill="both", expand=True)

        nav = ttk.Frame(self.container)
        nav.pack(fill="x", pady=(12, 0))
        self.back_btn = ttk.Button(nav, text="Back", command=self.go_back)
        self.back_btn.pack(side="left")
        self.next_btn = ttk.Button(nav, text="Next", command=self.go_next)
        self.next_btn.pack(side="right")

        self.show_step()

    def _clear_body(self):
        for w in self.body.winfo_children():
            w.destroy()

    def go_back(self):
        if self.step == 0:
            return
        if not self.collect_current():
            return
        self.step -= 1
        self.show_step()

    def go_next(self):
        if not self.collect_current():
            return
        if self.step == len(STEP_TITLES) - 1:
            self.finish()
            return
        self.step += 1
        self.show_step()

    def show_step(self):
        self._clear_body()
        self.title_label.config(text=STEP_TITLES[self.step])
        self.progress["value"] = (self.step + 1) / len(STEP_TITLES) * 100
        self.back_btn.config(state="normal" if self.step > 0 else "disabled")
        self.next_btn.config(
            text="Finish" if self.step == len(STEP_TITLES) - 1 else "Next"
        )

        builders = [
            self.build_birth,
            self.build_menstrual_history,
            self.build_menarche,
            self.build_pregnancy,
            self.build_medications,
            self.build_contraceptives,
            self.build_recent_contraception,
            self.build_goal,
        ]
        builders[self.step]()

    def build_birth(self):
        ttk.Label(
            self.body,
            text=f"Account: {self.username}",
            foreground="#555555",
        ).pack(anchor="w", pady=(0, 12))

        ttk.Label(self.body, text="Date of birth").pack(anchor="w")
        self.dob = DateEntry(
            self.body, width=30, date_pattern="yyyy-mm-dd",
            maxdate=date.today(), year=date.today().year - 25,
        )
        self.dob.pack(fill="x", pady=(4, 8))

    def build_menstrual_history(self):
        ttk.Label(
            self.body,
            text="Which best describes you right now?",
        ).pack(anchor="w", pady=(0, 8))

        self.menstrual_var = tk.StringVar(value="having_periods")
        for label, value in MENSTRUAL_STATUS_OPTIONS:
            ttk.Radiobutton(
                self.body,
                text=label,
                value=value,
                variable=self.menstrual_var,
            ).pack(anchor="w", pady=1)

        ttk.Label(
            self.body,
            text="This decides which pregnancy questions we ask next.",
            foreground="#777777",
            font=("Arial", 9),
        ).pack(anchor="w", pady=(10, 0))

    def build_menarche(self):
        ttk.Label(self.body, text="Age at first menstruation").pack(anchor="w")
        self.menarche_age = tk.IntVar(value=12)
        ttk.Spinbox(
            self.body, from_=5, to=40, textvariable=self.menarche_age, width=8
        ).pack(anchor="w", pady=(2, 10))

        ttk.Label(
            self.body, text="Usual cycle length (days) — if known"
        ).pack(anchor="w")
        self.cycle_length = tk.StringVar()
        ttk.Entry(self.body, textvariable=self.cycle_length, width=10).pack(
            anchor="w", pady=(2, 10)
        )

        ttk.Label(
            self.body, text="Usual bleeding duration (days) — if known"
        ).pack(anchor="w")
        self.bleeding_duration = tk.StringVar()
        ttk.Entry(
            self.body, textvariable=self.bleeding_duration, width=10
        ).pack(anchor="w", pady=(2, 12))

        ttk.Label(self.body, text="First day of last menstruation").pack(
            anchor="w"
        )
        self.last_start = DateEntry(
            self.body, width=30, date_pattern="yyyy-mm-dd",
            maxdate=date.today(),
        )
        self.last_start.pack(fill="x", pady=(2, 8))

        ttk.Label(self.body, text="Last day of that menstruation").pack(
            anchor="w"
        )
        self.last_end = DateEntry(
            self.body, width=30, date_pattern="yyyy-mm-dd",
            maxdate=date.today(),
        )
        self.last_end.pack(fill="x", pady=(2, 6))

        self.cant_remember = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            self.body,
            text="I can't remember my last period",
            variable=self.cant_remember,
            command=self.toggle_remember,
        ).pack(anchor="w")

    def toggle_remember(self):
        state = "disabled" if self.cant_remember.get() else "normal"
        self.last_start.config(state=state)
        self.last_end.config(state=state)

    def build_pregnancy(self):
        status = self.menstrual_var.get() if hasattr(self, "menstrual_var") else ""
        auto = PREGNANCY_AUTO.get(status)

        if auto:
            ttk.Label(
                self.body,
                text=f"Based on your menstrual history, we've marked you as:\n\n"
                f"    {auto.replace('_', ' ').title()}",
                font=("Arial", 11),
            ).pack(anchor="w", pady=(0, 12))
            self.pregnancy_auto = auto
            self.edit_pregnancy = tk.BooleanVar(value=False)
            ttk.Checkbutton(
                self.body,
                text="Edit pregnancy details anyway",
                variable=self.edit_pregnancy,
                command=self.toggle_pregnancy_fields,
            ).pack(anchor="w")
            self.preg_frame = ttk.Frame(self.body)
            self.preg_frame.pack(fill="x", pady=(10, 0))
            self.build_pregnancy_fields(readonly=True)
        else:
            self.pregnancy_auto = "not_pregnant"
            ttk.Label(
                self.body,
                text="Not pregnant / not postpartum (from your history). "
                "Expand to add pregnancy history if you like.",
                foreground="#555555",
            ).pack(anchor="w", pady=(0, 10))
            self.edit_pregnancy = tk.BooleanVar(value=True)
            self.preg_frame = ttk.Frame(self.body)
            self.preg_frame.pack(fill="x")
            self.build_pregnancy_fields(readonly=False)

    def build_pregnancy_fields(self, readonly: bool):
        for w in self.preg_frame.winfo_children():
            w.destroy()

        state = "readonly" if readonly else "normal"
        ttk.Label(self.preg_frame, text="Pregnancies").pack(anchor="w")
        self.pregnancies = tk.StringVar(value="0")
        ttk.Entry(
            self.preg_frame, textvariable=self.pregnancies, width=8, state=state
        ).pack(anchor="w", pady=(2, 6))

        ttk.Label(self.preg_frame, text="Live births").pack(anchor="w")
        self.live_births = tk.StringVar(value="0")
        ttk.Entry(
            self.preg_frame, textvariable=self.live_births, width=8, state=state
        ).pack(anchor="w", pady=(2, 6))

        ttk.Label(self.preg_frame, text="Miscarriages").pack(anchor="w")
        self.miscarriages = tk.StringVar(value="0")
        ttk.Entry(
            self.preg_frame, textvariable=self.miscarriages, width=8, state=state
        ).pack(anchor="w", pady=(2, 6))

        ttk.Label(
            self.preg_frame,
            text="Terminations (optional — private, can skip)",
        ).pack(anchor="w")
        self.terminations = tk.StringVar(value="0")
        ttk.Entry(
            self.preg_frame, textvariable=self.terminations, width=8, state=state
        ).pack(anchor="w", pady=(2, 6))

        ttk.Label(
            self.preg_frame, text="Date of last pregnancy outcome"
        ).pack(anchor="w")
        self.last_outcome = DateEntry(
            self.preg_frame, width=28, date_pattern="yyyy-mm-dd",
            maxdate=date.today(), state=state,
        )
        self.last_outcome.pack(anchor="w", pady=(2, 0))

    def toggle_pregnancy_fields(self):
        self.build_pregnancy_fields(readonly=not self.edit_pregnancy.get())

    def build_medications(self):
        self.no_drugs = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            self.body,
            text="Not on any drugs",
            variable=self.no_drugs,
            command=self.toggle_meds,
        ).pack(anchor="w", pady=(0, 8))

        ttk.Label(self.body, text="Conventional medicines:").pack(anchor="w")

        list_frame = ttk.Frame(self.body)
        list_frame.pack(fill="both", expand=True, pady=(4, 8))

        canvas = tk.Canvas(list_frame, highlightthickness=0, height=220)
        scroll = ttk.Scrollbar(list_frame, orient="vertical", command=canvas.yview)
        inner = ttk.Frame(canvas)

        inner.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=scroll.set)

        canvas.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        self.med_vars: dict[str, tk.BooleanVar] = {}
        for med in CONVENTIONAL_MEDS:
            var = tk.BooleanVar(value=False)
            self.med_vars[med] = var
            ttk.Checkbutton(inner, text=med, variable=var).pack(
                anchor="w", padx=4, pady=1
            )

        self.other_med = tk.StringVar()
        ttk.Label(self.body, text="Other medicine (name):").pack(anchor="w")
        ttk.Entry(self.body, textvariable=self.other_med).pack(
            fill="x", pady=(2, 8)
        )

        ttk.Label(
            self.body, text="Herbal drug / supplement (name):"
        ).pack(anchor="w")
        self.herbal_name = tk.StringVar()
        ttk.Entry(self.body, textvariable=self.herbal_name).pack(
            fill="x", pady=(2, 4)
        )
        ttk.Label(self.body, text="Components:").pack(anchor="w")
        self.herbal_components = tk.StringVar()
        ttk.Entry(self.body, textvariable=self.herbal_components).pack(
            fill="x", pady=(2, 0)
        )

    def toggle_meds(self):
        state = "disabled" if self.no_drugs.get() else "normal"
        for var in self.med_vars.values():
            var.set(False) if state == "disabled" else None
        # keep simple: disable is visual only via selection clearing
        if self.no_drugs.get():
            for var in self.med_vars.values():
                var.set(False)
            self.other_med.set("")
            self.herbal_name.set("")
            self.herbal_components.set("")

    def build_contraceptives(self):
        ttk.Label(
            self.body, text="Which have you ever used? (select any)"
        ).pack(anchor="w", pady=(0, 8))
        self.contra_vars: dict[str, tk.BooleanVar] = {}
        for method in CONTRACEPTIVE_METHODS:
            var = tk.BooleanVar(value=False)
            self.contra_vars[method] = var
            ttk.Checkbutton(
                self.body, text=method, variable=var
            ).pack(anchor="w", pady=1)

    def build_recent_contraception(self):
        ttk.Label(
            self.body, text="Contraception in the last three months"
        ).pack(anchor="w", pady=(0, 8))

        ttk.Label(self.body, text="Method (if you know it):").pack(anchor="w")
        self.recent_method = tk.StringVar()
        ttk.Entry(self.body, textvariable=self.recent_method).pack(
            fill="x", pady=(2, 8)
        )

        ttk.Label(self.body, text="Start date:").pack(anchor="w")
        self.recent_start = DateEntry(
            self.body, width=28, date_pattern="yyyy-mm-dd", maxdate=date.today()
        )
        self.recent_start.pack(fill="x", pady=(2, 8))

        ttk.Label(self.body, text="Last used:").pack(anchor="w")
        self.recent_last = DateEntry(
            self.body, width=28, date_pattern="yyyy-mm-dd", maxdate=date.today()
        )
        self.recent_last.pack(fill="x", pady=(2, 6))

        self.recent_unknown = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            self.body,
            text="Can't remember dates",
            variable=self.recent_unknown,
            command=self.toggle_recent,
        ).pack(anchor="w")

    def toggle_recent(self):
        state = "disabled" if self.recent_unknown.get() else "normal"
        self.recent_start.config(state=state)
        self.recent_last.config(state=state)

    def build_goal(self):
        ttk.Label(self.body, text="What's your main goal?").pack(
            anchor="w", pady=(0, 8)
        )
        self.goal_var = tk.StringVar(value="manage_symptoms")
        for label, value in GOAL_OPTIONS:
            ttk.Radiobutton(
                self.body, text=label, value=value, variable=self.goal_var
            ).pack(anchor="w", pady=1)

        ttk.Label(self.body, text="Other goal:").pack(anchor="w", pady=(12, 2))
        self.other_goal = tk.StringVar()
        ttk.Entry(self.body, textvariable=self.other_goal).pack(fill="x")

    def _parse_int(self, var: tk.StringVar, field: str, required=False):
        raw = var.get().strip()
        if not raw:
            if required:
                messagebox.showerror("Missing", f"{field} is required.")
                return None
            return None
        try:
            return int(raw)
        except ValueError:
            messagebox.showerror("Invalid", f"{field} must be a whole number.")
            return None

    def collect_current(self) -> bool:
        if self.step == 0:
            self.profile_fields = getattr(self, "profile_fields", {})
            self.profile_fields["date_of_birth"] = self.dob.get_date().isoformat()
            return True

        if self.step == 1:
            self.profile_fields = getattr(self, "profile_fields", {})
            self.profile_fields["menstrual_status"] = self.menstrual_var.get()
            return True

        if self.step == 2:
            fields = self.profile_fields
            fields["menarche_age"] = self.menarche_age.get()

            cycle = self._parse_int(self.cycle_length, "Cycle length")
            if cycle is None and self.cycle_length.get().strip():
                return False
            if cycle is not None and not 1 <= cycle <= 100:
                messagebox.showerror("Invalid", "Cycle length must be 1-100.")
                return False
            fields["usual_cycle_length"] = cycle

            bleed = self._parse_int(self.bleeding_duration, "Bleeding duration")
            if bleed is None and self.bleeding_duration.get().strip():
                return False
            if bleed is not None and not 1 <= bleed <= 100:
                messagebox.showerror(
                    "Invalid", "Bleeding duration must be 1-100."
                )
                return False
            fields["usual_bleeding_duration"] = bleed

            if self.cant_remember.get():
                fields["last_period_remembered"] = False
                fields["last_period_start"] = None
                fields["last_period_end"] = None
            else:
                fields["last_period_remembered"] = True
                start = self.last_start.get_date()
                end = self.last_end.get_date()
                if end < start:
                    messagebox.showerror(
                        "Invalid", "Last day cannot be before first day."
                    )
                    return False
                fields["last_period_start"] = start.isoformat()
                fields["last_period_end"] = end.isoformat()
            return True

        if self.step == 3:
            fields = self.profile_fields
            auto = getattr(self, "pregnancy_auto", None)
            edit = True
            if hasattr(self, "edit_pregnancy"):
                edit = self.edit_pregnancy.get()

            if auto and auto != "not_pregnant" and not edit:
                fields["pregnant_or_postpartum"] = auto
                return True

            fields["pregnant_or_postpartum"] = auto or "not_pregnant"

            for name in (
                "pregnancies",
                "live_births",
                "miscarriages",
                "terminations",
            ):
                widget = getattr(self, name, None)
                if widget is None:
                    continue
                value = self._parse_int(
                    widget, name.replace("_", " ").title()
                )
                if value is None and widget.get().strip():
                    return False
                fields[name] = value

            if hasattr(self, "last_outcome") and self.last_outcome.cget("state") != "disabled":
                fields["last_pregnancy_outcome_date"] = (
                    self.last_outcome.get_date().isoformat()
                )
            return True

        if self.step == 4:
            self.meds_payload = []
            if not self.no_drugs.get():
                for name, var in self.med_vars.items():
                    if var.get():
                        self.meds_payload.append({
                            "name": name,
                            "kind": "conventional",
                            "status": "using",
                        })
                if self.other_med.get().strip():
                    self.meds_payload.append({
                        "name": self.other_med.get().strip(),
                        "kind": "conventional",
                        "status": "using",
                    })
                if self.herbal_name.get().strip():
                    self.meds_payload.append({
                        "name": self.herbal_name.get().strip(),
                        "kind": "herbal",
                        "components": self.herbal_components.get().strip() or None,
                        "status": "using",
                    })
            return True

        if self.step == 5:
            self.contra_payload = [
                {"method": name}
                for name, var in self.contra_vars.items()
                if var.get()
            ]
            return True

        if self.step == 6:
            self.recent_payload = None
            method = self.recent_method.get().strip()
            if method:
                if self.recent_unknown.get():
                    self.recent_payload = {
                        "method": method,
                        "remember_dates": False,
                    }
                else:
                    start = self.recent_start.get_date()
                    last = self.recent_last.get_date()
                    if last < start:
                        messagebox.showerror(
                            "Invalid", "Last used cannot be before start."
                        )
                        return False
                    self.recent_payload = {
                        "method": method,
                        "start_date": start.isoformat(),
                        "last_used": last.isoformat(),
                        "remember_dates": True,
                    }
            return True

        if self.step == 7:
            fields = self.profile_fields
            goal = self.goal_var.get()
            fields["main_goal"] = goal
            fields["other_goal"] = (
                self.other_goal.get().strip() if goal == "other" else None
            )

            status = fields.get("menstrual_status", "")
            fields["pregnant_or_postpartum"] = PREGNANCY_AUTO.get(
                status, fields.get("pregnant_or_postpartum", "not_pregnant")
            )
            fields["onboarding_completed"] = True
            return True

        return True

    def finish(self):
        if not self.collect_current():
            return

        fields = dict(self.profile_fields)
        fields.pop("_pregnancy_auto", None)
        fields = {k: v for k, v in fields.items() if v is not None}

        self.next_btn.config(state="disabled")
        try:
            api.patch("/profile", fields)

            for med in getattr(self, "meds_payload", []):
                api.post("/profile/medications", med)

            for contra in getattr(self, "contra_payload", []):
                api.post("/profile/contraceptives", contra)

            recent = getattr(self, "recent_payload", None)
            if recent:
                api.post("/profile/contraceptives", recent)

        except ApiError as error:
            self.next_btn.config(state="normal")
            messagebox.showerror("Could not save profile", str(error))
            return

        self.on_complete()
