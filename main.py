import tkinter as tk
from tkinter import ttk, messagebox
from typing import List, Dict, Any
import data_manager
import email_sender
import datetime

class WorkPermitApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Work Permit Email Sender")
        self.root.geometry("1400x700")
        
        # Style Configuration
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Configure colors and fonts
        self.style.configure("TFrame", background="#f0f0f0")
        self.style.configure("TLabel", background="#f0f0f0", font=("Malgun Gothic", 10))
        self.style.configure("TButton", font=("Malgun Gothic", 10, "bold"), padding=5)
        self.style.configure("Header.TLabel", font=("Malgun Gothic", 10, "bold"), background="#d9d9d9", padding=5, relief="solid", borderwidth=1)
        self.style.configure("Title.TLabel", font=("Malgun Gothic", 16, "bold"), background="#f0f0f0", foreground="#333333")
        
        self.root.configure(bg="#f0f0f0")
        
        # Data storage for rows (list of dicts of StringVars)
        self.rows = []
        
        # --- Main Layout ---
        
        # 1. Top Header (Title + Inputs)
        self.top_frame = ttk.Frame(self.root, padding="20 20 20 10")
        self.top_frame.pack(fill=tk.X)
        
        ttk.Label(self.top_frame, text="Work Permit Email Sender", style="Title.TLabel").pack(side=tk.TOP, anchor="w", pady=(0, 15))
        
        input_frame = ttk.Frame(self.top_frame)
        input_frame.pack(fill=tk.X)
        
        ttk.Label(input_frame, text="Recipient Email:").pack(side=tk.LEFT)
        self.recipient_var = tk.StringVar(value="baewoong.kim@hpnt.co.kr") # Default for convenience
        ttk.Entry(input_frame, textvariable=self.recipient_var, width=30).pack(side=tk.LEFT, padx=(5, 20))
        
        ttk.Label(input_frame, text="Subject:").pack(side=tk.LEFT)
        self.subject_var = tk.StringVar(value="기술팀 작업허가서 송부 드립니다.")
        ttk.Entry(input_frame, textvariable=self.subject_var, width=50).pack(side=tk.LEFT, padx=5)
        
        # 2. Data Area (Canvas + Scrollbar)
        self.canvas_frame = ttk.Frame(self.root, padding="20 0 20 0")
        self.canvas_frame.pack(side="top", fill="both", expand=True)
        
        self.canvas = tk.Canvas(self.canvas_frame, bg="#ffffff", highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self.canvas_frame, orient="vertical", command=self.canvas.yview)
        
        self.scrollable_frame = ttk.Frame(self.canvas, style="TFrame")
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )
        
        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        
        # Handle canvas resize to resize the inner frame
        self.canvas.bind('<Configure>', self._on_canvas_configure)

        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
        # 3. Bottom Buttons
        self.btn_frame = ttk.Frame(self.root, padding="20")
        self.btn_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        ttk.Button(self.btn_frame, text="+ Add Row", command=self.add_row).pack(side=tk.LEFT, padx=5)
        ttk.Button(self.btn_frame, text="- Remove Last", command=self.remove_last_row).pack(side=tk.LEFT, padx=5)
        ttk.Button(self.btn_frame, text="↺ Load Previous", command=self.load_previous).pack(side=tk.LEFT, padx=5)
        
        send_btn = ttk.Button(self.btn_frame, text="✉ Send Email (Draft)", command=self.send_email)
        send_btn.pack(side=tk.RIGHT, padx=5)
        
        # --- Grid Setup ---
        self.headers = ["SEQ", "일자", "회사명", "작업명", "책임자성명\n(연락처)", "업무담당자\n(연락처)", "투입장비", "작업장소", "인원", "세부작업내용"]
        # Approximate relative widths for grid configuration
        self.col_weights = [1, 2, 3, 4, 3, 3, 2, 2, 1, 6] 
        
        self._create_headers()
        self.add_row()

    def _on_canvas_configure(self, event):
        # Resize the scrollable frame to match the canvas width
        self.canvas.itemconfig(self.canvas_window, width=event.width)

    def _create_headers(self):
        for i, text in enumerate(self.headers):
            lbl = ttk.Label(self.scrollable_frame, text=text, style="Header.TLabel", anchor="center", justify="center")
            lbl.grid(row=0, column=i, sticky="nsew", padx=1, pady=1)
            self.scrollable_frame.columnconfigure(i, weight=self.col_weights[i])

    def add_row(self, data: Dict[str, Any] = None):
        row_idx = len(self.rows) + 1
        current_row = row_idx # 0 is header, so row 1 is first data row
        
        entries = {}
        
        # SEQ
        seq_lbl = ttk.Label(self.scrollable_frame, text=str(row_idx), anchor="center", background="#ffffff", relief="solid", borderwidth=1)
        seq_lbl.grid(row=current_row, column=0, sticky="nsew", padx=1, pady=1, ipady=5)
        
        # Fields
        keys = ['date', 'company', 'job_name', 'manager', 'staff', 'equipment', 'location', 'personnel', 'details']
        
        today_str = datetime.datetime.now().strftime("%m/%d")
        
        for i, key in enumerate(keys):
            col_idx = i + 1
            val = tk.StringVar()
            if data and key in data:
                val.set(data[key])
            elif key == 'date' and not data:
                val.set(today_str)
            
            entry = ttk.Entry(self.scrollable_frame, textvariable=val, justify="center")
            entry.grid(row=current_row, column=col_idx, sticky="nsew", padx=1, pady=1)
            entries[key] = val
            
        self.rows.append((seq_lbl, entries)) # Store label to destroy later if needed

    def remove_last_row(self):
        if not self.rows:
            return
        
        seq_lbl, entries = self.rows.pop()
        seq_lbl.destroy()
        for var in entries.values():
            # The Entry widget is not directly stored, but we can find it via the variable? 
            # No, we need to destroy the widgets.
            # My structure above didn't store the widgets. Let's fix that.
            pass
            
        # Re-implementation of add_row/remove_row to store widgets properly
        # Actually, let's just redraw everything or store widgets.
        # Storing widgets is better.
        
        # Let's clear and rebuild for simplicity? No, that's flickering.
        # I will modify add_row to store widgets.
        pass 

    # Redefining add_row and remove_row to be robust
    pass 
    
    # ... Wait, I can't redefine methods in the middle of a replacement string easily without duplicating logic.
    # I will provide the FULL CORRECT CLASS in the replacement.

