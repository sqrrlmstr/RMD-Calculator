
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
from tkcalendar import DateEntry
from datetime import datetime

# IRS Uniform Lifetime Table (2022+)
UNIFORM_LIFETIME_TABLE = {
    age: divisor for age, divisor in [
        (72, 27.4), (73, 26.5), (74, 25.5), (75, 24.6), (76, 23.7), (77, 22.9),
        (78, 22.0), (79, 21.1), (80, 20.2), (81, 19.4), (82, 18.5), (83, 17.7),
        (84, 16.8), (85, 16.0), (86, 15.2), (87, 14.4), (88, 13.7), (89, 12.9),
        (90, 12.2), (91, 11.5), (92, 10.8), (93, 10.1), (94, 9.5), (95, 8.9),
        (96, 8.4), (97, 7.8), (98, 7.3), (99, 6.8), (100, 6.4), (101, 6.0),
        (102, 5.6), (103, 5.2), (104, 4.9), (105, 4.5), (106, 4.2), (107, 3.9),
        (108, 3.7), (109, 3.4), (110, 3.1), (111, 2.9), (112, 2.6), (113, 2.4),
        (114, 2.1), (115, 1.9), (116, 1.7), (117, 1.5), (118, 1.4), (119, 1.2), (120, 1.0)
    ]
}

# IRS Single Life Table (2022+)
SINGLE_LIFE_TABLE = {
    age: divisor for age, divisor in [
        (0, 84.6), (1, 83.7), (2, 82.8), (3, 81.8), (4, 80.8), (5, 79.8), (6, 78.8),
        (7, 77.8), (8, 76.8), (9, 75.8), (10, 74.8), (11, 73.8), (12, 72.8), (13, 71.8),
        (14, 70.8), (15, 69.8), (16, 68.8), (17, 67.8), (18, 66.8), (19, 65.8), (20, 64.8),
        (21, 63.8), (22, 62.8), (23, 61.8), (24, 60.8), (25, 59.8), (26, 58.8), (27, 57.8),
        (28, 56.8), (29, 55.8), (30, 54.8), (31, 53.8), (32, 52.8), (33, 51.8), (34, 50.8),
        (35, 49.8), (36, 48.8), (37, 47.8), (38, 46.8), (39, 45.8), (40, 44.8), (41, 43.8),
        (42, 42.8), (43, 41.8), (44, 40.8), (45, 39.8), (46, 38.8), (47, 37.8), (48, 36.8),
        (49, 35.8), (50, 34.8), (51, 33.8), (52, 32.8), (53, 31.8), (54, 30.8), (55, 29.8),
        (56, 28.8), (57, 27.8), (58, 26.8), (59, 25.8), (60, 24.8), (61, 23.8), (62, 22.8),
        (63, 21.8), (64, 20.8), (65, 19.8), (66, 18.8), (67, 17.8), (68, 16.8), (69, 15.8),
        (70, 14.8), (71, 13.8), (72, 12.8), (73, 11.8), (74, 10.8), (75, 9.8), (76, 8.8),
        (77, 7.8), (78, 6.8), (79, 5.8), (80, 4.8), (81, 3.8), (82, 2.8), (83, 1.8), (84, 0.9)
    ]
}

def get_rbd_age(birth_year):
    """Get Required Beginning Date age based on birth year (SECURE Act 2.0)"""
    if birth_year <= 1950:
        return 72  # Legacy rule
    elif birth_year <= 1959:
        return 73  # SECURE Act 2.0
    else:
        return 75  # Born 1960+, starting 2033

def check_rmd_required(dob, year, is_roth=False, still_working=False, owns_5_percent=False):
    """Check if RMD is required for given year"""
    birth_date = datetime.strptime(dob, "%Y-%m-%d")
    age = year - birth_date.year
    if datetime(year, 12, 31) < birth_date.replace(year=year):
        age -= 1
    
    rbd_age = get_rbd_age(birth_date.year)
    
    # Roth IRAs don't require RMDs for original owner
    if is_roth:
        return False, f"Roth IRAs don't require RMDs for original owner"
    
    # Still working exception (doesn't apply to IRAs, only employer plans)
    if still_working and not owns_5_percent and year < 2024:  # Simplified check
        return False, f"Still working exception may apply"
    
    if age < rbd_age:
        return False, f"RMDs not required until age {rbd_age}"
    
    return True, None

