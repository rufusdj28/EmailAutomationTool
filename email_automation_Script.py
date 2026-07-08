import csv
import smtplib
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import messagebox, scrolledtext, ttk

BASE_DIR = Path(__file__).resolve().parent
CONFIG_FILE = BASE_DIR / "email.config"
STUDENT_FILE = BASE_DIR / "student_data.csv"
LOG_FILE = BASE_DIR / "email_log.txt"


def load_email_config():
    config = {}

    if not CONFIG_FILE.exists():
        return config

    with CONFIG_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if not line or "=" not in line:
                continue
            key, value = line.split("=", 1)
            config[key.strip()] = value.strip()

    return config


def save_email_config(email, password):
    with CONFIG_FILE.open("w", encoding="utf-8") as file:
        file.write(f"EMAIL={email}\n")
        file.write(f"PASSWORD={password}\n")


def write_log(message):
    with LOG_FILE.open("a", encoding="utf-8") as file:
        current_time = datetime.now()
        file.write(f"[{current_time}] {message}\n")


def send_email(to_email, subject, body):
    try:
        config = load_email_config()

        email = config.get("EMAIL", "").strip()
        password = config.get("PASSWORD", "").strip()

        if not email or not password:
            raise ValueError("Email credentials are missing. Please update settings first.")

        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(email, password)

        message = f"Subject: {subject}\n\n{body}"
        server.sendmail(email, to_email, message)
        server.quit()

        write_log(f"SUCCESS: Email sent to {to_email}")
        return True

    except Exception as exc:
        write_log(f"ERROR: {exc}")
        raise exc