# ... (Retrying the full class content below) ...

class WorkPermitApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Work Permit Email Sender")
        self.root.geometry("1600x900") # Increased height for history section
        
        # Style
        self.style = ttk.Style()
        self.style.theme_use('alt')
        self.style.configure("TFrame", background="#f0f0f0")
        self.style.configure("TLabel", background="#f0f0f0", font=("Malgun Gothic", 10))
        self.style.configure("TButton", font=("Malgun Gothic", 10, "bold"), padding=5, background="#e1e1e1", foreground="black")
        self.style.map("TButton", background=[('active', '#d0d0d0')], foreground=[('active', 'black')])
        self.style.configure("Header.TLabel", font=("Malgun Gothic", 10, "bold"), background="#d9d9d9", padding=5, relief="solid", borderwidth=1)
        self.style.configure("Title.TLabel", font=("Malgun Gothic", 16, "bold"), background="#f0f0f0", foreground="#333333")
        self.style.configure("Subtitle.TLabel", font=("Malgun Gothic", 12, "bold"), background="#f0f0f0", foreground="#555555")
        self.style.configure("Delete.TButton", font=("Malgun Gothic", 9, "bold"), foreground="red", padding=2)
        self.root.configure(bg="#f0f0f0")
        
        self.rows = [] # List of (list_of_widgets, dict_of_keys_to_widgets)
        
        # --- Main Layout using PanedWindow for split view ---
        self.main_pane = ttk.PanedWindow(self.root, orient=tk.VERTICAL)
        self.main_pane.pack(fill=tk.BOTH, expand=True)
        
        # Top Section (Input)
        self.top_section = ttk.Frame(self.main_pane)
        self.main_pane.add(self.top_section, weight=2)
        
        # Bottom Section (History)
        self.bottom_section = ttk.Frame(self.main_pane)
        self.main_pane.add(self.bottom_section, weight=1)
        
        # --- Top Section Content ---
        self._init_top_section()
        
        # --- Bottom Section Content ---
        self._init_bottom_section()
        
        # Load history immediately
        self.load_history_view()

    def _init_top_section(self):
        # Header
        header_frame = ttk.Frame(self.top_section, padding="20 20 20 10")
        header_frame.pack(fill=tk.X)
        ttk.Label(header_frame, text="Work Permit Email Sender", style="Title.TLabel").pack(side=tk.TOP, anchor="w", pady=(0, 15))
        
        # Load settings
        settings = data_manager.load_settings()
        default_recipient = settings.get("recipient", "baewoong.kim@hpnt.co.kr")
        default_subject = settings.get("subject", "기술팀 작업허가서 송부 드립니다.")
        
        input_frame = ttk.Frame(header_frame)
        input_frame.pack(fill=tk.X)
        ttk.Label(input_frame, text="Recipient Email:").pack(side=tk.LEFT)
        self.recipient_var = tk.StringVar(value=default_recipient)
        ttk.Entry(input_frame, textvariable=self.recipient_var, width=30).pack(side=tk.LEFT, padx=(5, 20))
        ttk.Label(input_frame, text="Subject:").pack(side=tk.LEFT)
        self.subject_var = tk.StringVar(value=default_subject)
        ttk.Entry(input_frame, textvariable=self.subject_var, width=50).pack(side=tk.LEFT, padx=5)
        
        # IMPORTANT: Pack buttons FIRST (before canvas) so they get their space
        self.btn_frame = ttk.Frame(self.top_section, padding="10 10 10 10")
        self.btn_frame.pack(fill=tk.X, side=tk.BOTTOM)
        ttk.Button(self.btn_frame, text="+ Add Row", command=self.add_row).pack(side=tk.LEFT, padx=5)
        ttk.Button(self.btn_frame, text="Clear All", command=self.clear_rows).pack(side=tk.LEFT, padx=5)
        ttk.Button(self.btn_frame, text="↺ Load Previous to Input", command=self.load_previous).pack(side=tk.LEFT, padx=5)
        ttk.Button(self.btn_frame, text="✉ Send Email (Draft)", command=self.send_email).pack(side=tk.RIGHT, padx=5)
        
        # Canvas Area (packed AFTER btn_frame so it expands into remaining space)
        self.canvas_frame = ttk.Frame(self.top_section, padding="20 0 20 0")
        self.canvas_frame.pack(side="top", fill="both", expand=True)
        self.canvas = tk.Canvas(self.canvas_frame, bg="#ffffff", highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self.canvas_frame, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = ttk.Frame(self.canvas, style="TFrame")
        self.scrollable_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.bind('<Configure>', self._on_canvas_configure)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
        self.headers = ["SEQ", "일자", "회사명", "작업명", "책임자성명\n(연락처)", "업무담당자\n(연락처)", "투입장비", "작업장소", "인원", "세부작업내용", "삭제"]
        self.col_weights = [1, 2, 3, 5, 3, 3, 2, 2, 1, 6, 1]
        self._create_headers(self.scrollable_frame)
        self.add_row()

    # ... (rest of the class) ...

    def send_email(self):
        data = self.get_current_data()
        if not data:
            messagebox.showwarning("Warning", "No data to send.")
            return
        recipient = self.recipient_var.get()
        subject = self.subject_var.get()
        
        # Save settings and history
        data_manager.save_settings(recipient, subject)
        data_manager.save_session(data)
        
        success, msg = email_sender.create_draft_email(recipient, subject, data)
        if success:
            messagebox.showinfo("Success", msg)
            self.load_history_view()
        else:
            messagebox.showerror("Error", msg)

    def _init_bottom_section(self):
        # Header
        header_frame = ttk.Frame(self.bottom_section, padding="20 10 20 5")
        header_frame.pack(fill=tk.X)
        ttk.Label(header_frame, text="Previous Session History", style="Subtitle.TLabel").pack(side=tk.LEFT)
        
        # Canvas for History Grid (to allow scrolling)
        self.hist_canvas_frame = ttk.Frame(self.bottom_section, padding="20 0 20 20")
        self.hist_canvas_frame.pack(side="top", fill="both", expand=True)
        
        self.hist_canvas = tk.Canvas(self.hist_canvas_frame, bg="#f8f8f8", highlightthickness=0)
        self.hist_scrollbar_y = ttk.Scrollbar(self.hist_canvas_frame, orient="vertical", command=self.hist_canvas.yview)
        self.hist_scrollbar_x = ttk.Scrollbar(self.hist_canvas_frame, orient="horizontal", command=self.hist_canvas.xview)
        
        self.hist_scrollable_frame = ttk.Frame(self.hist_canvas, style="TFrame")
        self.hist_scrollable_frame.bind("<Configure>", lambda e: self.hist_canvas.configure(scrollregion=self.hist_canvas.bbox("all")))
        self.hist_canvas_window = self.hist_canvas.create_window((0, 0), window=self.hist_scrollable_frame, anchor="nw")
        self.hist_canvas.bind('<Configure>', self._on_hist_canvas_configure)
        self.hist_canvas.configure(yscrollcommand=self.hist_scrollbar_y.set, xscrollcommand=self.hist_scrollbar_x.set)
        
        self.hist_canvas.grid(row=0, column=0, sticky="nsew")
        self.hist_scrollbar_y.grid(row=0, column=1, sticky="ns")
        self.hist_scrollbar_x.grid(row=1, column=0, sticky="ew")
        
        self.hist_canvas_frame.columnconfigure(0, weight=1)
        self.hist_canvas_frame.rowconfigure(0, weight=1)
        
        # History headers
        self.hist_headers = ["SEQ", "일자", "회사명", "작업명", "책임자성명\n(연락처)", "업무담당자\n(연락처)", "투입장비", "작업장소", "인원", "세부작업내용", "복사", "삭제"]
        self.hist_col_weights = [1, 2, 3, 5, 3, 3, 2, 2, 1, 6, 1, 1]
        self._create_history_headers()

    def _on_hist_canvas_configure(self, event):
        self.hist_canvas.itemconfig(self.hist_canvas_window, width=event.width)

    def _create_history_headers(self):
        for i, text in enumerate(self.hist_headers):
            lbl = ttk.Label(self.hist_scrollable_frame, text=text, style="Header.TLabel", anchor="center", justify="center")
            lbl.grid(row=0, column=i, sticky="nsew", padx=1, pady=1)
            self.hist_scrollable_frame.columnconfigure(i, weight=self.hist_col_weights[i])

    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)
        
    # _on_hist_canvas_configure removed as we don't use canvas for history anymore

    def _create_headers(self, parent_frame, is_history=False):
        # Only used for Top Section now
        if is_history: return 
        
        for i, text in enumerate(self.headers):
            lbl = ttk.Label(parent_frame, text=text, style="Header.TLabel", anchor="center", justify="center")
            lbl.grid(row=0, column=i, sticky="nsew", padx=1, pady=1)
            parent_frame.columnconfigure(i, weight=self.col_weights[i])

    def add_row(self, data: Dict[str, Any] = None):
        row_idx = len(self.rows) + 1
        current_row = row_idx
        widgets = []
        widget_map = {}
        
        # SEQ
        seq_lbl = ttk.Label(self.scrollable_frame, text=str(row_idx), anchor="center", background="#ffffff", relief="solid", borderwidth=1)
        seq_lbl.grid(row=current_row, column=0, sticky="nsew", padx=1, pady=1)
        widgets.append(seq_lbl)
        
        keys = ['date', 'company', 'job_name', 'manager', 'staff', 'equipment', 'location', 'personnel', 'details']
        today_str = datetime.datetime.now().strftime("%m/%d")
        
        for i, key in enumerate(keys):
            col_idx = i + 1
            text_widget = tk.Text(self.scrollable_frame, height=2, width=10, font=("Malgun Gothic", 10), wrap="word", relief="solid", borderwidth=1, undo=True)
            text_widget.grid(row=current_row, column=col_idx, sticky="nsew", padx=1, pady=1)
            text_widget.bind("<Tab>", self._focus_next_widget)
            text_widget.bind("<Shift-Tab>", self._focus_prev_widget)

            if data and key in data:
                text_widget.insert("1.0", data[key])
            elif key == 'date' and not data:
                text_widget.insert("1.0", today_str)
            
            widgets.append(text_widget)
            widget_map[key] = text_widget
            
        # Delete Button
        del_btn = ttk.Button(self.scrollable_frame, text="X", style="Delete.TButton", width=3)
        del_btn.configure(command=lambda: self.delete_row(widgets))
        del_btn.grid(row=current_row, column=len(keys)+1, sticky="nsew", padx=1, pady=1)
        widgets.append(del_btn)
        
        self.rows.append((widgets, widget_map))

    def delete_row(self, row_widgets):
        target_idx = -1
        for i, (widgets, _) in enumerate(self.rows):
            if widgets == row_widgets:
                target_idx = i
                break
        if target_idx == -1: return
        for w in row_widgets: w.destroy()
        self.rows.pop(target_idx)
        self._refresh_grid()

    def _refresh_grid(self):
        for i, (widgets, _) in enumerate(self.rows):
            row_idx = i + 1
            widgets[0].configure(text=str(row_idx))
            for col_idx, widget in enumerate(widgets):
                widget.grid(row=row_idx, column=col_idx, sticky="nsew", padx=1, pady=1)

    def _focus_next_widget(self, event):
        event.widget.tk_focusNext().focus()
        return "break"

    def _focus_prev_widget(self, event):
        event.widget.tk_focusPrev().focus()
        return "break"

    def clear_rows(self):
        for widgets, _ in list(self.rows):
            self.delete_row(widgets)

    def load_previous(self):
        last_session = data_manager.get_last_session()
        if not last_session:
            messagebox.showinfo("Info", "No previous history found.")
            return
        self.clear_rows()
        for row_data in last_session:
            self.add_row(row_data)

    def load_history_view(self):
        """Loads all accumulated history into the bottom history view with delete buttons."""
        # Clear existing history rows (keep headers at row 0)
        for widget in self.hist_scrollable_frame.winfo_children():
            info = widget.grid_info()
            if info and int(info.get('row', 0)) > 0:
                widget.destroy()
        
        all_history = data_manager.get_all_history()
        if not all_history:
            ttk.Label(self.hist_scrollable_frame, text="No history available.", background="#f8f8f8").grid(row=1, column=0, columnspan=12, sticky="w", padx=5, pady=5)
            return
            
        keys = ['date', 'company', 'job_name', 'manager', 'staff', 'equipment', 'location', 'personnel', 'details']
        
        for row_idx, data in enumerate(all_history):
            grid_row = row_idx + 1  # +1 for header
            
            # SEQ Label (keep as label, no need to copy)
            seq_lbl = ttk.Label(self.hist_scrollable_frame, text=str(row_idx + 1), anchor="center", background="#e8e8e8", relief="solid", borderwidth=1)
            seq_lbl.grid(row=grid_row, column=0, sticky="nsew", padx=1, pady=1)
            
            # Data cells - use Text widgets for text selection
            for i, key in enumerate(keys):
                val = data.get(key, "")
                # Create a read-only Text widget
                cell = tk.Text(self.hist_scrollable_frame, height=2, width=10, font=("Malgun Gothic", 9), 
                              wrap="word", relief="solid", borderwidth=1, bg="#f0f0f0")
                cell.insert("1.0", val)
                cell.configure(state="disabled")  # Make read-only but still selectable
                cell.grid(row=grid_row, column=i+1, sticky="nsew", padx=1, pady=1)
            
            # Copy button
            copy_btn = ttk.Button(self.hist_scrollable_frame, text="↑", width=3,
                                 command=lambda d=data: self.copy_history_row(d))
            copy_btn.grid(row=grid_row, column=len(keys)+1, sticky="nsew", padx=1, pady=1)
            
            # Delete button
            del_btn = ttk.Button(self.hist_scrollable_frame, text="X", style="Delete.TButton", width=3,
                                 command=lambda idx=row_idx: self.delete_history_row(idx))
            del_btn.grid(row=grid_row, column=len(keys)+2, sticky="nsew", padx=1, pady=1)

    def copy_history_row(self, row_data: Dict[str, Any]):
        """Copies a row from history to the input section above."""
        # Remove internal fields before copying
        clean_data = {k: v for k, v in row_data.items() if not k.startswith('_')}
        self.add_row(clean_data)

    def delete_history_row(self, row_index: int):
        """Deletes a row from the history and refreshes the view."""
        data_manager.delete_row_from_history(row_index)
        self.load_history_view()

    def get_current_data(self) -> List[Dict[str, Any]]:
        data = []
        for _, widget_map in self.rows:
            row_data = {}
            for k, w in widget_map.items():
                text_val = w.get("1.0", "end-1c").strip()
                row_data[k] = text_val
            data.append(row_data)
        return data

    def send_email(self):
        data = self.get_current_data()
        if not data:
            messagebox.showwarning("Warning", "No data to send.")
            return
        recipient = self.recipient_var.get()
        subject = self.subject_var.get()
        
        # Save settings and history
        data_manager.save_settings(recipient, subject)
        data_manager.save_session(data)
        
        success, msg = email_sender.create_draft_email(recipient, subject, data)
        if success:
            messagebox.showinfo("Success", msg)
            self.load_history_view()
        else:
            messagebox.showerror("Error", msg)

if __name__ == "__main__":
    root = tk.Tk()
    app = WorkPermitApp(root)
    root.mainloop()
