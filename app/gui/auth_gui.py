import tkinter as tk
from tkinter import messagebox, ttk
from tkinter import font as tkfont

from gui.api_client import ApiError, api
from gui.onboarding_gui import OnboardingWizard
from gui.dashboard_gui import Dashboard


class AuthApp:

    def __init__(self, root: tk.Tk):
        self.root = root
        self.token = None
        self.username = ""
        self.show_signup()

    def _clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def _show_frame(self, frame):
        """Raise a frame to the top."""
        frame.tkraise()

    def signup(self):
        """Show the signup/login frame."""
        self._clear()
        self.root.title("CycleCare - Sign Up / Log In")
        self.root.geometry("400x520")
        self.root.minsize(360, 480)

        # main container with scrollable area
        canvas = tk.Canvas(self.root, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Now add widgets to scrollable_frame
        container = scrollable_frame

        ttk.Label(container, text="CycleCare", font=("Arial", 22, "bold")).pack(
            pady=(20, 4)
        )
        ttk.Label(container, text="Create or Access Your Account", font=("Arial", 11)).pack(
            pady=(0, 20)
        )

        form = ttk.Frame(container)
        form.pack(fill="x")

        ttk.Label(form, text="Username").pack(anchor="w")
        self.username_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.username_var, width=40).pack(
            fill="x", pady=(4, 10)
        )

        ttk.Label(form, text="Email").pack(anchor="w")
        self.email_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.email_var, width=40).pack(
            fill="x", pady=(4, 10)
        )

        ttk.Label(form, text="Password").pack(anchor="w")
        self.password_var = tk.StringVar()
        ttk.Entry(
            form, textvariable=self.password_var, show="*", width=40
        ).pack(fill="x", pady=(4, 16))

        # Buttons frame
        btn_frame = ttk.Frame(container)
        btn_frame.pack(fill="x", pady=12)

        ttk.Button(
            btn_frame,
            text="Create Account",
            command=self._do_signup,
        ).pack(side="left", expand=True, fill="x", padx=(0, 8))

        ttk.Button(
            btn_frame,
            text="Log In",
            command=self._do_login,
        ).pack(side="right", expand=True, fill="x", padx=(8, 0))

        separator = ttk.Separator(container, orient="horizontal")
        separator.pack(fill="x", pady=8)

        ttk.Label(
            container,
            text="or continue with",
            foreground="#777777",
        ).pack(pady=4)

        ttk.Button(
            container,
            text="Continue with Google",
            command=self._google_signup,
        ).pack(fill="x", pady=(0, 20))

    def login(self):
        """Show the login frame (same UI as signup but different action)."""
        self._clear()
        self.root.title("CycleCare - Log In")
        self.root.geometry("400x480")
        self.root.minsize(360, 440)

        canvas = tk.Canvas(self.root, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        container = scrollable_frame

        ttk.Label(container, text="CycleCare", font=("Arial", 22, "bold")).pack(
            pady=(20, 4)
        )
        ttk.Label(container, text="Log In", font=("Arial", 11)).pack(
            pady=(0, 20)
        )

        form = ttk.Frame(container)
        form.pack(fill="x")

        ttk.Label(form, text="Email").pack(anchor="w")
        self.email_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.email_var, width=40).pack(
            fill="x", pady=(4, 10)
        )

        ttk.Label(form, text="Password").pack(anchor="w")
        self.password_var = tk.StringVar()
        ttk.Entry(
            form, textvariable=self.password_var, show="*", width=40
        ).pack(fill="x", pady=(4, 16))

        btn_frame = ttk.Frame(container)
        btn_frame.pack(fill="x", pady=12)

        ttk.Button(
            btn_frame,
            text="Sign In",
            command=self._do_login,
        ).pack(side="left", expand=True, fill="x", padx=(0, 8))

        ttk.Button(
            btn_frame,
            text="Create Account",
            command=self.show_signup,
        ).pack(side="right", expand=True, fill="x", padx=(8, 0))

        ttk.Separator(container, orient="horizontal").pack(fill="x", pady=8)

        ttk.Label(
            container,
            text="or continue with",
            foreground="#777777",
        ).pack(pady=4)

        ttk.Button(
            container,
            text="Continue with Google",
            command=self._google_login,
        ).pack(fill="x", pady=(0, 20))

    def _do_signup(self):
        username = self.username_var.get().strip()
        email = self.email_var.get().strip()
        password = self.password_var.get()

        if len(username) < 3 or not all(
            c.isalnum() or c == "_" for c in username
        ):
            messagebox.showerror(
                "Invalid Username",
                "Username must be 3+ letters, numbers, or underscores.",
            )
            return
        if "@" not in email or "." not in email.split("@")[-1]:
            messagebox.showerror("Invalid Email", "Enter a valid email address.")
            return
        if len(password) < 8:
            messagebox.showerror(
                "Invalid Password", "Password must be at least 8 characters."
            )
            return

        # Show progress
        # (In a real app, might show a progress window)
        try:
            data = api.post("/auth/register", {
                "username": username,
                "email": email,
                "password": password,
            })
        except Exception as e:
            messagebox.showerror("Sign Up Failed", str(e))
            return

        token = data.get("access_token")
        if not token:
            messagebox.showinfo(
                "Confirm Your Email",
                "Account created. Check your email to confirm your account, then log in.",
            )
            self.login()
            return

        self.token = token
        self.username = data.get("username", username)
        self._after_auth()

    def _do_login(self):
        email = self.email_var.get().strip()
        password = self.password_var.get()

        try:
            data = api.post("/auth/login", {
                "email": email,
                "password": password,
            })
        except Exception as e:
            messagebox.showerror("Sign In Failed", str(e))
            return

        self.token = data["access_token"]
        self.username = email.split("@")[0]
        self._after_auth()

    def _google_signup(self):
        try:
            data = api.post("/auth/google/url", {"redirect_to": REDIRECT_TO})
        except Exception as e:
            messagebox.showerror("Google Sign-Up Failed", str(e))
            return

        webbrowser.open(data["url"])
        result = {}
        threading.Thread(
            target=self._wait_for_google_callback, args=(result,), daemon=True
        ).start()
        self.root.after(200, lambda: self._poll_google_callback(result))

    def _google_login(self):
        try:
            data = api.post("/auth/google/url", {"redirect_to": REDIRECT_TO})
        except Exception as e:
            messagebox.showerror("Google Login Failed", str(e))
            return

        webbrowser.open(data["url"])
        result = {}
        threading.Thread(
            target=self._wait_for_google_callback, args=(result,), daemon=True
        ).start()
        self.root.after(200, lambda: self._poll_google_callback(result))

    def _wait_for_google_callback(self, result):
        class CallbackHandler(tk.Tk):
            pass

        # Actually use a Toplevel for the callback
        # Simpler: just use the existing thread function
        from http.server import BaseHTTPRequestHandler, HTTPServer
        from urllib.parse import parse_qs, urlparse

        CALLBACK_HOST = "127.0.0.1"
        CALLBACK_PORT = 8765
        REDIRECT_TO = f"http://{CALLBACK_HOST}:{CALLBACK_PORT}/callback"
        GOOGLE_CALLBACK_TIMEOUT = 300

        def _inner_wait(result_dict):
            class Handler(BaseHTTPRequestHandler):
                def do_GET(self):
                    parsed = urlparse(self.path)
                    query = parse_qs(parsed.query)
                    if parsed.path not in ("/callback", "/"):
                        self.send_response(404)
                        self.end_headers()
                        return
                    if "error" in query:
                        result_dict["error"] = query["error"][0]
                    elif "code" in query:
                        result_dict["code"] = query["code"][0]
                    else:
                        result_dict["error"] = "missing_code"
                    body = (
                        "<html><body style='font-family:sans-serif;text-align:center;"
                        "padding-top:80px;'><h2>CycleCare</h2><p>"
                        + ("Sign-in was cancelled or failed." if "error" in query else "Sign-in complete. You can close this window.")
                        + "</p></body></html>"
                    ).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)

                def log_message(self, format, *args):
                    return

            server = HTTPServer((CALLBACK_HOST, CALLBACK_PORT), Handler)
            server.timeout = 1
            elapsed = 0
            while elapsed < GOOGLE_CALLBACK_TIMEOUT and "code" not in result and "error" not in result:
                server.handle_request()
                elapsed += 1
            server.server_close()

            if "code" not in result and "error" not in result:
                result["error"] = "timeout"

        threading.Thread(target=_inner_wait, args=(result,), daemon=True).start()
        self.root.after(200, lambda: self._poll_google_callback(result))

    def _poll_google_callback(self, result):
        if "code" in result:
            self._complete_google_login(result["code"])
        elif "error" in result:
            if result["error"] == "timeout":
                messagebox.showerror(
                    "Google Sign-In Timed Out",
                    "No response from Google. Please try again.",
                )
            else:
                messagebox.showerror(
                    "Google Sign-In Failed",
                    "Sign-in was cancelled or failed. Please try again.",
                )
        else:
            self.root.after(200, lambda: self._poll_google_callback(result))

    def _complete_google_login(self, code):
        try:
            data = api.post("/auth/google/session", {
                "code": code,
                "redirect_to": REDIRECT_TO,
            })
        except Exception as e:
            messagebox.showerror("Google Sign-In Failed", str(e))
            return

        self.token = data["access_token"]
        self.username = data.get("email", "").split("@")[0]
        self._after_auth()

    def _after_auth(self):
        """Check profile completion and show appropriate next step."""
        try:
            profile = api.get("/profile")
        except Exception as e:
            messagebox.showerror("Could not load profile", str(e))
            self.login()
            return

        if not profile.get("onboarding_completed"):
            OnboardingWizard(
                self.root,
                username=profile.get("username") or self.username,
                on_complete=self._show_dashboard,
            )
            return

        self._show_dashboard()

    def show_signup(self):
        """Alias for signup - shows the signup/login frame."""
        self.signup()

    def login(self):
        """Alias for login - shows the login frame."""
        self.login()

    def show_dashboard(self):
        """Show the dashboard frame."""
        self._clear()
        self.root.title("CycleCare - Dashboard")
        self.root.geometry("820x620")
        self.root.minsize(700, 540)

        dashboard = Dashboard(self.root, on_logout=self.show_signup)
        dashboard.pack(fill="both", expand=True)


def run():
    root = tk.Tk()
    app = AuthApp(root)
    root.mainloop()


if __name__ == "__main__":
    run()