def add_student(name, email):
    if not name.strip() or not email.strip():
        raise ValueError("Name and email are required.")

    file_exists = STUDENT_FILE.exists()

    with STUDENT_FILE.open("a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        if not file_exists:
            writer.writerow(["Name", "Email"])
        writer.writerow([name.strip(), email.strip()])


def load_students():
    students = []

    if not STUDENT_FILE.exists():
        return students

    with STUDENT_FILE.open("r", newline="", encoding="utf-8") as file:
        reader = csv.reader(file)
        next(reader, None)

        for row in reader:
            if len(row) < 2:
                continue
            name = row[0].strip()
            email = row[1].strip()
            if name and email:
                students.append({"name": name, "email": email})

    return students


def update_student(student_name, new_name, new_email):
    rows = []
    found = False

    if not STUDENT_FILE.exists():
        raise FileNotFoundError("Student file not found.")

    with STUDENT_FILE.open("r", newline="", encoding="utf-8") as file:
        reader = csv.reader(file)
        header = next(reader, None)
        if header is not None:
            rows.append(header)

        for row in reader:
            if len(row) < 2:
                continue

            if row[0].strip() == student_name:
                rows.append([new_name.strip(), new_email.strip()])
                found = True
            else:
                rows.append(row)

    if not found:
        raise ValueError("Student not found.")

    with STUDENT_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerows(rows)


def delete_student(student_name):
    rows = []
    found = False

    if not STUDENT_FILE.exists():
        raise FileNotFoundError("Student file not found.")

    with STUDENT_FILE.open("r", newline="", encoding="utf-8") as file:
        reader = csv.reader(file)
        header = next(reader, None)
        if header is not None:
            rows.append(header)

        for row in reader:
            if len(row) < 2:
                continue

            if row[0].strip() == student_name:
                found = True
            else:
                rows.append(row)

    if not found:
        raise ValueError("Student not found.")

    with STUDENT_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerows(rows)


def send_email_to_all(subject, body, status_callback=None):
    students = load_students()
    count = 0

    if not students:
        raise ValueError("No students found.")

    for student in students:
        try:
            personalized_body = body.replace("{name}", student["name"])
            send_email(student["email"], subject, personalized_body)
            count += 1
            if status_callback:
                status_callback(f"✓ Sent to {student['name']} ({student['email']})")
        except Exception as exc:
            if status_callback:
                status_callback(f"✗ Failed for {student['name']}: {exc}")

    return count


def send_personalized_email(student_name, subject, body, status_callback=None):
    students = load_students()
    student = next((item for item in students if item["name"] == student_name), None)

    if not student:
        raise ValueError("Student not found.")

    personalized_body = body.replace("{name}", student["name"])
    send_email(student["email"], subject, personalized_body)

    if status_callback:
        status_callback(f"✓ Sent to {student['name']} ({student['email']})")


class EmailAutomationApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Email Automation Studio")
        self.root.geometry("1120x760")
        self.root.minsize(980, 660)
        self.root.configure(bg="#f2f6fb")

        self.selected_student_name = ""

        self._build_style()
        self._build_ui()
        self.refresh_students()
        self._update_status("Ready to manage your email campaigns.")

    def _build_style(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TFrame", background="#f2f6fb")
        style.configure("Header.TLabel", font=("Segoe UI", 18, "bold"), foreground="#1f4e79", background="#f2f6fb")
        style.configure("Subtle.TLabel", font=("Segoe UI", 10), foreground="#5a6b7a", background="#f2f6fb")
        style.configure("Section.TLabel", font=("Segoe UI", 11, "bold"), foreground="#2d4059", background="#f2f6fb")
        style.configure("TButton", font=("Segoe UI", 10), padding=6)
        style.map("TButton", background=[("active", "#dfefff")])
        style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"), padding=8, background="#2563eb", foreground="white")
        style.map("Primary.TButton", background=[("active", "#1d4ed8")])
        style.configure("Success.TButton", font=("Segoe UI", 10, "bold"), padding=8, background="#0f766e", foreground="white")
        style.map("Success.TButton", background=[("active", "#115e59")])
        style.configure("Danger.TButton", font=("Segoe UI", 10, "bold"), padding=8, background="#dc2626", foreground="white")
        style.map("Danger.TButton", background=[("active", "#b91c1c")])

    def _build_ui(self):
        header = ttk.Frame(self.root, padding=(20, 16, 20, 10))
        header.pack(fill="x")

        ttk.Label(header, text="Email Automation Studio", style="Header.TLabel").pack(anchor="w")
        ttk.Label(header, text="Manage students, compose messages, and send polished bulk emails.", style="Subtle.TLabel").pack(anchor="w", pady=(3, 0))

        main = ttk.Frame(self.root, padding=(16, 8, 16, 16))
        main.pack(fill="both", expand=True)

        notebook = ttk.Notebook(main)
        notebook.pack(fill="both", expand=True)

        self.students_tab = ttk.Frame(notebook, padding=12)
        self.compose_tab = ttk.Frame(notebook, padding=12)
        self.settings_tab = ttk.Frame(notebook, padding=12)

        notebook.add(self.students_tab, text="Students")
        notebook.add(self.compose_tab, text="Compose")
        notebook.add(self.settings_tab, text="Settings")

        self._build_students_tab()
        self._build_compose_tab()
        self._build_settings_tab()

        footer = ttk.Frame(self.root, padding=(16, 0, 16, 12))
        footer.pack(fill="x")
        self.status_var = tk.StringVar(value="")
        ttk.Label(footer, textvariable=self.status_var, style="Subtle.TLabel").pack(anchor="w")

    def _build_students_tab(self):
        self.students_tab.columnconfigure(0, weight=1)
        self.students_tab.columnconfigure(1, weight=2)
        self.students_tab.rowconfigure(0, weight=1)

        form_frame = ttk.Frame(self.students_tab, padding=10)
        form_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        ttk.Label(form_frame, text="Student Form", style="Section.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 10))

        ttk.Label(form_frame, text="Name").grid(row=1, column=0, sticky="w", pady=(0, 4))
        self.name_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.name_var, width=35).grid(row=2, column=0, sticky="ew")

        ttk.Label(form_frame, text="Email").grid(row=3, column=0, sticky="w", pady=(8, 4))
        self.email_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.email_var, width=35).grid(row=4, column=0, sticky="ew")

        button_row = ttk.Frame(form_frame)
        button_row.grid(row=5, column=0, sticky="ew", pady=(14, 0))
        ttk.Button(button_row, text="Add Student", command=self.add_student_from_form, style="Primary.TButton").pack(side="left")
        ttk.Button(button_row, text="Update", command=self.update_student_from_form, style="Success.TButton").pack(side="left", padx=(8, 0))
        ttk.Button(button_row, text="Delete", command=self.delete_selected_student, style="Danger.TButton").pack(side="left", padx=(8, 0))
        ttk.Button(button_row, text="Refresh", command=self.refresh_students).pack(side="left", padx=(8, 0))

        table_frame = ttk.Frame(self.students_tab, padding=10)
        table_frame.grid(row=0, column=1, sticky="nsew")

        ttk.Label(table_frame, text="Students List", style="Section.TLabel").pack(anchor="w")
        self.student_tree = ttk.Treeview(table_frame, columns=("name", "email"), show="headings", height=16)
        self.student_tree.heading("name", text="Name")
        self.student_tree.heading("email", text="Email")
        self.student_tree.column("name", width=220, anchor="w")
        self.student_tree.column("email", width=300, anchor="w")
        self.student_tree.pack(fill="both", expand=True, pady=(8, 0))
        self.student_tree.bind("<<TreeviewSelect>>", self.on_student_select)

    def _build_compose_tab(self):
        self.compose_tab.columnconfigure(0, weight=1)
        self.compose_tab.columnconfigure(1, weight=1)

        left_frame = ttk.Frame(self.compose_tab, padding=10)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        ttk.Label(left_frame, text="Compose Message", style="Section.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 10))

        ttk.Label(left_frame, text="Recipient").grid(row=1, column=0, sticky="w", pady=(0, 4))
        self.recipient_var = tk.StringVar()
        self.recipient_combo = ttk.Combobox(left_frame, textvariable=self.recipient_var, state="readonly")
        self.recipient_combo.grid(row=2, column=0, sticky="ew")

        ttk.Label(left_frame, text="Subject").grid(row=3, column=0, sticky="w", pady=(8, 4))
        self.subject_var = tk.StringVar(value="Fee Reminder")
        ttk.Entry(left_frame, textvariable=self.subject_var).grid(row=4, column=0, sticky="ew")

        ttk.Label(left_frame, text="Message Body").grid(row=5, column=0, sticky="w", pady=(8, 4))
        self.body_text = scrolledtext.ScrolledText(left_frame, wrap=tk.WORD, height=16, font=("Segoe UI", 10))
        self.body_text.grid(row=6, column=0, sticky="nsew")
        self.body_text.insert("1.0", "Dear {name},\n\nThis is a friendly reminder about your pending fee payment.\nIf you have already paid, please ignore this message.\n\nBest Regards,\nSchool Administration")

        button_row = ttk.Frame(left_frame)
        button_row.grid(row=7, column=0, sticky="ew", pady=(10, 0))
        ttk.Button(button_row, text="Send to Selected Student", command=self.send_selected_email, style="Primary.TButton").pack(side="left")
        ttk.Button(button_row, text="Send to All Students", command=self.send_bulk_email, style="Success.TButton").pack(side="left", padx=(8, 0))

        right_frame = ttk.Frame(self.compose_tab, padding=10)
        right_frame.grid(row=0, column=1, sticky="nsew")
        ttk.Label(right_frame, text="Activity Log", style="Section.TLabel").pack(anchor="w")
        self.activity_log = scrolledtext.ScrolledText(right_frame, wrap=tk.WORD, height=24, font=("Segoe UI", 9), state="disabled")
        self.activity_log.pack(fill="both", expand=True, pady=(8, 0))

    def _build_settings_tab(self):
        settings_frame = ttk.Frame(self.settings_tab, padding=10)
        settings_frame.pack(fill="both", expand=True)

        ttk.Label(settings_frame, text="SMTP Credentials", style="Section.TLabel").pack(anchor="w")
        ttk.Label(settings_frame, text="Use your Gmail account and an app password for better security.", style="Subtle.TLabel").pack(anchor="w", pady=(4, 12))

        ttk.Label(settings_frame, text="Email").pack(anchor="w", pady=(0, 4))
        self.sender_email_var = tk.StringVar()
        ttk.Entry(settings_frame, textvariable=self.sender_email_var, width=50).pack(fill="x")

        ttk.Label(settings_frame, text="Password/App Password").pack(anchor="w", pady=(10, 4))
        self.sender_password_var = tk.StringVar()
        ttk.Entry(settings_frame, textvariable=self.sender_password_var, width=50, show="*").pack(fill="x")

        ttk.Button(settings_frame, text="Save Credentials", command=self.save_credentials, style="Primary.TButton").pack(anchor="w", pady=(16, 0))

    def _update_status(self, message):
        self.status_var.set(message)
        self.root.update_idletasks()

    def _log_activity(self, message):
        self.activity_log.configure(state="normal")
        self.activity_log.insert(tk.END, f"{datetime.now().strftime('%H:%M:%S')} - {message}\n")
        self.activity_log.see(tk.END)
        self.activity_log.configure(state="disabled")

    def refresh_students(self):
        students = load_students()
        self.student_tree.delete(*self.student_tree.get_children())
        for student in students:
            self.student_tree.insert("", "end", values=(student["name"], student["email"]))

        names = [student["name"] for student in students]
        self.recipient_combo["values"] = names
        self._update_status(f"Loaded {len(students)} student(s).")

        if names:
            self.recipient_combo.current(0)
            self.recipient_var.set(names[0])
            self._set_recipient_details(names[0])

    def on_student_select(self, event):
        selected_item = self.student_tree.selection()
        if not selected_item:
            return
        values = self.student_tree.item(selected_item[0], "values")
        if not values:
            return
        self.selected_student_name = values[0]
        self.name_var.set(values[0])
        self.email_var.set(values[1])
        self._set_recipient_details(values[0])

    def _set_recipient_details(self, student_name):
        students = load_students()
        student = next((item for item in students if item["name"] == student_name), None)
        if student:
            self.recipient_var.set(student_name)
            self.recipient_combo.set(student_name)

    def add_student_from_form(self):
        try:
            add_student(self.name_var.get(), self.email_var.get())
            self._log_activity(f"Added student {self.name_var.get()}")
            self.refresh_students()
            self._update_status("Student added successfully.")
            messagebox.showinfo("Success", "Student added successfully.")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def update_student_from_form(self):
        if not self.selected_student_name:
            messagebox.showwarning("Selection Required", "Select a student first.")
            return
        try:
            update_student(self.selected_student_name, self.name_var.get(), self.email_var.get())
            self._log_activity(f"Updated student {self.selected_student_name}")
            self.refresh_students()
            self._update_status("Student updated successfully.")
            messagebox.showinfo("Success", "Student updated successfully.")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def delete_selected_student(self):
        if not self.selected_student_name:
            messagebox.showwarning("Selection Required", "Select a student first.")
            return
        try:
            delete_student(self.selected_student_name)
            self._log_activity(f"Deleted student {self.selected_student_name}")
            self.selected_student_name = ""
            self.name_var.set("")
            self.email_var.set("")
            self.refresh_students()
            self._update_status("Student deleted successfully.")
            messagebox.showinfo("Success", "Student deleted successfully.")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def send_selected_email(self):
        student_name = self.recipient_var.get().strip()
        if not student_name:
            messagebox.showwarning("Selection Required", "Choose a student recipient first.")
            return

        subject = self.subject_var.get().strip() or "Fee Reminder"
        body = self.body_text.get("1.0", tk.END).strip()

        try:
            send_personalized_email(student_name, subject, body, status_callback=self._log_activity)
            self._update_status(f"Email sent to {student_name}.")
            messagebox.showinfo("Success", f"Email sent to {student_name}.")
        except Exception as exc:
            self._log_activity(f"Failed: {exc}")
            messagebox.showerror("Error", str(exc))

    def send_bulk_email(self):
        subject = self.subject_var.get().strip() or "Fee Reminder"
        body = self.body_text.get("1.0", tk.END).strip()

        try:
            count = send_email_to_all(subject, body, status_callback=self._log_activity)
            self._update_status(f"Completed. {count} email(s) processed.")
            messagebox.showinfo("Success", f"Completed. {count} email(s) processed.")
        except Exception as exc:
            self._log_activity(f"Failed: {exc}")
            messagebox.showerror("Error", str(exc))

    def save_credentials(self):
        email = self.sender_email_var.get().strip()
        password = self.sender_password_var.get().strip()

        if not email or not password:
            messagebox.showwarning("Missing Details", "Both email and password are required.")
            return

        save_email_config(email, password)
        self._log_activity("Saved email credentials and updated the config file.")
        self._update_status("Credentials saved successfully.")
        messagebox.showinfo("Success", "Credentials saved successfully.")


def main():
    root = tk.Tk()
    app = EmailAutomationApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
