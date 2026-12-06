from gui.cycle_gui import CycleGUI
import tkinter as tk


def main():
    root = tk.Tk()
    app = CycleGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()