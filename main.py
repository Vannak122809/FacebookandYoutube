import os
import sys
import time
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import customtkinter as ctk
from browser_bot import BrowserBot

# Set theme mechanism
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- Design System & Theme ---
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("dark-blue")
        
        # Fonts
        self.font_header = ("Segoe UI", 16, "bold")
        self.font_h2 = ("Segoe UI", 13, "bold")
        self.font_body = ("Segoe UI", 12)
        
        # Colors
        self.col_bg_main = "#121212"
        self.col_card_bg = "#1e1e1e"
        self.col_accent = "#1f6aa5" 
        self.col_danger = "#c0392b"
        self.col_success = "#2ecc71"

        self.title("Fox Youtube Pro - Premium Automation")
        self.geometry("1200x800")
        self.minsize(1000, 700)
        
        # Use main background
        self.configure(fg_color=self.col_bg_main)
        
        # Data
        self.accounts = [] 
        self.profile_base_dir = os.path.join(os.getcwd(), "profiles")
        if not os.path.exists(self.profile_base_dir):
            os.makedirs(self.profile_base_dir)

        # Main Layout Grid
        self.grid_rowconfigure(1, weight=1) # Table area grows
        self.grid_columnconfigure(0, weight=1)
        
        # Variables
        self.init_variables()

        # --- 1. Top Control Bar ---
        self.create_top_bar()

        # --- 2. Main Table Area ---
        self.create_table_area()

        # --- 3. Bottom Control Panel ---
        self.create_bottom_panel()

    def init_variables(self):
        # Top Bar
        self.var_category = ctk.StringVar(value="General Category")
        self.var_list_mode = ctk.StringVar(value="accounts") 
        self.var_select_all = ctk.BooleanVar(value=False)
        
        # Function Panel
        self.var_upload = ctk.BooleanVar(value=False)
        self.var_subscribe = ctk.BooleanVar(value=False)
        self.var_like = ctk.BooleanVar(value=False)
        self.var_max_likes = ctk.StringVar(value="1")
        
        self.var_view_video = ctk.BooleanVar(value=True)
        self.var_view_from = ctk.StringVar(value="30")
        self.var_view_to = ctk.StringVar(value="60")
        self.var_keyword = ctk.StringVar(value="")
        self.var_ractive = ctk.BooleanVar(value=False)
        self.var_scroll_minute = ctk.StringVar(value="1")
        
        self.var_comment = ctk.BooleanVar(value=False)
        self.var_random_comment = ctk.BooleanVar(value=False)
        self.var_max_comments = ctk.StringVar(value="1")
        self.var_comment_text = ctk.StringVar(value="")
        
        # Settings Panel
        self.var_account_mode = ctk.IntVar(value=0) # 0=Use, 1=No, 2=Login
        
        # Controller
        self.var_total_acc = ctk.StringVar(value="50")
        self.var_max_threads = ctk.StringVar(value="1")
        self.var_between_chrome = ctk.StringVar(value="5")
        self.var_worker_loop = ctk.StringVar(value="1")
        self.var_columns = ctk.StringVar(value="4")
        self.var_rows = ctk.StringVar(value="1")

    def create_top_bar(self):
        # Card style top bar
        self.top_frame = ctk.CTkFrame(self, height=60, corner_radius=10, fg_color=self.col_card_bg)
        self.top_frame.grid(row=0, column=0, sticky="ew", padx=15, pady=10)
        
        self.top_frame.grid_columnconfigure(9, weight=1) 

        # Left Controls
        self.cmb_accounts = ctk.CTkComboBox(self.top_frame, values=["All Accounts"], width=140, font=self.font_body)
        self.cmb_accounts.grid(row=0, column=0, padx=(10,5), pady=10)
        self.cmb_accounts.set("All Accounts")

        self.cmb_category = ctk.CTkComboBox(self.top_frame, variable=self.var_category, width=160, font=self.font_body)
        self.cmb_category.grid(row=0, column=1, padx=5, pady=10)

        # Action Buttons
        self.btn_create = ctk.CTkButton(self.top_frame, text="+ Create", width=80, font=self.font_body, fg_color=self.col_accent)
        self.btn_create.grid(row=0, column=2, padx=5, pady=10)

        self.btn_delete = ctk.CTkButton(self.top_frame, text="Delete", fg_color="#c0392b", hover_color="#a93226", width=80, font=self.font_body,
                                        command=self.delete_selected)
        self.btn_delete.grid(row=0, column=3, padx=5, pady=10)

        self.btn_refresh = ctk.CTkButton(self.top_frame, text="↻ Refresh", width=80, fg_color="transparent", border_width=1, 
                                         text_color="#bbbbbb", font=self.font_body, command=self.refresh_table)
        self.btn_refresh.grid(row=0, column=4, padx=5, pady=10)

        # Stats Area (Top Right)
        self.stats_frame = ctk.CTkFrame(self.top_frame, fg_color="transparent")
        self.stats_frame.grid(row=0, column=9, padx=15, sticky="e")
        
        # Upper Stats Row
        stats_row1 = ctk.CTkFrame(self.stats_frame, fg_color="transparent")
        stats_row1.pack(anchor="e")
        
        self.lbl_stats = ctk.CTkLabel(stats_row1, text="Status: Ready", font=("Segoe UI", 11), text_color="#aaaaaa")
        self.lbl_stats.pack(side="left", padx=10)

        ctk.CTkLabel(stats_row1, text="Finished: 0/0", font=("Segoe UI", 11), text_color="#aaaaaa").pack(side="left", padx=5)
        ctk.CTkLabel(stats_row1, text="Success: 0", font=("Segoe UI", 11), text_color=self.col_success).pack(side="left", padx=5)
        ctk.CTkLabel(stats_row1, text="Failed: 0", font=("Segoe UI", 11), text_color=self.col_danger).pack(side="left", padx=5)

        # Lower Selection Row
        stats_row2 = ctk.CTkFrame(self.stats_frame, fg_color="transparent")
        stats_row2.pack(anchor="e")
        
        self.lbl_selected = ctk.CTkLabel(stats_row2, text="Selected: 0/0", font=("Segoe UI", 11), text_color="#777777")
        self.lbl_selected.pack(side="left", padx=(0,10))
        
        self.chk_select_all = ctk.CTkCheckBox(stats_row2, text="Select All", variable=self.var_select_all, 
                                              command=self.toggle_select_all, width=0, checkbox_width=18, checkbox_height=18, font=("Segoe UI", 11))
        self.chk_select_all.pack(side="left")

        # Accounts/Channels Toggles below (Visual mainly)
        # We can simulate this by placing it in a new row in top_frame or just outside?
        # The screenshot has it inside the blue area.
        # Let's add a second row to top_frame if needed, or keep it simple.
        # The screenshot shows "Accounts" "Channels" radio buttons below the buttons. 
        # Due to grid layout, lets put them in a subframe in column 0-4, row 1? 
        # Or simpler: Just keep them in the row 0 for now as previously done, but updated labels.
        
        # Actually, let's stick to the current layout but add the Radio options
        self.rad_list_acc = ctk.CTkRadioButton(self.top_frame, text="Accounts", variable=self.var_list_mode, value="accounts")
        self.rad_list_acc.grid(row=1, column=0, sticky="w", padx=10, pady=(0,5))
        
        self.rad_list_chan = ctk.CTkRadioButton(self.top_frame, text="Channels", variable=self.var_list_mode, value="channels")
        self.rad_list_chan.grid(row=1, column=1, sticky="w", padx=0, pady=(0,5))


    def create_table_area(self):
        # Table container with border
        self.table_frame = ctk.CTkFrame(self, corner_radius=10, fg_color=self.col_card_bg)
        self.table_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=(0, 10))
        
        # Inner padding for visual relief
        self.table_frame.grid_rowconfigure(0, weight=1)
        self.table_frame.grid_columnconfigure(0, weight=1)

        # Treeview Styles
        style = ttk.Style()
        style.theme_use("clam")
        
        # Header Style
        style.configure("Treeview.Heading",
                        background="#252525",
                        foreground="#dddddd",
                        relief="flat",
                        padding=(10, 8),
                        font=("Segoe UI", 11, "bold"))
        style.map("Treeview.Heading", background=[('active', '#333333')])
        
        # Body Style
        style.configure("Treeview", 
                        background="#2b2b2b",
                        foreground="white",
                        fieldbackground="#2b2b2b",
                        borderwidth=0,
                        rowheight=34,
                        font=("Segoe UI", 11))
        style.map("Treeview", background=[("selected", self.col_accent)])

        cols = ("ID", "Email", "Device Name", "User_Agent", "Proxy", "Status", "Action")
        self.tree = ttk.Treeview(self.table_frame, columns=cols, show="headings", selectmode="extended")
        
        self.tree.heading("ID", text="#")
        self.tree.heading("Email", text="Account Email")
        self.tree.heading("Device Name", text="Device")
        self.tree.heading("User_Agent", text="UA Type")
        self.tree.heading("Proxy", text="Proxy")
        self.tree.heading("Status", text="Status")
        self.tree.heading("Action", text="Action")

        # Column Config
        self.tree.column("ID", width=60, anchor="center")
        self.tree.column("Email", width=250, anchor="w")
        self.tree.column("Device Name", width=120, anchor="center")
        self.tree.column("User_Agent", width=120, anchor="center")
        self.tree.column("Proxy", width=150, anchor="center")
        self.tree.column("Status", width=120, anchor="center")
        self.tree.column("Action", width=100, anchor="center")

        # Scrollbar
        scrollbar = ctk.CTkScrollbar(self.table_frame, orientation="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        
        self.tree.grid(row=0, column=0, sticky="nsew", padx=(10,0), pady=10)
        scrollbar.grid(row=0, column=1, sticky="ns", padx=5, pady=10)


    def create_bottom_panel(self):
        # Container for Bottom Cards
        self.bottom_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.bottom_frame.grid(row=2, column=0, sticky="ew", padx=5, pady=(0, 15))
        self.bottom_frame.grid_columnconfigure(0, weight=1)
        self.bottom_frame.grid_columnconfigure(1, weight=1)

        # --- Card 1: Functions ---
        self.func_frame = ctk.CTkFrame(self.bottom_frame, corner_radius=10, fg_color=self.col_card_bg)
        self.func_frame.grid(row=0, column=0, sticky="nsew", padx=10)
        self.create_function_panel()

        # --- Card 2: Settings & Control ---
        self.sett_frame = ctk.CTkFrame(self.bottom_frame, corner_radius=10, fg_color=self.col_card_bg)
        self.sett_frame.grid(row=0, column=1, sticky="nsew", padx=10)
        self.create_settings_panel()

    def create_function_panel(self):
        self.func_frame.grid_columnconfigure(0, weight=1)
        
        # Section Header
        header_frame = ctk.CTkFrame(self.func_frame, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew", padx=15, pady=10)
        ctk.CTkLabel(header_frame, text="FUNCTION & TASKS", font=("Segoe UI", 12, "bold"), text_color=self.col_accent).pack(side="left")
        
        # --- Task Toggles ---
        toggles_frame = ctk.CTkFrame(self.func_frame, fg_color="#2b2b2b", corner_radius=6)
        toggles_frame.grid(row=1, column=0, sticky="ew", padx=15, pady=(0, 10))
        
        ctk.CTkCheckBox(toggles_frame, text="Upload Video", variable=self.var_upload, font=self.font_body).pack(side="left", padx=15, pady=8)
        ctk.CTkCheckBox(toggles_frame, text="Subscribe", variable=self.var_subscribe, font=self.font_body).pack(side="left", padx=15, pady=8)
        ctk.CTkCheckBox(toggles_frame, text="Like Videos", variable=self.var_like, font=self.font_body).pack(side="left", padx=(15, 5), pady=8)
        ctk.CTkEntry(toggles_frame, textvariable=self.var_max_likes, width=40, height=24).pack(side="left", padx=(0, 15))

        # --- View Configuration ---
        view_group = ctk.CTkFrame(self.func_frame, fg_color="transparent", border_width=1, border_color="#333", corner_radius=6)
        view_group.grid(row=2, column=0, sticky="ew", padx=15, pady=5)
        view_group.grid_columnconfigure(1, weight=1)
        
        # Header for View Group
        ctk.CTkLabel(view_group, text=" VIEW SETTINGS ", font=("Segoe UI", 10, "bold"), fg_color=self.col_card_bg, text_color="#888").place(x=10, y=-9)
        
        v_row1 = ctk.CTkFrame(view_group, fg_color="transparent")
        v_row1.pack(fill="x", padx=10, pady=(15, 5))
        
        ctk.CTkCheckBox(v_row1, text="Watch Video", variable=self.var_view_video, width=100, font=self.font_body).pack(side="left")
        ctk.CTkLabel(v_row1, text="Duration (s):", text_color="#aaa").pack(side="left", padx=(15, 5))
        ctk.CTkEntry(v_row1, textvariable=self.var_view_from, width=45, height=26).pack(side="left")
        ctk.CTkLabel(v_row1, text="-").pack(side="left", padx=3)
        ctk.CTkEntry(v_row1, textvariable=self.var_view_to, width=45, height=26).pack(side="left")
        
        # Auto Scroll Group (Right aligned)
        scroll_frame = ctk.CTkFrame(v_row1, fg_color="transparent")
        scroll_frame.pack(side="right", padx=5)
        
        ctk.CTkCheckBox(scroll_frame, text="Auto Scroll", variable=self.var_ractive, font=self.font_body).pack(side="left")
        ctk.CTkLabel(scroll_frame, text="Min:", text_color="#aaa").pack(side="left", padx=(5, 2))
        ctk.CTkEntry(scroll_frame, textvariable=self.var_scroll_minute, width=35, height=26).pack(side="left")

        v_row2 = ctk.CTkFrame(view_group, fg_color="transparent")
        v_row2.pack(fill="x", padx=10, pady=(0, 10))
        ctk.CTkLabel(v_row2, text="Search Keywords:", text_color="#aaa", width=110, anchor="w").pack(side="left")
        ctk.CTkEntry(v_row2, textvariable=self.var_keyword, height=28, placeholder_text="Enter keywords for search...").pack(side="left", fill="x", expand=True)

        # --- Comment Configuration ---
        comm_group = ctk.CTkFrame(self.func_frame, fg_color="transparent", border_width=1, border_color="#333", corner_radius=6)
        comm_group.grid(row=3, column=0, sticky="ew", padx=15, pady=15)
        
        ctk.CTkLabel(comm_group, text=" COMMENTS ", font=("Segoe UI", 10, "bold"), fg_color=self.col_card_bg, text_color="#888").place(x=10, y=-9)
        
        c_row1 = ctk.CTkFrame(comm_group, fg_color="transparent")
        c_row1.pack(fill="x", padx=10, pady=(15, 5))
        
        ctk.CTkCheckBox(c_row1, text="Post Comment", variable=self.var_comment, command=self.toggle_post_comment, width=100, font=self.font_body).pack(side="left")
        
        ctk.CTkCheckBox(c_row1, text="Random Comments", variable=self.var_random_comment, command=self.toggle_random_comment, width=65, font=("Segoe UI", 11)).pack(side="left", padx=(15, 5))

        ctk.CTkLabel(c_row1, text="Qty:", text_color="#aaa").pack(side="left", padx=(10, 5))
        ctk.CTkEntry(c_row1, textvariable=self.var_max_comments, width=40, height=26).pack(side="left")
        
        c_row2 = ctk.CTkFrame(comm_group, fg_color="transparent")
        c_row2.pack(fill="x", padx=10, pady=(0, 10))
        ctk.CTkLabel(c_row2, text="Content:", text_color="#aaa", width=60, anchor="n").pack(side="left", pady=(5,0))
        self.txt_comment_content = ctk.CTkTextbox(c_row2, height=50, border_width=1, border_color="#333", fg_color="#1a1a1a")
        self.txt_comment_content.pack(side="left", fill="x", expand=True)
        self.txt_comment_content.insert("1.0", self.var_comment_text.get())

    def toggle_post_comment(self):
        if self.var_comment.get():
            self.var_random_comment.set(False)

    def toggle_random_comment(self):
        if self.var_random_comment.get():
            self.var_comment.set(False)

    def create_settings_panel(self):
        self.sett_frame.grid_columnconfigure(0, weight=1)

        # Section Header
        header_frame = ctk.CTkFrame(self.sett_frame, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew", padx=15, pady=10)
        ctk.CTkLabel(header_frame, text="SETTINGS & CONTROLLER", font=("Segoe UI", 12, "bold"), text_color=self.col_accent).pack(side="left")

        # Mode Selection
        mode_box = ctk.CTkFrame(self.sett_frame, fg_color="#2b2b2b", corner_radius=6)
        mode_box.grid(row=1, column=0, sticky="ew", padx=15, pady=(0, 10))
        
        ctk.CTkRadioButton(mode_box, text="Run Task (List)", variable=self.var_account_mode, value=0, font=self.font_body).pack(side="left", padx=15, pady=8)
        ctk.CTkRadioButton(mode_box, text="Guest (No Login)", variable=self.var_account_mode, value=1, font=self.font_body).pack(side="left", padx=15, pady=8)
        ctk.CTkRadioButton(mode_box, text="Login Only", variable=self.var_account_mode, value=2, font=self.font_body).pack(side="left", padx=15, pady=8)

        # Inputs
        input_group = ctk.CTkFrame(self.sett_frame, fg_color="transparent", border_width=1, border_color="#333", corner_radius=6)
        input_group.grid(row=2, column=0, sticky="ew", padx=15, pady=5)
        
        ctk.CTkLabel(input_group, text=" TARGET URLS ", font=("Segoe UI", 10, "bold"), fg_color=self.col_card_bg, text_color="#888").place(x=10, y=-9)
        
        self.txt_urls = ctk.CTkTextbox(input_group, height=65, fg_color="#151515", border_color="#333", border_width=1, font=("Consolas", 11))
        self.txt_urls.pack(fill="x", padx=10, pady=(15, 10))
        self.txt_urls.insert("1.0", "Enter one URL per line")

        # Controller Params
        ctrl_group = ctk.CTkFrame(self.sett_frame, fg_color="transparent", border_width=1, border_color="#333", corner_radius=6)
        ctrl_group.grid(row=3, column=0, sticky="ew", padx=15, pady=15)
        ctrl_group.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(ctrl_group, text=" BROWSER CONTROL ", font=("Segoe UI", 10, "bold"), fg_color=self.col_card_bg, text_color="#888").place(x=10, y=-9)

        params_inner = ctk.CTkFrame(ctrl_group, fg_color="transparent")
        params_inner.pack(fill="x", padx=10, pady=(15, 10))
        
        # Grid layout for params
        def add_p(r, c, txt, var):
             lbl = ctk.CTkLabel(params_inner, text=txt, text_color="#bbb", anchor="w")
             lbl.grid(row=r, column=c*2, padx=(5,5), pady=2, sticky="w")
             ent = ctk.CTkEntry(params_inner, textvariable=var, width=50, height=26)
             ent.grid(row=r, column=c*2+1, padx=(0,10), pady=2, sticky="w")
        
        add_p(0, 0, "Total Accs:", self.var_total_acc)
        add_p(0, 1, "Threads:", self.var_max_threads)
        add_p(0, 2, "Columns:", self.var_columns)
        
        add_p(1, 0, "Delay (s):", self.var_between_chrome)
        add_p(1, 1, "Loop Qty:", self.var_worker_loop)
        add_p(1, 2, "Rows:", self.var_rows)
        
        # Bottom Actions
        action_row = ctk.CTkFrame(self.sett_frame, fg_color="transparent")
        action_row.grid(row=4, column=0, sticky="ew", padx=15, pady=(0, 10))
        
        self.btn_start = ctk.CTkButton(action_row, text="▶ START TASK", width=120, height=32, fg_color=self.col_success, hover_color="#27ae60", font=("Segoe UI", 12, "bold"), command=self.start_process)
        self.btn_start.pack(side="left", padx=(0, 10))

        self.btn_stop = ctk.CTkButton(action_row, text="⏹ STOP", width=80, height=32, fg_color=self.col_danger, hover_color="#c0392b", font=("Segoe UI", 12, "bold"), command=self.stop_process)
        self.btn_stop.pack(side="left", padx=10)

        ctk.CTkButton(action_row, text="📂 LOAD FILE", width=80, height=32, fg_color="#444", hover_color="#555", font=("Segoe UI", 11), command=self.load_accounts).pack(side="left", padx=10)
        ctk.CTkButton(action_row, text="📂 LOAD DIR", width=80, height=32, fg_color="#444", hover_color="#555", font=("Segoe UI", 11), command=self.load_profiles_dir).pack(side="left", padx=10)
        
        self.lbl_timer = ctk.CTkLabel(action_row, text="00:00:00", font=("Consolas", 14), text_color="#888")
        self.lbl_timer.pack(side="right")

    # --- Logic ---

    def toggle_select_all(self):
        select = self.var_select_all.get()
        if select:
            self.tree.selection_set(self.tree.get_children())
        else:
            self.tree.selection_remove(self.tree.get_children())
        self.update_stats()

    def update_stats(self):
        total = len(self.tree.get_children())
        selected = len(self.tree.selection())
        self.lbl_selected.configure(text=f"{selected}/{total} Selected")

    def delete_selected(self):
        selected = self.tree.selection()
        if not selected: return
        for item in selected:
            # Also remove from self.accounts logic
            vals = self.tree.item(item)['values']
            if len(vals) > 1:
                email_del = vals[1]
                self.accounts = [a for a in self.accounts if a['email'] != email_del]
            self.tree.delete(item)
        self.update_stats()

    def refresh_table(self):
        # Reset Status of all accounts to Ready
        for item in self.tree.get_children():
            # Get current values
            vals = list(self.tree.item(item)['values'])
            # Update Status (index 5) and Action (index 6)
            if len(vals) >= 7:
                vals[5] = "Ready"
                vals[6] = "Idle"
                self.tree.item(item, values=tuple(vals))
        
        # Reset Global Stats
        self.lbl_stats.configure(text="Status: Ready")
        # Find stats labels (hacky way or store refs? I didn't store refs for counters in create_top_bar)
        # Let's just re-update stats logic if I had it. 
        # Actually create_top_bar created labels but didn't assign them to self variables except lbl_stats.
        # I need to find them or just reconstruct/update them if possible. 
        # Since I didn't save them as self.lbl_finished etc, I can't easily update them without traversing children.
        # Let's traverse stats_row1 children.
        
        try:
            # Re-find the labels. 
            # stats_row1 is created in create_top_bar but not saved as self.
            # But self.lbl_stats IS in stats_row1. So we can get parent of lbl_stats.
            stats_row1 = self.lbl_stats.master
            for widget in stats_row1.winfo_children():
                if isinstance(widget, ctk.CTkLabel):
                    txt = widget.cget("text")
                    if "Finished" in txt: widget.configure(text="Finished: 0/0")
                    elif "Success" in txt: widget.configure(text="Success: 0")
                    elif "Failed" in txt: widget.configure(text="Failed: 0")
        except:
            pass
            
        self.update_stats()

    def load_accounts(self):
        file_path = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt")])
        if not file_path: return

        try:
            with open(file_path, "r") as f:
                lines = f.readlines()
            
            self.accounts = []
            for item in self.tree.get_children(): self.tree.delete(item)

            for idx, line in enumerate(lines):
                if "|" in line:
                    email, pwd = line.strip().split("|", 1)
                    safe_email = email.replace("@", "_").replace(".", "_")
                    p_path = os.path.join(self.profile_base_dir, safe_email)
                    
                    
                    self.accounts.append({
                        "id": idx + 1,
                        "email": email,
                        "password": pwd,
                        "profile_path": p_path,
                        "bot": None
                    })
                    iid = self.tree.insert("", "end", values=(idx+1, email, "PC", "Chromium", "Direct", "Ready", "Idle"))
                    self.accounts[-1]["iid"] = iid # Store IID
            
            self.lbl_stats.configure(text=f"Status: Loaded {len(self.accounts)} accounts")
            self.update_stats()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load file: {e}")

    def load_profiles_dir(self):
        dir_path = filedialog.askdirectory(title="Select Profiles Directory")
        if not dir_path: return
        
        try:
            # scan directory for folders
            items = os.listdir(dir_path)
            folders = [d for d in items if os.path.isdir(os.path.join(dir_path, d))]
            
            self.accounts = []
            for item in self.tree.get_children(): self.tree.delete(item)
            
            view_data = "--- LOADED PROFILES DATA ---\n"
            view_data += f"Source: {dir_path}\n"
            view_data += f"Found: {len(folders)} folders\n\n"
            
            for idx, folder_name in enumerate(folders):
                # Assume folder name is email or ID. 
                # If we don't have password, we can't fully login, but we can load the profile.
                # Format: email (pwd empty)
                
                email = folder_name
                # Try to clean name back to email if we replaced chars? 
                # Hard to reverse safe_email without logic. Let's just use folder details.
                
                p_path = os.path.join(dir_path, folder_name)
                
                self.accounts.append({
                    "id": idx + 1,
                    "email": email,
                    "password": "", # Unknown if loading from folder
                    "profile_path": p_path,
                    "bot": None
                })
                iid = self.tree.insert("", "end", values=(idx+1, email, "PC", "Chromium", "Existing", "Loaded", "Idle"))
                self.accounts[-1]["iid"] = iid
                
                view_data += f"[{idx+1}] {email}\n    Path: {p_path}\n"

            self.lbl_stats.configure(text=f"Status: Loaded {len(self.accounts)} profiles")
            self.update_stats()
            
            # Show Data in Text View
            self.show_text_view_window(view_data)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load profiles: {e}")

    def update_row_status(self, iid, stats_dict):
        # Thread-safe update
        def _update():
            if not self.tree.exists(iid): return
            curr = list(self.tree.item(iid, "values"))
            # indices: 0=ID, 1=Email, 2=Device, 3=UA, 4=Proxy, 5=Status, 6=Action
            if "device" in stats_dict: curr[2] = stats_dict["device"]
            if "ua" in stats_dict: curr[3] = stats_dict["ua"]
            if "status" in stats_dict: curr[5] = stats_dict["status"]
            if "action" in stats_dict: curr[6] = stats_dict["action"]
            self.tree.item(iid, values=tuple(curr))
                         
        self.after(0, _update)

    def show_text_view_window(self, content):
        top = ctk.CTkToplevel(self)
        top.title("Loaded Data View")
        top.geometry("600x400")
        top.attributes("-topmost", True)
        
        textbox = ctk.CTkTextbox(top, font=("Consolas", 12))
        textbox.pack(fill="both", expand=True, padx=10, pady=10)
        textbox.insert("1.0", content)
        textbox.configure(state="disabled") # Read only

    def start_process(self):
        print("Start button clicked!")
        self.is_running = True
        self.active_bots = [] # Track all bots for this session
        
        # 1. Gather Options
        try:
            max_threads = int(self.var_max_threads.get())
            if max_threads < 1: max_threads = 1
        except ValueError:
            max_threads = 1
            
        try:
            delay = float(self.var_between_chrome.get())
        except ValueError:
            delay = 2.0
            
        try:
            cols = int(self.var_columns.get())
            if cols < 1: cols = 1
        except ValueError:
            cols = 4

        options = {
            "mode": self.var_account_mode.get(), # 0=Use, 1=No, 2=Login
            "upload": self.var_upload.get(),
            "subscribe": self.var_subscribe.get(),
            "like": self.var_like.get(),
            "max_likes": self.var_max_likes.get(),
            "view_video": self.var_view_video.get(),
            "view_from": self.var_view_from.get(),
            "view_to": self.var_view_to.get(),
            "ractive": self.var_ractive.get(),
            "scroll_minute": self.var_scroll_minute.get(),
            "keyword": self.var_keyword.get(),
            "comment": self.var_comment.get(),
            "random_comment": self.var_random_comment.get(),
            "max_comments": self.var_max_comments.get(),
            "comment_text": self.txt_comment_content.get("1.0", "end").strip(),
            "urls": self.txt_urls.get("1.0", "end").strip().splitlines()
        }
        
        # Validation
        if options["mode"] == 0 and not self.accounts:
            messagebox.showwarning("Warning", "No accounts loaded!")
            return

        print("=== STARTING PROCESS WITH OPTIONS ===")
        print(f"Max Worker Threads: {max_threads}")
        
        # 2. Determine Task Type
        task_type = "idle"
        if options["mode"] == 2:
            task_type = "login"
        elif options["view_video"] or options["subscribe"] or options["like"] or options["comment"] or options["random_comment"] or options["mode"] == 1: # View/Interact mode
            task_type = "view"
        elif options["upload"]:
            task_type = "post"
        
        # 3. Execution List
        if options["mode"] == 1:
            # "No Accounts" mode - create Multiple Guest instances based on Max Threads
            ids_to_run = []
            for i in range(max_threads):
                g_name = f"Guest_{i+1}"
                ids_to_run.append({
                    "email": g_name, 
                    "password": "", 
                    "profile_path": os.path.join(self.profile_base_dir, g_name), 
                    "bot": None
                })
        else:
            # RUN ALL ACCOUNTS (Concurrency handled by Semaphore)
            ids_to_run = self.accounts
        
        # Concurrency Control
        semaphore = threading.BoundedSemaphore(max_threads)
        
        # Define the worker function
        def run_account_worker(acc_data, index):
            # Check stop flag before waiting for semaphore
            if not self.is_running: return

            with semaphore:
                # Check stop flag again after acquiring semaphore (in case we waited)
                if not self.is_running: return

                try:
                    email = acc_data.get("email", "Guest")
                    pwd = acc_data.get("password", "")
                    path = acc_data.get("profile_path", "")
                    
                    # Window Position Calculation
                    # --- CONFIG SIZE HERE ---
                    BROWSER_W = 360
                    BROWSER_H = 640
                    
                    win_w = BROWSER_W + 10 # Spacing
                    win_h = BROWSER_H + 40 # Spacing
                    
                    pos_x = (index % cols) * win_w
                    pos_y = ((index // cols) % 3) * win_h
                    
                    
                    print(f"[{email}] Starting thread {index}...")
                    iid = acc_data.get("iid")
                    if iid: self.update_row_status(iid, {"status": "Starting...", "action": "Init", "device": "iPhone 13", "ua": "Mobile Safari"})
                    
                    # Create/Reuse Bot
                    bot = acc_data.get("bot")
                    if not bot:
                        bot = BrowserBot(email, pwd, path)
                        acc_data["bot"] = bot
                    
                    # Register bot for stopping
                    if bot not in self.active_bots:
                        self.active_bots.append(bot)
                        
                    target_url = None
                    if options["urls"]:
                        target_url = options["urls"][index % len(options["urls"])]
                    
                    if not self.is_running: return

                    if iid: self.update_row_status(iid, {"status": "Running", "action": "Working..."})

                    bot.run_task(
                        task_type, 
                        url=target_url, 
                        ractive=options["ractive"], 
                        full_options=options,
                        window_position=(pos_x, pos_y),
                        window_size=(BROWSER_W, BROWSER_H)
                    )
                    
                    # Poll for browser startup and real UA
                    for _ in range(30):
                        if not self.is_running: break
                        if getattr(bot, "driver", None) and getattr(bot, "current_ua", None):
                            # Update UI with real UA
                            real_ua = getattr(bot, "current_ua", "Mobile Safari")
                            short_ua = "Mobile"
                            device_name = "Mobile Device"
                            
                            # Simple parsing
                            if "iPhone" in real_ua: 
                                device_name = "iPhone"
                                try:
                                    # Extract version/model if possible
                                    start = real_ua.find("(")
                                    if start != -1:
                                        end = real_ua.find(";", start)
                                        if end != -1:
                                            short_ua = real_ua[start+1:end] # e.g. iPhone
                                        else:
                                            short_ua = "iPhone"
                                except:
                                    short_ua = "iPhone"
                            elif "Android" in real_ua:
                                device_name = "Android"
                                short_ua = "Android Mobile"
                            
                            if iid: self.update_row_status(iid, {"ua": short_ua, "device": device_name})
                            break
                        time.sleep(0.5)
                    
                    # WAIT for the bot thread to finish (which means task done + browser closed)
                    if bot.thread:
                        bot.thread.join()
                        
                    # CRITICAL FIX: Wait for the browser to actually close
                    print(f"[{email}] Task finished. Waiting for browser close to release slot...")
                    if iid: self.update_row_status(iid, {"status": "Finishing", "action": "Closing..."})
                    
                    while bot.driver and self.is_running:
                        try:
                            # lightweight check if window is still open
                            _ = bot.driver.title 
                            time.sleep(1)
                        except:
                            # Driver has been closed or crashed
                            bot.driver = None
                            break
                        
                    print(f"[{email}] Browser closed (or stopped). Releasing worker slot.")
                    if iid: self.update_row_status(iid, {"status": "Done", "action": "Idle"})
                    
                except Exception as e:
                    print(f"Error in worker {index}: {e}")
                    if "iid" in acc_data: self.update_row_status(acc_data["iid"], {"status": "Error", "action": "Failed"})

        # Define Launcher Loop
        def launcher():
            try:
                loops = int(self.var_worker_loop.get())
                if loops < 1: loops = 1
            except:
                loops = 1

            for loop_idx in range(loops):
                if not self.is_running: break
                
                print(f"--- Launching Batch {loop_idx + 1}/{loops} ---")
                
                for i, acc in enumerate(ids_to_run):
                    if not self.is_running: 
                        print("Launcher stopped by user.")
                        break

                    # Spawn worker
                    worker_thread = threading.Thread(target=run_account_worker, args=(acc, i))
                    worker_thread.start()
                    
                    # Launch Delay with stop check
                    # Sleep in small chunks to allow immediate stop
                    steps = int(delay * 10)
                    if steps < 1: steps = 1
                    for _ in range(steps):
                        if not self.is_running: break
                        time.sleep(0.1)
                
                # Optional: specific delay between batch loops could be added here
                if loop_idx < loops - 1:
                    time.sleep(1) # Small gap between loops

        # Start launcher
        threading.Thread(target=launcher, daemon=True).start()

    def stop_process(self):
        print("Stopping all browsers...")
        self.is_running = False # Signal launcher and workers to stop
        
        # Allow a brief moment for threads to see the flag
        time.sleep(0.5) 
        
        count = 0
        # Collect ALL bots
        # 1. Bots tracked in this session (including Guests)
        bots_to_close = list(getattr(self, "active_bots", []))
        
        # 2. Bots attached to accounts (persistent)
        for acc in self.accounts:
            b = acc.get("bot")
            if b and b not in bots_to_close:
                bots_to_close.append(b)
        
        # Filter None
        bots_to_close = [b for b in bots_to_close if b]
        
        print(f"Found {len(bots_to_close)} active instances to close.")
        
        for bot in bots_to_close:
            try:
                if bot.driver:
                    print(f"Closing browser for {bot.email}...")
                    bot.close()
                    count += 1
            except Exception as e:
                print(f"Error closing bot {bot.email}: {e}")
        
        # Nuclear Option 1: Kill chromedriver (the automation controller)
        try:
            print("Force cleaning any stuck drivers...")
            os.system("taskkill /f /im chromedriver.exe >nul 2>&1")
        except Exception:
            pass

        # Nuclear Option 2: Kill chrome.exe processes spawned by this tool?
        # WARNING: This might kill user's personal Chrome if not careful.
        # But user asked "why i cannot close chrome". 
        # If the driver.quit() failed, the chrome window stays open.
        # Let's try to be thorough with the bot objects first.
        
        # Reset lists
        self.active_bots = []
        
        print(f"Stopped process. Closed {count} browsers.")

if __name__ == "__main__":
    app = App()
    app.mainloop()
