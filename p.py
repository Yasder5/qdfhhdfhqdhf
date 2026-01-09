# Git Manager – Interface graphique moderne (style Apple)
# Dépendances : Python 3, git installé
# pip install customtkinter

import customtkinter as ctk
from tkinter import filedialog, messagebox
import subprocess

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

class GitGUI(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Git Manager")
        self.geometry("950x680")
        self.minsize(950, 680)

        # Variables
        self.repo_path = ctk.StringVar()
        self.commit_msg = ctk.StringVar()
        self.branch_name = ctk.StringVar()
        self.current_branch = ctk.StringVar(value="Branche : main")
        self.branch_list = ctk.StringVar(value="main")
        self.remote_url = ctk.StringVar()

        self.build_ui()

    # ================= UI =================
    def build_ui(self):
        # Header
        header = ctk.CTkFrame(self, corner_radius=0)
        header.pack(fill="x")
        ctk.CTkLabel(header, text="Git Manager", font=("SF Pro Display", 28, "bold")).pack(pady=18)

        # Repo
        self.section_repo()
        self.section_actions()
        self.section_remote()
        self.section_commit()
        self.section_branches()
        self.section_output()

    def section_repo(self):
        frame = ctk.CTkFrame(self)
        frame.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(frame, text="Dépôt Git", font=("SF Pro Text", 16, "bold")).pack(anchor="w", padx=10, pady=5)

        inner = ctk.CTkFrame(frame, fg_color="transparent")
        inner.pack(fill="x", padx=10, pady=10)
        ctk.CTkEntry(inner, textvariable=self.repo_path).pack(side="left", fill="x", expand=True)
        ctk.CTkButton(inner, text="Parcourir", width=130, command=self.select_repo).pack(side="left", padx=10)

        ctk.CTkLabel(self, textvariable=self.current_branch, font=("SF Pro Text", 14)).pack(anchor="w", padx=30)

    def section_actions(self):
        frame = ctk.CTkFrame(self)
        frame.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(frame, text="Actions rapides", font=("SF Pro Text", 16, "bold")).pack(anchor="w", padx=10, pady=5)

        inner = ctk.CTkFrame(frame, fg_color="transparent")
        inner.pack(padx=10, pady=10)
        for txt, cmd in [
            ("Init", self.git_init),
            ("Add .", self.git_add),
            ("Status", self.git_status)
        ]:
            ctk.CTkButton(inner, text=txt, width=120, command=cmd).pack(side="left", padx=8)

    def section_remote(self):
        frame = ctk.CTkFrame(self)
        frame.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(frame, text="Remote (origin)", font=("SF Pro Text", 16, "bold")).pack(anchor="w", padx=10, pady=5)

        ctk.CTkEntry(frame, textvariable=self.remote_url, placeholder_text="https://github.com/user/repo.git").pack(fill="x", padx=10, pady=5)

        inner = ctk.CTkFrame(frame, fg_color="transparent")
        inner.pack(padx=10, pady=10)
        for txt, cmd in [
            ("Set origin", self.git_set_remote),
            ("Pull", self.git_pull),
            ("Push", self.git_push)
        ]:
            ctk.CTkButton(inner, text=txt, width=120, command=cmd).pack(side="left", padx=8)

    def section_commit(self):
        frame = ctk.CTkFrame(self)
        frame.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(frame, text="Commit", font=("SF Pro Text", 16, "bold")).pack(anchor="w", padx=10, pady=5)

        ctk.CTkEntry(frame, textvariable=self.commit_msg, placeholder_text="Message de commit").pack(fill="x", padx=10, pady=5)
        ctk.CTkButton(frame, text="Commit + Push", command=self.git_commit_push).pack(pady=10)

    def section_branches(self):
        frame = ctk.CTkFrame(self)
        frame.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(frame, text="Branches", font=("SF Pro Text", 16, "bold")).pack(anchor="w", padx=10, pady=5)

        selector = ctk.CTkFrame(frame, fg_color="transparent")
        selector.pack(fill="x", padx=10, pady=5)
        self.branch_menu = ctk.CTkOptionMenu(selector, variable=self.branch_list, values=["main"], width=300)
        self.branch_menu.pack(side="left", padx=5)
        ctk.CTkButton(selector, text="Changer", width=120, command=self.git_checkout_selected).pack(side="left", padx=10)

        inner = ctk.CTkFrame(frame, fg_color="transparent")
        inner.pack(fill="x", padx=10, pady=10)
        ctk.CTkEntry(inner, textvariable=self.branch_name, placeholder_text="Nouvelle branche").pack(side="left", fill="x", expand=True, padx=5)
        ctk.CTkButton(inner, text="Créer", width=100, command=self.git_create_branch).pack(side="left", padx=5)
        ctk.CTkButton(inner, text="Merge", width=100, command=self.git_merge).pack(side="left", padx=5)

    def section_output(self):
        self.output = ctk.CTkTextbox(self, height=160)
        self.output.pack(fill="both", expand=True, padx=20, pady=15)

    # ================= Git logic =================
    def run_git(self, cmd):
        if not self.repo_path.get():
            messagebox.showerror("Erreur", "Aucun dépôt sélectionné")
            return
        try:
            out = subprocess.check_output(cmd, cwd=self.repo_path.get(), shell=True, stderr=subprocess.STDOUT, text=True)
            self.output.insert("end", f"$ {cmd}\n{out}\n")
            self.update_branch()
        except subprocess.CalledProcessError as e:
            output = e.output
            self.output.insert("end", output + "\n")
            # Si le push échoue car branche sans upstream, on corrige automatiquement
            if 'no upstream branch' in output.lower() and 'push' in cmd.lower():
                current = self.branch_list.get()
                self.run_git(f"git push -u origin {current}")

    def select_repo(self):
        path = filedialog.askdirectory()
        if path:
            self.repo_path.set(path)
            self.update_branch()

    def update_branch(self):
        try:
            b = subprocess.check_output("git branch --show-current", cwd=self.repo_path.get(), shell=True, text=True).strip()
            if not b:
                b = "main"
            self.current_branch.set(f"Branche : {b}")
            self.update_branch_list()
        except:
            self.current_branch.set("Branche : main")

    def update_branch_list(self):
        try:
            branches = subprocess.check_output(
                "git branch --format='%(refname:short)'",
                cwd=self.repo_path.get(), shell=True, text=True
            ).splitlines()
            if branches:
                self.branch_menu.configure(values=branches)
                self.branch_list.set(branches[0])
        except:
            pass

    # ===== Commands =====
    def git_init(self): self.run_git("git init -b main")
    def git_add(self): self.run_git("git add .")
    def git_status(self): self.run_git("git status")

    def git_set_remote(self):
        if not self.remote_url.get():
            messagebox.showerror("Erreur", "URL du remote manquante")
            return
        self.run_git("git remote remove origin")
        self.run_git(f"git remote add origin {self.remote_url.get()}")

    def git_pull(self): self.run_git("git pull origin")
    def git_push(self): self.run_git("git push origin")

    def git_commit_push(self):
        if not self.commit_msg.get():
            messagebox.showerror("Erreur", "Message de commit vide")
            return
        self.git_add()
        self.run_git(f'git commit -m "{self.commit_msg.get()}"')
        self.git_push()

    def git_create_branch(self): self.run_git(f"git branch {self.branch_name.get()}")
    def git_checkout_selected(self): self.run_git(f"git checkout {self.branch_list.get()}")
    def git_merge(self): self.run_git(f"git merge {self.branch_name.get()}")


if __name__ == '__main__':
    app = GitGUI()
    app.mainloop()