import os
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from decimal import Decimal

import mysql.connector
from dotenv import load_dotenv

from banking_core import (
    calculate_balance,
    parse_money,
    validate_database_name,
    verify_admin_password,
)

load_dotenv()

class BankingManagementSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("SecureBank Management System — Educational Demo")
        self.root.geometry("1400x800")
        self.root.configure(bg="#1e293b")
        
        # Database connection
        self.db = None
        self.cursor = None
        if not self.setup_database():
            self.root.after(100, self.root.destroy)
            return
        
        # Login screen
        self.show_login()
    
    def setup_database(self):
        """Connect using local environment settings and create the demo schema."""
        try:
            db_password = os.getenv("DB_PASSWORD")
            if not db_password:
                raise RuntimeError(
                    "DB_PASSWORD is missing. Copy .env.example to .env "
                    "and configure your local MySQL password."
                )

            database_name = validate_database_name(
                os.getenv("DB_NAME", "banking_system")
            )
            self.db = mysql.connector.connect(
                host=os.getenv("DB_HOST", "localhost"),
                port=int(os.getenv("DB_PORT", "3306")),
                user=os.getenv("DB_USER", "root"),
                password=db_password,
                connection_timeout=10,
            )
            self.cursor = self.db.cursor()
            self.cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{database_name}`"
            )
            self.cursor.execute(f"USE `{database_name}`")

            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS accounts (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    account_number VARCHAR(20) NOT NULL UNIQUE,
                    holder_name VARCHAR(100) NOT NULL,
                    account_type VARCHAR(20) NOT NULL,
                    balance DECIMAL(15,2) NOT NULL DEFAULT 0.00,
                    email VARCHAR(100) NOT NULL,
                    phone VARCHAR(20) NOT NULL,
                    address TEXT NOT NULL,
                    created_date DATE NOT NULL,
                    status VARCHAR(20) NOT NULL DEFAULT 'Active'
                )
            """)

            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS transactions (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    account_number VARCHAR(20) NOT NULL,
                    transaction_type VARCHAR(20) NOT NULL,
                    amount DECIMAL(15,2) NOT NULL,
                    transaction_date DATETIME NOT NULL,
                    description TEXT,
                    CONSTRAINT fk_transactions_account
                        FOREIGN KEY (account_number)
                        REFERENCES accounts(account_number)
                )
            """)
            self.db.commit()
            print("Database setup completed successfully.")
            return True

        except (mysql.connector.Error, RuntimeError, ValueError) as err:
            if self.db and self.db.is_connected():
                self.db.close()
            self.db = None
            self.cursor = None
            messagebox.showerror(
                "Database Configuration Error",
                f"Could not initialize the demo database. Check .env and MySQL settings.\\n\\n{err}"
            )
            return False

    def show_login(self):
        """Display login screen"""
        # Clear window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Login frame
        login_frame = tk.Frame(self.root, bg="#0f172a", width=400, height=500)
        login_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        # Logo/Title
        title_label = tk.Label(
            login_frame,
            text="🏦 SecureBank",
            font=("Helvetica", 32, "bold"),
            bg="#0f172a",
            fg="#3b82f6"
        )
        title_label.pack(pady=(40, 10))
        
        subtitle = tk.Label(
            login_frame,
            text="Management System",
            font=("Helvetica", 14),
            bg="#0f172a",
            fg="#94a3b8"
        )
        subtitle.pack(pady=(0, 40))
        
        # Password label
        password_label = tk.Label(
            login_frame,
            text="Administrator Password",
            font=("Helvetica", 11),
            bg="#0f172a",
            fg="#e2e8f0"
        )
        password_label.pack(pady=(0, 10))
        
        # Password entry
        self.password_entry = tk.Entry(
            login_frame,
            font=("Helvetica", 12),
            show="●",
            width=25,
            bg="#1e293b",
            fg="#ffffff",
            insertbackground="#ffffff",
            relief="flat",
            bd=0
        )
        self.password_entry.pack(pady=(0, 5), ipady=10)
        
        # Border effect
        border_frame = tk.Frame(login_frame, bg="#3b82f6", height=2)
        border_frame.pack(fill="x", padx=50)
        
        # Login button
        login_btn = tk.Button(
            login_frame,
            text="LOGIN",
            font=("Helvetica", 12, "bold"),
            bg="#3b82f6",
            fg="#ffffff",
            activebackground="#2563eb",
            activeforeground="#ffffff",
            cursor="hand2",
            relief="flat",
            bd=0,
            width=25,
            command=self.authenticate
        )
        login_btn.pack(pady=(30, 20), ipady=10)
        
        # Bind Enter key
        self.password_entry.bind("<Return>", lambda e: self.authenticate())
        self.password_entry.focus()
    
    def authenticate(self):
        """Authenticate the local administrator using an environment secret."""
        configured_password = os.getenv("BANK_ADMIN_PASSWORD")
        entered_password = self.password_entry.get()

        if not configured_password:
            messagebox.showerror(
                "Configuration Error",
                "BANK_ADMIN_PASSWORD is not configured. Set it in your local .env file."
            )
            return

        if verify_admin_password(entered_password, configured_password):
            self.show_main_dashboard()
        else:
            messagebox.showerror("Login Failed", "Incorrect password.")
            self.password_entry.delete(0, tk.END)

    def show_main_dashboard(self):
        """Display main dashboard"""
        # Clear window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Sidebar
        sidebar = tk.Frame(self.root, bg="#0f172a", width=250)
        sidebar.pack(side="left", fill="y")
        
        # Logo in sidebar
        logo_frame = tk.Frame(sidebar, bg="#0f172a")
        logo_frame.pack(pady=30)
        
        logo_label = tk.Label(
            logo_frame,
            text="🏦 SecureBank",
            font=("Helvetica", 18, "bold"),
            bg="#0f172a",
            fg="#3b82f6"
        )
        logo_label.pack()
        
        # Navigation buttons
        nav_buttons = [
            ("📊 Dashboard", self.show_dashboard),
            ("👥 Accounts", self.show_accounts),
            ("💳 Transactions", self.show_transactions),
            ("➕ New Account", self.create_account),
            ("💰 Make Transaction", self.make_transaction),
            ("🚪 Logout", self.show_login)
        ]
        
        for text, command in nav_buttons:
            btn = tk.Button(
                sidebar,
                text=text,
                font=("Helvetica", 11),
                bg="#1e293b",
                fg="#e2e8f0",
                activebackground="#334155",
                activeforeground="#ffffff",
                cursor="hand2",
                relief="flat",
                bd=0,
                anchor="w",
                padx=20,
                command=command
            )
            btn.pack(fill="x", pady=5, padx=15, ipady=12)
        
        # Main content area
        self.content_frame = tk.Frame(self.root, bg="#1e293b")
        self.content_frame.pack(side="right", fill="both", expand=True)
        
        # Show dashboard by default
        self.show_dashboard()
    
    def show_dashboard(self):
        """Display dashboard with statistics"""
        # Clear content
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # Header
        header = tk.Label(
            self.content_frame,
            text="Dashboard Overview",
            font=("Helvetica", 24, "bold"),
            bg="#1e293b",
            fg="#ffffff"
        )
        header.pack(pady=30, padx=30, anchor="w")
        
        # Statistics frame
        stats_frame = tk.Frame(self.content_frame, bg="#1e293b")
        stats_frame.pack(fill="x", padx=30)
        
        # Get statistics
        self.cursor.execute("SELECT COUNT(*) FROM accounts WHERE status='Active'")
        total_accounts = self.cursor.fetchone()[0]
        
        self.cursor.execute("SELECT SUM(balance) FROM accounts WHERE status='Active'")
        total_balance = self.cursor.fetchone()[0] or 0
        
        self.cursor.execute("SELECT COUNT(*) FROM transactions WHERE transaction_type='Deposit'")
        total_deposits = self.cursor.fetchone()[0]
        
        self.cursor.execute("SELECT COUNT(*) FROM transactions WHERE transaction_type='Withdrawal'")
        total_withdrawals = self.cursor.fetchone()[0]
        
        # Stat cards
        stats = [
            ("Total Accounts", str(total_accounts), "#3b82f6", "👥"),
            ("Total Balance", f"₹{total_balance:,.2f}", "#10b981", "💰"),
            ("Total Deposits", str(total_deposits), "#8b5cf6", "📈"),
            ("Total Withdrawals", str(total_withdrawals), "#ef4444", "📉")
        ]
        
        for i, (title, value, color, icon) in enumerate(stats):
            card = tk.Frame(stats_frame, bg="#0f172a", relief="flat", bd=0)
            card.grid(row=0, column=i, padx=10, pady=10, sticky="nsew")
            stats_frame.columnconfigure(i, weight=1)
            
            icon_label = tk.Label(
                card,
                text=icon,
                font=("Helvetica", 32),
                bg="#0f172a",
                fg=color
            )
            icon_label.pack(pady=(20, 5))
            
            value_label = tk.Label(
                card,
                text=value,
                font=("Helvetica", 20, "bold"),
                bg="#0f172a",
                fg="#ffffff"
            )
            value_label.pack(pady=5)
            
            title_label = tk.Label(
                card,
                text=title,
                font=("Helvetica", 11),
                bg="#0f172a",
                fg="#94a3b8"
            )
            title_label.pack(pady=(5, 20))
        
        # Recent transactions
        recent_label = tk.Label(
            self.content_frame,
            text="Recent Transactions",
            font=("Helvetica", 18, "bold"),
            bg="#1e293b",
            fg="#ffffff"
        )
        recent_label.pack(pady=(40, 20), padx=30, anchor="w")
        
        # Transactions table
        table_frame = tk.Frame(self.content_frame, bg="#0f172a")
        table_frame.pack(fill="both", expand=True, padx=30, pady=(0, 30))
        
        columns = ("ID", "Account", "Type", "Amount", "Date")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=10)
        
        # Configure columns
        tree.column("ID", width=50, anchor="center")
        tree.column("Account", width=150, anchor="center")
        tree.column("Type", width=150, anchor="center")
        tree.column("Amount", width=150, anchor="e")
        tree.column("Date", width=200, anchor="center")
        
        for col in columns:
            tree.heading(col, text=col)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        # Get recent transactions
        self.cursor.execute("""
            SELECT id, account_number, transaction_type, amount, transaction_date 
            FROM transactions 
            ORDER BY transaction_date DESC 
            LIMIT 10
        """)
        
        for row in self.cursor.fetchall():
            tree.insert("", "end", values=row)
        
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Style the treeview
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview",
                       background="#0f172a",
                       foreground="#ffffff",
                       fieldbackground="#0f172a",
                       borderwidth=0)
        style.configure("Treeview.Heading",
                       background="#1e293b",
                       foreground="#ffffff",
                       borderwidth=0)
        style.map("Treeview", background=[("selected", "#3b82f6")])
    
    def show_accounts(self):
        """Display all accounts"""
        # Clear content
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # Header
        header_frame = tk.Frame(self.content_frame, bg="#1e293b")
        header_frame.pack(fill="x", pady=30, padx=30)
        
        header = tk.Label(
            header_frame,
            text="Account Management",
            font=("Helvetica", 24, "bold"),
            bg="#1e293b",
            fg="#ffffff"
        )
        header.pack(side="left")
        
        # Search
        search_frame = tk.Frame(header_frame, bg="#1e293b")
        search_frame.pack(side="right")
        
        search_entry = tk.Entry(
            search_frame,
            font=("Helvetica", 11),
            bg="#0f172a",
            fg="#ffffff",
            insertbackground="#ffffff",
            relief="flat",
            bd=0,
            width=30
        )
        search_entry.pack(side="left", ipady=8, padx=(0, 10))
        
        search_btn = tk.Button(
            search_frame,
            text="🔍 Search",
            font=("Helvetica", 10, "bold"),
            bg="#3b82f6",
            fg="#ffffff",
            cursor="hand2",
            relief="flat",
            bd=0,
            command=lambda: self.search_accounts(search_entry.get(), tree)
        )
        search_btn.pack(side="left", ipady=8, padx=5)
        
        # Table
        table_frame = tk.Frame(self.content_frame, bg="#0f172a")
        table_frame.pack(fill="both", expand=True, padx=30, pady=(0, 30))
        
        columns = ("Account #", "Name", "Type", "Balance", "Email", "Phone", "Status")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=20)
        
        # Configure columns
        tree.column("Account #", width=120, anchor="center")
        tree.column("Name", width=180)
        tree.column("Type", width=100, anchor="center")
        tree.column("Balance", width=120, anchor="e")
        tree.column("Email", width=200)
        tree.column("Phone", width=130)
        tree.column("Status", width=100, anchor="center")
        
        for col in columns:
            tree.heading(col, text=col)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        # Load accounts
        self.load_accounts(tree)
        
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Action buttons
        btn_frame = tk.Frame(self.content_frame, bg="#1e293b")
        btn_frame.pack(fill="x", padx=30, pady=(0, 30))
        
        delete_btn = tk.Button(
            btn_frame,
            text="🗑️ Delete Account",
            font=("Helvetica", 11, "bold"),
            bg="#ef4444",
            fg="#ffffff",
            cursor="hand2",
            relief="flat",
            bd=0,
            command=lambda: self.delete_account(tree)
        )
        delete_btn.pack(side="right", ipady=10, ipadx=20)
    
    def load_accounts(self, tree):
        """Load all accounts into tree"""
        for item in tree.get_children():
            tree.delete(item)
        
        self.cursor.execute("SELECT account_number, holder_name, account_type, balance, email, phone, status FROM accounts")
        for row in self.cursor.fetchall():
            tree.insert("", "end", values=row)
    
    def search_accounts(self, term, tree):
        """Search accounts"""
        for item in tree.get_children():
            tree.delete(item)
        
        query = """
            SELECT account_number, holder_name, account_type, balance, email, phone, status 
            FROM accounts 
            WHERE account_number LIKE %s OR holder_name LIKE %s
        """
        search_term = f"%{term}%"
        self.cursor.execute(query, (search_term, search_term))
        
        for row in self.cursor.fetchall():
            tree.insert("", "end", values=row)
    
    def delete_account(self, tree):
        """Delete selected account"""
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select an account to delete")
            return
        
        account_number = tree.item(selected[0])['values'][0]
        
        if messagebox.askyesno("Confirm Delete", f"Delete account {account_number}?"):
            try:
                self.cursor.execute("DELETE FROM transactions WHERE account_number = %s", (account_number,))
                self.cursor.execute("DELETE FROM accounts WHERE account_number = %s", (account_number,))
                self.db.commit()
                messagebox.showinfo("Success", "Account deleted successfully!")
                self.load_accounts(tree)
            except mysql.connector.Error as err:
                self.db.rollback()
                messagebox.showerror("Database Error", f"Error deleting account: {err}")
    
    def show_transactions(self):
        """Display all transactions"""
        # Clear content
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # Header
        header = tk.Label(
            self.content_frame,
            text="Transaction History",
            font=("Helvetica", 24, "bold"),
            bg="#1e293b",
            fg="#ffffff"
        )
        header.pack(pady=30, padx=30, anchor="w")
        
        # Table
        table_frame = tk.Frame(self.content_frame, bg="#0f172a")
        table_frame.pack(fill="both", expand=True, padx=30, pady=(0, 30))
        
        columns = ("ID", "Account #", "Type", "Amount", "Date", "Description")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=25)
        
        # Configure columns
        tree.column("ID", width=60, anchor="center")
        tree.column("Account #", width=120, anchor="center")
        tree.column("Type", width=120, anchor="center")
        tree.column("Amount", width=150, anchor="e")
        tree.column("Date", width=180, anchor="center")
        tree.column("Description", width=300)
        
        for col in columns:
            tree.heading(col, text=col)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        # Load transactions
        self.cursor.execute("""
            SELECT id, account_number, transaction_type, amount, transaction_date, description 
            FROM transactions 
            ORDER BY transaction_date DESC
        """)
        
        for row in self.cursor.fetchall():
            tree.insert("", "end", values=row)
        
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def create_account(self):
        """Create new account dialog"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Create New Account")
        dialog.geometry("500x600")
        dialog.configure(bg="#1e293b")
        dialog.resizable(False, False)
        
        # Title
        title = tk.Label(
            dialog,
            text="New Account Registration",
            font=("Helvetica", 18, "bold"),
            bg="#1e293b",
            fg="#ffffff"
        )
        title.pack(pady=20)
        
        # Form frame
        form_frame = tk.Frame(dialog, bg="#1e293b")
        form_frame.pack(padx=40, pady=20, fill="both", expand=True)
        
        # Form fields
        fields = [
            ("Account Number:", "account_number"),
            ("Holder Name:", "holder_name"),
            ("Email:", "email"),
            ("Phone:", "phone"),
            ("Address:", "address"),
            ("Initial Balance:", "balance")
        ]
        
        entries = {}
        
        for i, (label, key) in enumerate(fields):
            lbl = tk.Label(
                form_frame,
                text=label,
                font=("Helvetica", 11),
                bg="#1e293b",
                fg="#e2e8f0"
            )
            lbl.grid(row=i, column=0, sticky="w", pady=10)
            
            entry = tk.Entry(
                form_frame,
                font=("Helvetica", 11),
                bg="#0f172a",
                fg="#ffffff",
                insertbackground="#ffffff",
                relief="flat",
                bd=0
            )
            entry.grid(row=i, column=1, sticky="ew", pady=10, ipady=8)
            entries[key] = entry
        
        form_frame.columnconfigure(1, weight=1)
        
        # Account type
        lbl = tk.Label(
            form_frame,
            text="Account Type:",
            font=("Helvetica", 11),
            bg="#1e293b",
            fg="#e2e8f0"
        )
        lbl.grid(row=len(fields), column=0, sticky="w", pady=10)
        
        account_type = ttk.Combobox(
            form_frame,
            values=["Savings", "Checking", "Business"],
            state="readonly",
            font=("Helvetica", 11)
        )
        account_type.set("Savings")
        account_type.grid(row=len(fields), column=1, sticky="ew", pady=10, ipady=8)
        
        # Create button
        def submit():
            try:
                data = {key: entry.get().strip() for key, entry in entries.items()}
                if not all(data.values()):
                    messagebox.showwarning("Warning", "Please fill all fields.")
                    return

                if account_type.get() not in ("Savings", "Checking", "Business"):
                    messagebox.showerror("Invalid account type", "Choose a valid account type.")
                    return

                opening_balance = parse_money(data["balance"], allow_zero=True)

                self.cursor.execute("""
                    INSERT INTO accounts 
                    (account_number, holder_name, account_type, balance, email, phone, address, created_date, status)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    data['account_number'],
                    data['holder_name'],
                    account_type.get(),
                    opening_balance,
                    data['email'],
                    data['phone'],
                    data['address'],
                    datetime.now().date(),
                    'Active'
                ))
                
                self.db.commit()
                messagebox.showinfo("Success", "Account created successfully!")
                dialog.destroy()
                self.show_accounts()
                
            except mysql.connector.Error as err:
                messagebox.showerror("Error", f"Error creating account: {err}")
        
        create_btn = tk.Button(
            dialog,
            text="CREATE ACCOUNT",
            font=("Helvetica", 12, "bold"),
            bg="#3b82f6",
            fg="#ffffff",
            cursor="hand2",
            relief="flat",
            bd=0,
            command=submit
        )
        create_btn.pack(pady=20, ipady=12, ipadx=40)
    
    def make_transaction(self):
        """Make transaction dialog"""
        dialog = tk.Toplevel(self.root)
        dialog.title("New Transaction")
        dialog.geometry("500x500")
        dialog.configure(bg="#1e293b")
        dialog.resizable(False, False)
        
        # Title
        title = tk.Label(
            dialog,
            text="New Transaction",
            font=("Helvetica", 18, "bold"),
            bg="#1e293b",
            fg="#ffffff"
        )
        title.pack(pady=20)
        
        # Form frame
        form_frame = tk.Frame(dialog, bg="#1e293b")
        form_frame.pack(padx=40, pady=20, fill="both", expand=True)
        
        # Account number
        lbl1 = tk.Label(
            form_frame,
            text="Account Number:",
            font=("Helvetica", 11),
            bg="#1e293b",
            fg="#e2e8f0"
        )
        lbl1.grid(row=0, column=0, sticky="w", pady=15)
        
        account_entry = tk.Entry(
            form_frame,
            font=("Helvetica", 11),
            bg="#0f172a",
            fg="#ffffff",
            insertbackground="#ffffff",
            relief="flat",
            bd=0
        )
        account_entry.grid(row=0, column=1, sticky="ew", pady=15, ipady=8)
        
        # Transaction type
        lbl2 = tk.Label(
            form_frame,
            text="Transaction Type:",
            font=("Helvetica", 11),
            bg="#1e293b",
            fg="#e2e8f0"
        )
        lbl2.grid(row=1, column=0, sticky="w", pady=15)
        
        trans_type = ttk.Combobox(
            form_frame,
            values=["Deposit", "Withdrawal"],
            state="readonly",
            font=("Helvetica", 11)
        )
        trans_type.set("Deposit")
        trans_type.grid(row=1, column=1, sticky="ew", pady=15, ipady=8)
        
        # Amount
        lbl3 = tk.Label(
            form_frame,
            text="Amount:",
            font=("Helvetica", 11),
            bg="#1e293b",
            fg="#e2e8f0"
        )
        lbl3.grid(row=2, column=0, sticky="w", pady=15)
        
        amount_entry = tk.Entry(
            form_frame,
            font=("Helvetica", 11),
            bg="#0f172a",
            fg="#ffffff",
            insertbackground="#ffffff",
            relief="flat",
            bd=0
        )
        amount_entry.grid(row=2, column=1, sticky="ew", pady=15, ipady=8)
        
        # Description
        lbl4 = tk.Label(
            form_frame,
            text="Description:",
            font=("Helvetica", 11),
            bg="#1e293b",
            fg="#e2e8f0"
        )
        lbl4.grid(row=3, column=0, sticky="w", pady=15)
        
        desc_entry = tk.Entry(
            form_frame,
            font=("Helvetica", 11),
            bg="#0f172a",
            fg="#ffffff",
            insertbackground="#ffffff",
            relief="flat",
            bd=0
        )
        desc_entry.grid(row=3, column=1, sticky="ew", pady=15, ipady=8)
        
        form_frame.columnconfigure(1, weight=1)
        
        # Submit button
        def submit():
            try:
                account_num = account_entry.get().strip()
                amount = parse_money(amount_entry.get())
                trans = trans_type.get()
                desc = desc_entry.get().strip()

                if not account_num:
                    messagebox.showerror("Invalid input", "Account number is required.")
                    return
                if trans not in ("Deposit", "Withdrawal"):
                    messagebox.showerror("Invalid transaction", "Choose Deposit or Withdrawal.")
                    return

                # Lock the account row so concurrent demo transactions cannot
                # calculate from the same stale balance.
                self.db.start_transaction()
                self.cursor.execute(
                    "SELECT balance FROM accounts WHERE account_number = %s FOR UPDATE",
                    (account_num,)
                )
                result = self.cursor.fetchone()

                if not result:
                    self.db.rollback()
                    messagebox.showerror("Error", "Account not found.")
                    return

                new_balance = calculate_balance(result[0], amount, trans)

                self.cursor.execute(
                    "UPDATE accounts SET balance = %s WHERE account_number = %s",
                    (new_balance, account_num)
                )
                self.cursor.execute("""
                    INSERT INTO transactions
                    (account_number, transaction_type, amount, transaction_date, description)
                    VALUES (%s, %s, %s, %s, %s)
                """, (account_num, trans, amount, datetime.now(), desc))

                self.db.commit()
                messagebox.showinfo(
                    "Success",
                    f"Transaction completed!\nNew balance: ₹{new_balance:,.2f}"
                )
                dialog.destroy()
                self.show_dashboard()

            except ValueError as err:
                if self.db and self.db.is_connected():
                    self.db.rollback()
                messagebox.showerror("Invalid transaction", str(err))
            except mysql.connector.Error as err:
                if self.db and self.db.is_connected():
                    self.db.rollback()
                messagebox.showerror("Database Error", f"Transaction failed: {err}")
        
        submit_btn = tk.Button(
            dialog,
            text="PROCESS TRANSACTION",
            font=("Helvetica", 12, "bold"),
            bg="#10b981",
            fg="#ffffff",
            cursor="hand2",
            relief="flat",
            bd=0,
            command=submit
        )
        submit_btn.pack(pady=20, ipady=12, ipadx=40)

# Run the application
if __name__ == "__main__":
    root = tk.Tk()
    app = BankingManagementSystem(root)

    def close_application():
        if app.db and app.db.is_connected():
            app.cursor.close()
            app.db.close()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", close_application)
    root.mainloop()