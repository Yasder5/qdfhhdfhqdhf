# Interface graphique Git – Style moderne type Apple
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
        self.geometry("900x600")
        self.minsize(900, 600)

        self.repo_path = ctk.StringVar()
        self.commit_msg = ctk.StringVar()
        self.branch_name = ctk.StringVar()
        self.current_branch = ctk.StringVar(value="Branche : —")

        self.build_ui()

    def build_ui(self):
        # Header
        header = ctk.CTkFrame(self, corner_radius=0)
        header.pack(fill="x")
        ctk.CTkLabel(header, text="Git Manager", font=("SF Pro Display", 26, "bold")).pack(pady=15)

        # Repo selection
        repo_frame = ctk.CTkFrame(self)
        repo_frame.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(repo_frame, text="Répertoire Git").pack(anchor="w", padx=10, pady=(10, 0))
        repo_inner = ctk.CTkFrame(repo_frame, fg_color="transparent")
        repo_inner.pack(fill="x", padx=10, pady=10)
        ctk.CTkEntry(repo_inner, textvariable=self.repo_path).pack(side="left", fill="x", expand=True)
        ctk.CTkButton(repo_inner, text="Parcourir", width=120, command=self.select_repo).pack(side="left", padx=10)

        # Branch info
        ctk.CTkLabel(self, textvariable=self.current_branch, font=("SF Pro Text", 14)).pack(anchor="w", padx=30, pady=5)

        # Actions
        actions = ctk.CTkFrame(self)
        actions.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(actions, text="Actions rapides", font=("SF Pro Text", 16, "bold")).pack(anchor="w", padx=10, pady=5)
        btns = ctk.CTkFrame(actions, fg_color="transparent")
        btns.pack(padx=10, pady=10)
        for txt, cmd in [("Init", self.git_init), ("Status", self.git_status), ("Pull", self.git_pull)]:
            ctk.CTkButton(btns, text=txt, width=120, command=cmd).pack(side="left", padx=10)

        # Commit
        commit = ctk.CTkFrame(self)
        commit.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(commit, text="Commit", font=("SF Pro Text", 16, "bold")).pack(anchor="w", padx=10, pady=5)
        ctk.CTkEntry(commit, textvariable=self.commit_msg, placeholder_text="Message de commit").pack(fill="x", padx=10, pady=5)
        ctk.CTkButton(commit, text="Commit + Push", command=self.git_commit_push).pack(pady=10)

        # Branches
        branch = ctk.CTkFrame(self)
        branch.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(branch, text="Branches", font=("SF Pro Text", 16, "bold")).pack(anchor="w", padx=10, pady=5)

        # Existing branches selector
        selector = ctk.CTkFrame(branch, fg_color="transparent")
        selector.pack(fill="x", padx=10, pady=5)
        self.branch_list = ctk.StringVar(value="—")
        self.branch_menu = ctk.CTkOptionMenu(selector, variable=self.branch_list, values=["—"], width=300)
        self.branch_menu.pack(side="left", padx=5)
        ctk.CTkButton(selector, text="Changer", width=120, command=self.git_checkout_selected).pack(side="left", padx=10)

        # Create / merge
        binner = ctk.CTkFrame(branch, fg_color="transparent")
        binner.pack(fill="x", padx=10, pady=10)
        ctk.CTkEntry(binner, textvariable=self.branch_name, placeholder_text="Nouvelle branche").pack(side="left", fill="x", expand=True, padx=5)
        ctk.CTkButton(binner, text="Créer", width=100, command=self.git_create_branch).pack(side="left", padx=5)
        ctk.CTkButton(binner, text="Merge", width=100, command=self.git_merge).pack(side="left", padx=5)

        # Output
        self.output = ctk.CTkTextbox(self, height=140)
        self.output.pack(fill="both", expand=True, padx=20, pady=15)

    def run_git(self, cmd):
        if not self.repo_path.get():
            messagebox.showerror("Erreur", "Aucun dépôt sélectionné")
            return
        try:
            out = subprocess.check_output(cmd, cwd=self.repo_path.get(), shell=True, stderr=subprocess.STDOUT, text=True)
            self.output.insert("end", out + "\n")
            self.update_branch()
        except subprocess.CalledProcessError as e:
            self.output.insert("end", e.output + "\n")

    def select_repo(self):
        path = filedialog.askdirectory()
        if path:
            self.repo_path.set(path)
            self.update_branch()

    def update_branch(self):
        try:
            b = subprocess.check_output("git branch --show-current", cwd=self.repo_path.get(), shell=True, text=True).strip()
            self.current_branch.set(f"Branche : {b}")
            self.update_branch_list()
        except:
            self.current_branch.set("Branche : —")

    def git_init(self): self.run_git("git init")
    def git_status(self): self.run_git("git status")
    def git_pull(self): self.run_git("git pull")

    def git_commit_push(self):
        if not self.commit_msg.get():
            messagebox.showerror("Erreur", "Message de commit vide")
            return
        self.run_git("git add .")
        self.run_git(f'git commit -m "{self.commit_msg.get()}"')
        self.run_git("git push")

    def git_create_branch(self): self.run_git(f"git branch {self.branch_name.get()}")
    def git_checkout_branch(self): self.run_git(f"git checkout {self.branch_name.get()}")
    def update_branch_list(self):
        try:
            branches = subprocess.check_output("git branch --format='%(refname:short)'", cwd=self.repo_path.get(), shell=True, text=True).splitlines()
            if branches:
                self.branch_menu.configure(values=branches)
                self.branch_list.set(branches[0])
        except:
            pass

    def git_checkout_selected(self):
        if self.branch_list.get() and self.branch_list.get() != "—":
            self.run_git(f"git checkout {self.branch_list.get()}")

    def git_merge(self): self.run_git(f"git merge {self.branch_name.get()}")


if __name__ == '__main__':
    app = GitGUI()
    app.mainloop()