def calculate_10_year_rule(fmv, death_year, current_year):
    """Calculate 10-year rule distribution"""
    years_remaining = 10 - (current_year - death_year)
    if years_remaining <= 0:
        return fmv, f"Must distribute entire balance by year {death_year + 10}"
    elif years_remaining == 1:
        return fmv, f"Final year - must distribute entire remaining balance"
    else:
        return 0, f"No annual RMD required. Must distribute all by {death_year + 10}. {years_remaining} years remaining."

def calculate_owner_rmd(fmv, year, dob, account_type="Traditional", still_working=False, owns_5_percent=False):
    try:
        # Check if RMD is required
        required, message = check_rmd_required(dob, year, account_type=="Roth", still_working, owns_5_percent)
        if not required:
            return 0, message
            
        birth_date = datetime.strptime(dob, "%Y-%m-%d")
        age = year - birth_date.year
        if datetime(year, 12, 31) < birth_date.replace(year=year):
            age -= 1
        divisor = UNIFORM_LIFETIME_TABLE.get(age)
        if not divisor:
            return None, f"No Uniform Lifetime Table divisor for age {age}."
        rmd = fmv / divisor
        
        # Add RBD age info to the result display, but don't treat it as an error
        rbd_age = get_rbd_age(birth_date.year)
        
        return rmd, None  # Return None for error since calculation was successful
    except Exception as e:
        return None, str(e)


def calculate_beneficiary_rmd(fmv, year, beneficiary_dob, owner_dob, is_surviving_spouse, 
                            death_year=None, use_10_year_rule=False, is_disabled=False, 
                            owner_died_after_rbd=True, is_roth=False):
    try:
        # For Roth inherited IRAs, still subject to beneficiary distribution rules
        if is_roth and not is_surviving_spouse:
            # Roth inherited by non-spouse follows same rules but no RMDs for original owner
            pass
            
        # 10-year rule for non-spouse beneficiaries (SECURE Act)
        if use_10_year_rule and not is_surviving_spouse and not is_disabled:
            if death_year:
                return calculate_10_year_rule(fmv, death_year, year)
            else:
                return None, "Death year required for 10-year rule calculation"
        
        # Calculate beneficiary age
        ben_birth_date = datetime.strptime(beneficiary_dob, "%Y-%m-%d")
        ben_age = year - ben_birth_date.year
        if datetime(year, 12, 31) < ben_birth_date.replace(year=year):
            ben_age -= 1
            
        # For surviving spouse, use the more favorable calculation
        if is_surviving_spouse:
            # Calculate what owner's RMD would be using Uniform Lifetime Table
            owner_birth_date = datetime.strptime(owner_dob, "%Y-%m-%d")
            owner_age = year - owner_birth_date.year
            if datetime(year, 12, 31) < owner_birth_date.replace(year=year):
                owner_age -= 1
                
            # Get divisors from both tables
            uniform_divisor = UNIFORM_LIFETIME_TABLE.get(ben_age)  # Spouse uses their age with Uniform table
            single_divisor = SINGLE_LIFE_TABLE.get(ben_age)
            
            # Use the larger divisor (results in smaller RMD)
            if uniform_divisor and single_divisor:
                divisor = max(uniform_divisor, single_divisor)
                table_used = "Uniform Lifetime" if uniform_divisor > single_divisor else "Single Life"
            elif uniform_divisor:
                divisor = uniform_divisor
                table_used = "Uniform Lifetime"
            elif single_divisor:
                divisor = single_divisor
                table_used = "Single Life"
            else:
                return None, f"No divisor available for beneficiary age {ben_age}."
        else:
            # Non-spouse beneficiary uses Single Life Table (if not using 10-year rule)
            divisor = SINGLE_LIFE_TABLE.get(ben_age)
            table_used = "Single Life"
            if not divisor:
                return None, f"No Single Life Table divisor for beneficiary age {ben_age}."
        
        rmd = fmv / divisor
        info = f"Using {table_used} Table"
        if is_roth:
            info += " (Inherited Roth IRA)"
        
        return rmd, info
    except Exception as e:
        return None, str(e)


class RMDCalculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("RMD Calculator")
        self.geometry("620x580")
        self.configure(bg="#f4f6fa")

        style = ttk.Style(self)
        style.theme_use('clam')
        style.configure('TLabel', background="#f4f6fa", font=("Segoe UI", 11))
        style.configure('Header.TLabel', font=("Segoe UI", 18, "bold"), foreground="#2c3e50", background="#f4f6fa")
        style.configure('TButton', font=("Segoe UI", 11), padding=6)
        style.configure('TEntry', font=("Segoe UI", 11))
        style.configure('TCombobox', font=("Segoe UI", 11))

        header = ttk.Label(self, text="RMD Calculator", style="Header.TLabel")
        header.pack(pady=(18, 10))

        main_frame = ttk.Frame(self, padding=18, style='TFrame')
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Calculation type
        row1 = ttk.Frame(main_frame)
        row1.pack(fill=tk.X, pady=6)
        ttk.Label(row1, text="Calculation Type:", width=20).pack(side=tk.LEFT)
        self.calc_type_var = tk.StringVar(value="Owner")
        self.calc_type_menu = ttk.Combobox(row1, textvariable=self.calc_type_var, values=["Owner", "Beneficiary"], state="readonly", width=18)
        self.calc_type_menu.pack(side=tk.LEFT, padx=8)
        self.calc_type_menu.bind("<<ComboboxSelected>>", lambda e: self.on_calc_type_change(self.calc_type_var.get()))

        # FMV
        row2 = ttk.Frame(main_frame)
        row2.pack(fill=tk.X, pady=6)
        ttk.Label(row2, text="Fair Market Value (FMV):", width=20).pack(side=tk.LEFT)
        self.fmv_entry = ttk.Entry(row2, width=20)
        self.fmv_entry.pack(side=tk.LEFT, padx=8)

        # Distribution Year
        row3 = ttk.Frame(main_frame)
        row3.pack(fill=tk.X, pady=6)
        ttk.Label(row3, text="Distribution Year:", width=20).pack(side=tk.LEFT)
        self.year_entry = ttk.Entry(row3, width=20)
        self.year_entry.pack(side=tk.LEFT, padx=8)
    
        # Owner DOB
        row4 = ttk.Frame(main_frame)
        row4.pack(fill=tk.X, pady=6)
        self.dob_label = ttk.Label(row4, text="Owner Date of Birth:", width=20)
        self.dob_label.pack(side=tk.LEFT)
        self.dob_entry = DateEntry(row4, date_pattern='yyyy-mm-dd', width=18, background='darkblue', foreground='white', borderwidth=2)
        self.dob_entry.pack(side=tk.LEFT, padx=8)
        self.dob_dec_btn = ttk.Button(row4, text="<<", width=3, command=lambda: self.change_year(self.dob_entry, -10))
        self.dob_dec_btn.pack(side=tk.LEFT, padx=2)
        self.dob_inc_btn = ttk.Button(row4, text=">>", width=3, command=lambda: self.change_year(self.dob_entry, 10))
        self.dob_inc_btn.pack(side=tk.LEFT, padx=2)
    
        # Beneficiary DOB
        row5 = ttk.Frame(main_frame)
        row5.pack(fill=tk.X, pady=6)
        self.beneficiary_dob_label = ttk.Label(row5, text="Beneficiary Date of Birth:", width=20)
        self.beneficiary_dob_label.pack(side=tk.LEFT)
        self.beneficiary_dob_entry = DateEntry(row5, date_pattern='yyyy-mm-dd', width=18, background='darkblue', foreground='white', borderwidth=2)
        self.beneficiary_dob_entry.pack(side=tk.LEFT, padx=8)
        self.ben_dec_btn = ttk.Button(row5, text="<<", width=3, command=lambda: self.change_year(self.beneficiary_dob_entry, -10))
        self.ben_dec_btn.pack(side=tk.LEFT, padx=2)
        self.ben_inc_btn = ttk.Button(row5, text=">>", width=3, command=lambda: self.change_year(self.beneficiary_dob_entry, 10))
        self.ben_inc_btn.pack(side=tk.LEFT, padx=2)
        
        # Surviving spouse checkbox (for beneficiary calculations)
        row6 = ttk.Frame(main_frame)
        row6.pack(fill=tk.X, pady=6)
        self.spouse_var = tk.BooleanVar()
        self.spouse_checkbox = ttk.Checkbutton(row6, text="Beneficiary is surviving spouse", variable=self.spouse_var)
        self.spouse_checkbox.pack(side=tk.LEFT)
        
        # Additional options
        row7 = ttk.Frame(main_frame)
        row7.pack(fill=tk.X, pady=6)
        ttk.Label(row7, text="Account Type:", width=20).pack(side=tk.LEFT)
        self.account_type_var = tk.StringVar(value="Traditional")
        self.account_type_menu = ttk.Combobox(row7, textvariable=self.account_type_var, values=["Traditional", "Roth"], state="readonly", width=18)
        self.account_type_menu.pack(side=tk.LEFT, padx=8)
        
        # Work status options (for owner calculations)
        row8 = ttk.Frame(main_frame)
        row8.pack(fill=tk.X, pady=6)
        self.still_working_var = tk.BooleanVar()
        self.still_working_checkbox = ttk.Checkbutton(row8, text="Still working (401k only)", variable=self.still_working_var)
        self.still_working_checkbox.pack(side=tk.LEFT)
        
        row9 = ttk.Frame(main_frame)
        row9.pack(fill=tk.X, pady=6)
        self.owns_5_percent_var = tk.BooleanVar()
        self.owns_5_percent_checkbox = ttk.Checkbutton(row9, text="Owns 5%+ of company", variable=self.owns_5_percent_var)
        self.owns_5_percent_checkbox.pack(side=tk.LEFT)
        
        # Beneficiary-specific options
        row10 = ttk.Frame(main_frame)
        row10.pack(fill=tk.X, pady=6)
        self.use_10_year_var = tk.BooleanVar()
        self.use_10_year_checkbox = ttk.Checkbutton(row10, text="Use 10-year rule (non-spouse)", variable=self.use_10_year_var)
        self.use_10_year_checkbox.pack(side=tk.LEFT)
        
        row11 = ttk.Frame(main_frame)
        row11.pack(fill=tk.X, pady=6)
        self.disabled_var = tk.BooleanVar()
        self.disabled_checkbox = ttk.Checkbutton(row11, text="Beneficiary is disabled/chronically ill", variable=self.disabled_var)
        self.disabled_checkbox.pack(side=tk.LEFT)
        
        # Death year for 10-year rule
        row12 = ttk.Frame(main_frame)
        row12.pack(fill=tk.X, pady=6)
        ttk.Label(row12, text="Owner Death Year:", width=20).pack(side=tk.LEFT)
        self.death_year_entry = ttk.Entry(row12, width=20)
        self.death_year_entry.pack(side=tk.LEFT, padx=8)
        
        # Hide all beneficiary and work-related fields initially
        self.beneficiary_dob_label.pack_forget()
        self.beneficiary_dob_entry.pack_forget()
        self.ben_dec_btn.pack_forget()
        self.ben_inc_btn.pack_forget()
        row6.pack_forget()
        row8.pack_forget()
        row9.pack_forget()
        row10.pack_forget()
        row11.pack_forget()
        row12.pack_forget()
    
        # Calculate button
        self.calc_btn = ttk.Button(main_frame, text="Calculate RMD", command=self.on_calculate)
        self.calc_btn.pack(pady=(18, 8))
    
        # Result label
        self.result_label = ttk.Label(main_frame, text="", font=("Segoe UI", 13, "bold"), foreground="#2980b9")
        self.result_label.pack(pady=(8, 0))
    
    def change_year(self, date_entry, delta):
        # Get current date from DateEntry
        cur_date = date_entry.get_date()
        try:
            new_year = cur_date.year + delta
            # Clamp year to reasonable range
            if new_year < 1900:
                new_year = 1900
            elif new_year > 2100:
                new_year = 2100
            new_date = cur_date.replace(year=new_year)
            date_entry.set_date(new_date)
        except Exception:
            pass

    def on_calc_type_change(self, value):
        if value == "Owner":
            # Show owner fields, hide beneficiary fields
            self.dob_label.config(text="Owner Date of Birth:")
            self.dob_label.pack(side=tk.LEFT)
            self.dob_entry.pack(side=tk.LEFT, padx=8)
            self.dob_dec_btn.pack(side=tk.LEFT, padx=2)
            self.dob_inc_btn.pack(side=tk.LEFT, padx=2)
            
            # Show work-related options for owner
            self.still_working_checkbox.master.pack(fill=tk.X, pady=6)
            self.owns_5_percent_checkbox.master.pack(fill=tk.X, pady=6)
            
            # Hide beneficiary fields
            self.beneficiary_dob_label.pack_forget()
            self.beneficiary_dob_entry.pack_forget()
            self.ben_dec_btn.pack_forget()
            self.ben_inc_btn.pack_forget()
            self.spouse_checkbox.master.pack_forget()
            self.use_10_year_checkbox.master.pack_forget()
            self.disabled_checkbox.master.pack_forget()
            self.death_year_entry.master.pack_forget()
        else:
            # For beneficiary calculations, show both owner and beneficiary fields
            self.dob_label.config(text="Deceased Owner DOB:")
            self.dob_label.pack(side=tk.LEFT)
            self.dob_entry.pack(side=tk.LEFT, padx=8)
            self.dob_dec_btn.pack(side=tk.LEFT, padx=2)
            self.dob_inc_btn.pack(side=tk.LEFT, padx=2)
            self.beneficiary_dob_label.pack(side=tk.LEFT)
            self.beneficiary_dob_entry.pack(side=tk.LEFT, padx=8)
            self.ben_dec_btn.pack(side=tk.LEFT, padx=2)
            self.ben_inc_btn.pack(side=tk.LEFT, padx=2)
            
            # Show beneficiary-specific options
            self.spouse_checkbox.master.pack(fill=tk.X, pady=6)
            self.use_10_year_checkbox.master.pack(fill=tk.X, pady=6)
            self.disabled_checkbox.master.pack(fill=tk.X, pady=6)
            self.death_year_entry.master.pack(fill=tk.X, pady=6)
            
            # Hide work-related options
            self.still_working_checkbox.master.pack_forget()
            self.owns_5_percent_checkbox.master.pack_forget()

    def on_calculate(self):
        try:
            # Remove commas from FMV input and convert to float
            fmv_text = self.fmv_entry.get().replace(',', '')
            fmv = float(fmv_text)
            year = int(self.year_entry.get())
            calc_type = self.calc_type_var.get()
            account_type = self.account_type_var.get()
            
            if calc_type == "Owner":
                dob = self.dob_entry.get_date().strftime('%Y-%m-%d')
                still_working = self.still_working_var.get()
                owns_5_percent = self.owns_5_percent_var.get()
                
                rmd, error = calculate_owner_rmd(
                    fmv, year, dob, 
                    account_type=account_type,
                    still_working=still_working,
                    owns_5_percent=owns_5_percent
                )
            else:
                # Beneficiary calculation requires both dates
                owner_dob = self.dob_entry.get_date().strftime('%Y-%m-%d')
                beneficiary_dob = self.beneficiary_dob_entry.get_date().strftime('%Y-%m-%d')
                is_surviving_spouse = self.spouse_var.get()
                use_10_year_rule = self.use_10_year_var.get()
                disabled_beneficiary = self.disabled_var.get()
                death_year = int(self.death_year_var.get()) if self.death_year_var.get() else year - 1
                
                rmd, error = calculate_beneficiary_rmd(
                    fmv, year, beneficiary_dob, owner_dob, is_surviving_spouse,
                    account_type=account_type,
                    use_10_year_rule=use_10_year_rule,
                    disabled_beneficiary=disabled_beneficiary,
                    death_year=death_year
                )
                
            if error:
                messagebox.showerror("Error", error)
            elif rmd == 0:
                self.result_label.config(text="No RMD required for this year")
            else:
                self.result_label.config(text=f"RMD: ${rmd:,.2f}")
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers.")
        except Exception as e:
            messagebox.showerror("Error", f"Calculation error: {str(e)}")


if __name__ == "__main__":
    app = RMDCalculator()
    app.mainloop()
