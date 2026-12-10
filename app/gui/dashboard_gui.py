import tkinter as tk
from tkinter import messagebox, ttk

from gui.api_client import ApiError, api


class Dashboard:
    def __init__(self, root: tk.Tk, on_logout):
        self.root = root
        self.on_logout = on_logout
        self.show_age = False
        self.show_menarche = False
        self.show_contraceptives = False
        self.profile: dict = {}
        self.tracker: dict = {}

        self.root.title("CycleCare - Dashboard")
        self.root.geometry("760x620")
        self.root.minsize(680, 540)

        self.container = ttk.Frame(root, padding=20)
        self.container.pack(fill="both", expand=True)

        header = ttk.Frame(self.container)
        header.pack(fill="x")
        ttk.Label(header, text="CycleCare", font=("Arial", 18, "bold")).pack(
            side="left"
        )
        ttk.Button(header, text="Log out", command=self.on_logout).pack(
            side="right"
        )
        ttk.Button(header, text="Refresh", command=self.refresh).pack(
            side="right", padx=(0, 8)
        )

        ttk.Separator(self.container, orient="horizontal").pack(
            fill="x", pady=(12, 14)
        )

        self.content = ttk.Frame(self.container)
        self.content.pack(fill="both", expand=True)

        self.ict_card = ttk.LabelFrame(
            self.content, text="CYCLE TRACKER", padding=12
        )
        self.ict_card.pack(fill="x", pady=(0, 12))

        self.ict_body = ttk.Frame(self.ict_card)
        self.ict_body.pack(fill="x")

        self.profile_card = ttk.LabelFrame(
            self.content, text="PROFILE", padding=12
        )
        self.profile_card.pack(fill="both", expand=True)

        self.profile_body = ttk.Frame(self.profile_card)
        self.profile_body.pack(fill="both", expand=True)

        self.error_label = ttk.Label(
            self.container, text="", foreground="#b00020"
        )
        self.error_label.pack(fill="x", pady=(8, 0))

        self.refresh()

    def refresh(self):
        self.error_label.config(text="")
        try:
            self.profile = api.get("/profile")
            self.tracker = api.get("/tracker/status")
        except ApiError as error:
            self.error_label.config(text=str(error))
            return

        self.render_tracker()
        self.render_profile()

    def _row(self, parent, label: str, value, hidden_value=None):
        frame = ttk.Frame(parent)
        frame.pack(fill="x", pady=2)
        ttk.Label(frame, text=label, width=28, anchor="w").pack(side="left")
        ttk.Label(frame, text=value, anchor="w").pack(side="left", fill="x", expand=True)
        return frame

    def render_tracker(self):
        for w in self.ict_body.winfo_children():
            w.destroy()

        t = self.tracker
        state = t.get("state", "inactive")

        if state == "active":
            phase = t.get("phase") or {}
            rows = [
                ("Status", "Active"),
                ("Cycle day", t.get("cycle_day")),
                ("Phase", f"{phase.get('phase_name', '')} — {phase.get('phase_stage', '')}"),
                ("Next estimated period", t.get("next_estimated_period")),
                ("Cycle length", f"{t.get('cycle_length')} days"),
                ("Last period start", t.get("last_period_start")),
            ]
        elif state == "limited":
            rows = [
                ("Status", "Limited — more data needed"),
                ("Reasons", "; ".join(t.get("reasons", []))),
                ("Cycle length", t.get("cycle_length")),
                ("Last period start", t.get("last_period_start")),
            ]
        else:
            rows = [
                ("Status", "Inactive — finish your profile"),
                ("Reasons", "; ".join(t.get("reasons", []))),
            ]

        for label, value in rows:
            self._row(self.ict_body, label, value if value is not None else "—")

        log_frame = ttk.Frame(self.ict_body)
        log_frame.pack(fill="x", pady=(10, 0))
        ttk.Label(log_frame, text="Confirm a real period start:").pack(
            side="left"
        )
        from tkcalendar import DateEntry

        self.log_period_date = DateEntry(
            log_frame, width=14, date_pattern="yyyy-mm-dd"
        )
        self.log_period_date.pack(side="left", padx=(8, 8))
        ttk.Button(log_frame, text="Log period", command=self.log_period).pack(
            side="left"
        )

    def log_period(self):
        try:
            day = self.log_period_date.get_date().isoformat()
            api.post("/tracker/log-period", {"period_start": day})
        except ApiError as error:
            messagebox.showerror("Could not log period", str(error))
            return
        self.refresh()

    def render_profile(self):
        for w in self.profile_body.winfo_children():
            w.destroy()

        p = self.profile
        username = p.get("username") or "—"
        age = p.get("age")
        age_text = str(age) if age is not None else "—"
        if self.show_age and age is not None:
            age_display = f"{age_text} (hidden)"
        else:
            age_display = "•••" if not self.show_age and age is not None else age_text

        top = ttk.Frame(self.profile_body)
        top.pack(fill="x")
        ttk.Label(top, text=username, font=("Arial", 14, "bold")).pack(
            side="left"
        )
        ttk.Button(
            top,
            text="Show age" if not self.show_age else "Hide age",
            width=10,
            command=self.toggle_age,
        ).pack(side="right")

        rows = [
            ("Age", age_display),
            ("Pregnancy status", (p.get("pregnant_or_postpartum") or "unknown").replace("_", " ").title()),
            ("Menstrual status", (p.get("menstrual_status") or "—").replace("_", " ").title()),
            ("Usual cycle length", f"{p.get('usual_cycle_length')} days" if p.get("usual_cycle_length") else "—"),
            ("Usual bleeding duration", f"{p.get('usual_bleeding_duration')} days" if p.get("usual_bleeding_duration") else "—"),
            ("Last period", p.get("last_period_start") or ("Can't remember" if p.get("last_period_remembered") is False else "—")),
            ("Main goal", (p.get("main_goal") or "—").replace("_", " ").title()),
            ("Onboarding", "Complete" if p.get("onboarding_completed") else "Incomplete"),
        ]

        menarche_row = ttk.Frame(self.profile_body)
        menarche_row.pack(fill="x", pady=2)
        ttk.Label(menarche_row, text="Age at first menstruation", width=28, anchor="w").pack(side="left")
        menarche_val = p.get("menarche_age")
        text = str(menarche_val) if (self.show_menarche and menarche_val) else ("•••" if menarche_val else "—")
        ttk.Label(menarche_row, text=text, anchor="w").pack(side="left", fill="x", expand=True)
        ttk.Button(
            menarche_row,
            text="Show" if not self.show_menarche else "Hide",
            width=6,
            command=self.toggle_menarche,
        ).pack(side="right")

        for label, value in rows:
            self._row(self.profile_body, label, value)

        ttk.Separator(self.profile_body, orient="horizontal").pack(
            fill="x", pady=8
        )

        contra_status = p.get("contraceptive_status", "off")
        self._row(
            self.profile_body,
            "Contraceptive status",
            "On contraceptives" if contra_status == "on" else "Not on contraceptives",
        )

        contra_toggle = ttk.Frame(self.profile_body)
        contra_toggle.pack(fill="x", pady=2)
        ttk.Button(
            contra_toggle,
            text="Show used methods" if not self.show_contraceptives else "Hide used methods",
            command=self.toggle_contraceptives,
        ).pack(anchor="w")
        if self.show_contraceptives:
            for c in p.get("contraceptives", []):
                dates = []
                if c.get("start_date"):
                    dates.append(f"start {c['start_date']}")
                if c.get("last_used"):
                    dates.append(f"last used {c['last_used']}")
                if not c.get("remember_dates", True):
                    dates.append("dates not remembered")
                suffix = f" ({', '.join(dates)})" if dates else ""
                self._row(self.profile_body, "  " + c.get("method", ""), suffix or "—")

        ttk.Separator(self.profile_body, orient="horizontal").pack(
            fill="x", pady=8
        )
        ttk.Label(
            self.profile_body, text="Medication history", font=("Arial", 10, "bold")
        ).pack(anchor="w")

        meds = p.get("medications", [])
        if not meds:
            ttk.Label(
                self.profile_body, text="No medications recorded."
            ).pack(anchor="w", pady=2)
        for m in meds:
            status = m.get("status", "")
            verification = m.get("verification", "")
            dosage = m.get("dosage_status") or ""

            if status == "using":
                status_text = "on medication (using)"
            elif verification == "verified":
                status_text = "discontinued (verified)"
            else:
                status_text = "discontinued (not verified)"

            bits = [status_text]
            if dosage:
                bits.append(f"dosage {dosage}")
            if m.get("start_date"):
                bits.append(f"start {m['start_date']}")
            if m.get("end_date"):
                bits.append(f"last used {m['end_date']}")
            if m.get("needs_verification"):
                bits.append("NEEDS VERIFICATION")

            label = m.get("name", "")
            if m.get("kind") == "herbal" and m.get("components"):
                label += f" ({m['components']})"

            self._row(self.profile_body, label, " · ".join(bits))

            if m.get("needs_verification"):
                btn_row = ttk.Frame(self.profile_body)
                btn_row.pack(fill="x", padx=28, pady=(0, 4))
                ttk.Button(
                    btn_row,
                    text="Confirm stopped & dosage completed",
                    command=lambda mid=m["id"]: self.verify_medication(mid),
                ).pack(anchor="w")
                ttk.Button(
                    btn_row,
                    text="Confirm stopped (dosage incomplete)",
                    command=lambda mid=m["id"]: self.verify_medication(mid, dosage="incomplete"),
                ).pack(anchor="w", pady=(2, 0))

    def verify_medication(self, med_id: str, dosage: str = "completed"):
        try:
            api.patch(
                f"/profile/medications/{med_id}",
                {
                    "status": "discontinued",
                    "verification": "verified",
                    "dosage_status": dosage,
                },
            )
        except ApiError as error:
            messagebox.showerror("Could not update", str(error))
            return
        self.refresh()

    def toggle_age(self):
        self.show_age = not self.show_age
        self.render_profile()

    def toggle_menarche(self):
        self.show_menarche = not self.show_menarche
        self.render_profile()

    def toggle_contraceptives(self):
        self.show_contraceptives = not self.show_contraceptives
        self.render_profile()
