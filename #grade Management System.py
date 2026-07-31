#!/usr/bin/env python3
"""
Single-Student Grade Entry GUI
- Enter student name
- Enter 5 subjects (name, max marks, obtained marks)
- Calculate percentage and grade per subject and overall
- View and export a simple report
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from dataclasses import dataclass
from typing import List


# ---- Domain logic ----
@dataclass
class SubjectEntry:
    name: str
    max_marks: float
    obtained: float


class GradeCalculator:
    @staticmethod
    def percentage(obtained: float, maximum: float) -> float:
        if maximum <= 0:
            return 0.0
        return (obtained / maximum) * 100.0

    @staticmethod
    def grade_from_percentage(p: float) -> str:
        if p >= 90:
            return "A+"
        if p >= 80:
            return "A"
        if p >= 70:
            return "B"
        if p >= 60:
            return "C"
        if p >= 50:
            return "D"
        return "F"


# ---- GUI ----
class SingleStudentApp(ttk.Frame):
    def __init__(self, root):
        super().__init__(root, padding=10)
        self.root = root
        self.root.title("Single Student Grade Entry")
        self.pack(fill="both", expand=True)

        self.subject_rows = 5  # fixed number of subjects requested
        self.subject_vars = []  # list of tuples (name_var, max_var, obtained_var)

        self._build_ui()

    def _build_ui(self):
        # Student info
        frm_top = ttk.Frame(self)
        frm_top.pack(fill="x", pady=(0, 8))
        ttk.Label(frm_top, text="Student Name:").grid(row=0, column=0, sticky="w")
        self.ent_student = ttk.Entry(frm_top, width=40)
        self.ent_student.grid(row=0, column=1, sticky="w", padx=(6, 0))
        ttk.Button(frm_top, text="Clear All", command=self._clear_all).grid(row=0, column=2, padx=8)

        # Subjects area
        subj_card = ttk.LabelFrame(self, text=f"Enter marks for {self.subject_rows} subjects")
        subj_card.pack(fill="both", expand=False, pady=(0, 8))

        hdr = ttk.Frame(subj_card)
        hdr.pack(fill="x", padx=6, pady=(6, 0))
        ttk.Label(hdr, text="Subject", width=30, anchor="w").grid(row=0, column=0, sticky="w")
        ttk.Label(hdr, text="Max", width=8, anchor="center").grid(row=0, column=1)
        ttk.Label(hdr, text="Obtained", width=12, anchor="center").grid(row=0, column=2)

        for i in range(self.subject_rows):
            row = ttk.Frame(subj_card)
            row.pack(fill="x", padx=6, pady=4)
            name_var = tk.StringVar(value=f"Subject {i+1}")
            max_var = tk.StringVar(value="100")
            obtained_var = tk.StringVar(value="")
            ttk.Entry(row, textvariable=name_var, width=30).grid(row=0, column=0, sticky="w")
            ttk.Entry(row, textvariable=max_var, width=8).grid(row=0, column=1, padx=6)
            ttk.Entry(row, textvariable=obtained_var, width=12).grid(row=0, column=2, padx=6)
            self.subject_vars.append((name_var, max_var, obtained_var))

        # Action buttons
        actions = ttk.Frame(self)
        actions.pack(fill="x", pady=(0, 8))
        ttk.Button(actions, text="Calculate Grades", command=self.calculate).pack(side="left")
        ttk.Button(actions, text="Show Report", command=self.show_report).pack(side="left", padx=6)
        ttk.Button(actions, text="Export Report (.txt)", command=self.export_report).pack(side="left")
        ttk.Button(actions, text="Quit", command=self.root.destroy).pack(side="right")

        # Results table
        results_card = ttk.LabelFrame(self, text="Results")
        results_card.pack(fill="both", expand=True)

        cols = ("subject", "obtained", "max", "percent", "grade")
        self.tree = ttk.Treeview(results_card, columns=cols, show="headings", height=8)
        for c, title, w in zip(cols, ("Subject", "Obtained", "Max", "%", "Grade"), (220, 80, 80, 80, 80)):
            self.tree.heading(c, text=title)
            self.tree.column(c, width=w, anchor="center" if c != "subject" else "w")
        self.tree.pack(fill="both", expand=True, padx=6, pady=6)

        # Summary
        self.lbl_summary = ttk.Label(self, text="Overall: N/A", anchor="w")
        self.lbl_summary.pack(fill="x", padx=6, pady=(0, 6))

    def _gather_subjects(self) -> List[SubjectEntry]:
        entries = []
        for idx, (name_var, max_var, obtained_var) in enumerate(self.subject_vars, start=1):
            name = name_var.get().strip() or f"Subject {idx}"
            try:
                max_m = float(max_var.get()) if max_var.get().strip() != "" else 100.0
            except ValueError:
                raise ValueError(f"Max marks for '{name}' must be a number.")
            try:
                if obtained_var.get().strip() == "":
                    # treat empty as zero
                    obtained = 0.0
                else:
                    obtained = float(obtained_var.get())
            except ValueError:
                raise ValueError(f"Obtained marks for '{name}' must be a number or blank.")
            entries.append(SubjectEntry(name=name, max_marks=max_m, obtained=obtained))
        return entries

    def calculate(self):
        # Clear previous results
        for r in self.tree.get_children():
            self.tree.delete(r)

        try:
            subjects = self._gather_subjects()
        except ValueError as e:
            messagebox.showerror("Input error", str(e))
            return

        # Validate and compute
        total_obt = 0.0
        total_max = 0.0
        for s in subjects:
            if s.max_marks <= 0:
                messagebox.showerror("Input error", f"Max marks for '{s.name}' must be > 0.")
                return
            if s.obtained < 0:
                messagebox.showerror("Input error", f"Obtained marks for '{s.name}' cannot be negative.")
                return
            if s.obtained > s.max_marks:
                messagebox.showerror("Input error", f"Obtained marks for '{s.name}' cannot exceed its max ({s.max_marks}).")
                return
            pct = GradeCalculator.percentage(s.obtained, s.max_marks)
            grade = GradeCalculator.grade_from_percentage(pct)
            total_obt += s.obtained
            total_max += s.max_marks
            self.tree.insert("", "end", values=(s.name, f"{s.obtained:.2f}", f"{s.max_marks:.0f}", f"{pct:.2f}", grade))

        overall_pct = GradeCalculator.percentage(total_obt, total_max) if total_max > 0 else 0.0
        overall_grade = GradeCalculator.grade_from_percentage(overall_pct)
        self.lbl_summary.config(text=f"Overall: Obtained {total_obt:.2f} / {total_max:.0f}  |  {overall_pct:.2f}%  |  Grade: {overall_grade}")

    def show_report(self):
        # Ensure calculation has been done (recalculate to be safe)
        self.calculate()
        # Build text report
        student_name = self.ent_student.get().strip() or "Unnamed Student"
        lines = [f"Report Card - {student_name}", "-" * 60]
        lines.append(f"{'Subject':30} {'Obtained':>8} {'Max':>6} {'%':>8} {'Grade':>7}")
        lines.append("-" * 60)
        for iid in self.tree.get_children():
            subject, obtained, maxm, pct, grade = self.tree.item(iid, "values")
            lines.append(f"{subject:30} {obtained:>8} {maxm:>6} {pct:>8} {grade:>7}")
        lines.append("-" * 60)
        lines.append(self.lbl_summary.cget("text"))
        report_text = "\n".join(lines)

        # Show in a popup
        win = tk.Toplevel(self.root)
        win.title(f"Report - {student_name}")
        txt = tk.Text(win, wrap="none", width=90, height=20, font=("Courier", 10))
        txt.insert("1.0", report_text)
        txt.configure(state="disabled")
        txt.pack(fill="both", expand=True, padx=8, pady=8)
        ttk.Button(win, text="Export to .txt", command=lambda: self._export_text(report_text)).pack(pady=(0, 8))

    def export_report(self):
        # Ensure calculation has been done (recalculate to be safe)
        self.calculate()
        # Build the same report text as show_report
        student_name = self.ent_student.get().strip() or "Unnamed Student"
        lines = [f"Report Card - {student_name}", "-" * 60]
        lines.append(f"{'Subject':30} {'Obtained':>8} {'Max':>6} {'%':>8} {'Grade':>7}")
        lines.append("-" * 60)
        for iid in self.tree.get_children():
            subject, obtained, maxm, pct, grade = self.tree.item(iid, "values")
            lines.append(f"{subject:30} {obtained:>8} {maxm:>6} {pct:>8} {grade:>7}")
        lines.append("-" * 60)
        lines.append(self.lbl_summary.cget("text"))
        report_text = "\n".join(lines)
        self._export_text(report_text)

    def _export_text(self, text_content: str):
        filename = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")],
                                                initialfile="report.txt", title="Save report as")
        if not filename:
            return
        try:
            with open(filename, "w", encoding="utf-8") as f:
                f.write(text_content)
            messagebox.showinfo("Saved", f"Report saved to {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Could not save file: {e}")

    def _clear_all(self):
        self.ent_student.delete(0, "end")
        for name_var, max_var, obtained_var in self.subject_vars:
            name_var.set("")
            max_var.set("100")
            obtained_var.set("")
        for r in self.tree.get_children():
            self.tree.delete(r)
        self.lbl_summary.config(text="Overall: N/A")


def main():
    root = tk.Tk()
    style = ttk.Style()
    try:
        style.theme_use("clam")
    except Exception:
        pass
    app = SingleStudentApp(root)
    root.geometry("760x600")
    root.mainloop()


if __name__ == "__main__":
    main()
