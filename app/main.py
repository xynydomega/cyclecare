from gui.auth_gui import AuthApp
import tkinter as tk


def main():
    root = tk.Tk()
    AuthApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
