import os
import tkinter as tk
from tkinter import messagebox, scrolledtext, filedialog
import datetime
import json
import threading
import queue
import re

import webbrowser

# Local (offline) Primer1 engine - a Python port of the original Java program
from primer1_engine import run_primer1_string
from primer_blast_link import parse_outputs, primer_pairs, pair_url
import tk_hebrew_fix as htk     # עברית תקינה בווינדוס ובלינוקס: https://github.com/sgbmzm/tk_hebrew_fix
from app_version import APP_VERSION
from primer1_help import HELP
import primer1_plus_data as pdata      # Primer1 Plus: ready sequences from chromosome Y and mitochondria
import tkinter.font as tkfont


# ================= LANGUAGE (English / Hebrew) =================
# Hebrew is shown correctly (right-to-left) by tk_hebrew_fix, with the regular Python (Tk 8.6) on Windows and Linux.
# (the file keeps its old name, from when the program was called primer1_GUI, so saved choices are kept)
SETTINGS_FILE = os.path.join(os.path.expanduser("~"), ".primer1_gui_settings.json")

STRINGS = {
    "en": {
        "title": "Primer1 Plus - Tetra-ARMS PCR primers for Y-DNA and mtDNA (offline, based on Primer1: https://primer1.soton.ac.uk/primer1.html)",
        "menu_ref": "Ready sequence",
        "menu_y": "Chromosome Y (hg38) - by position or SNP name...",
        "menu_mt": "Mitochondria (rCRS) - by position, mutation or branch...",
        "y_title": "Ready sequence - chromosome Y (GRCh38 / hg38)",
        "mt_title": "Ready sequence - mitochondria (rCRS)",
        "y_prompt": "hg38 position (e.g. 20577481) or SNP name (e.g. M269):",
        "mt_prompt": "rCRS position (e.g. 8530), mutation (e.g. A8530G) or branch (e.g. T1a1j):",
        "search": "Search",
        "use": "Use the selected line",
        "not_found": "Not found.",
        "choose_line": "Choose a line first.",
        "loading_y": "Loading chromosome Y (once)...",
        "found_n": "Found: {n}. Choose a line and press 'Use'.",
        "no_snp_here": "position {pos} (no known SNP here) - fill Allele 2 yourself",
        "has_n": "The 1,000 bases around this position include {n} unknown bases (N). Primers may not be found.",
        "filled": "The sequence (1,000 bases, the SNP at position 501), Allele 1 and Allele 2 were filled in.",
        "lang_button": "עברית",
        "dna_frame": "Enter DNA sequence (up to 1,000 bases. Mark the SNP like ACG[T]GCA to fill SNP position and Allele 1 automatically)",
        "params_frame": "PCR Parameters",
        "general": "General (change values)",
        "size": "Primer length",
        "product": "Inner Products lengthes",
        "tm": "Tm / GC",
        "complex": "Chance for complementarity and dimer",
        "chem": "Chemistry",
        "snp_pos": "SNP position (in sequence)",
        "allele1": "Allele 1 (As in sequence)",
        "allele2": "Allele 2 (Derived allele)",
        "outputs": "Num. of Outputs requested",
        "opt_size": "Opt primer length",
        "max_size": "Max length",
        "min_size": "Min length",
        "opt_product": "Opt length",
        "max_product": "Max length",
        "min_product": "Min length",
        "max_ratio": "Max 2 amplicons diff (was 1.5)",
        "min_ratio": "Min 2 amplicons diff (was 1.1)",
        "opt_tm": "Opt Tm",
        "max_tm": "Max Tm",
        "min_tm": "Min Tm",
        "max_gc": "Max GC",
        "min_gc": "Min GC",
        "max_compl": "Max complementarity",
        "max_3compl": "3' complementarity (Dimer)",
        "salt": "Salt concentration (mM)",
        "primer_conc": "primer concentration (nM)",
        "find": "Find Primers",
        "save": "Save Output to TXT",
        "site": "Open Primer1 Website",
        "help": "Help",
        "help_title": "Primer1 Plus - Help",
        "unlock": "Allow changing the advanced parameters (not recommended)",
        "unlock_title": "Advanced parameters",
        "unlock_warn": "It is not recommended to change these parameters unless you are sure of what you are doing.\nThe default values suit most cases.\n\nAllow changing them anyway?",
        "help_site": "Official help page (website)",
        "close": "Close",
        "ready": "Ready (offline - no network needed)",
        "running": "Running... (usually less than a second)",
        "done": "Done (offline)",
        "stopped": "Stopped - see message",
        "blast_frame": "Check in the whole genome - NCBI Primer-BLAST (opens in the browser with everything filled in; press 'Get Primers' there)",
        "blast_num": "OUTPUT number:",
        "outer": "Outer pair",
        "positive": "Positive pair (derived allele = Allele 2)",
        "blast_info": "Human, RefSeq genomes, 2 mismatches, max 2000",
        "output": "Output",
        "err": "Error",
        "no_seq": "Please enter DNA sequence",
        "saved_title": "Saved",
        "saved": "File saved successfully",
        "not_finished": "The run did not finish normally.",
        "orig_stops": "The original Primer1 program also stops on this input.",
        "try_change": "Try changing the parameters (e.g. product size or primer length).",
        "no_outputs": "No primer outputs yet. Press 'Find Primers' first.",
        "num_not_number": "Output number must be a number",
        "num_not_found": "OUTPUT {num} not found (there are {count} outputs)",
        "no_positive": "Allele 2 (derived) does not match the inner primers of this output, so the positive pair is not known.",
    },
    "he": {
        "title": "Primer1 Plus - פריימרים ל-Tetra-ARMS PCR לכרומוזום Y ולדנ\"א מיטוכונדרי (בלי רשת, מבוסס על Primer1: https://primer1.soton.ac.uk/primer1.html)",
        "menu_ref": "רצף מוכן",
        "menu_y": "כרומוזום Y (hg38) - לפי מיקום או שם SNP...",
        "menu_mt": "מיטוכונדריה (rCRS) - לפי מיקום, מוטציה או ענף...",
        "y_title": "רצף מוכן - כרומוזום Y (GRCh38 / hg38)",
        "mt_title": "רצף מוכן - מיטוכונדריה (rCRS)",
        "y_prompt": "מיקום לפי hg38 (למשל 20577481) או שם SNP (למשל M269):",
        "mt_prompt": "מיקום לפי rCRS (למשל 8530), מוטציה (למשל A8530G) או ענף (למשל T1a1j):",
        "search": "חפש",
        "use": "השתמש בשורה שנבחרה",
        "not_found": "לא נמצא.",
        "choose_line": "בחר קודם שורה.",
        "loading_y": "טוען את כרומוזום Y (פעם אחת)...",
        "found_n": "נמצאו: {n}. בחר שורה ולחץ 'השתמש'.",
        "no_snp_here": "מיקום {pos} (אין כאן SNP ידוע) - את אלל 2 צריך למלא לבד",
        "has_n": "ב-1,000 הבסיסים סביב המיקום הזה יש {n} בסיסים לא ידועים (N). ייתכן שלא יימצאו פריימרים.",
        "filled": "מולאו: הרצף (1,000 בסיסים, ה-SNP במיקום 501), אלל 1 ואלל 2.",
        "lang_button": "English",
        "dna_frame": "הזן רצף DNA (עד 1,000 בסיסים). סמן את ה-SNP כך: ACG[T]GCA, ומיקום ה-SNP ואלל 1 יתמלאו לבד",
        "params_frame": "פרמטרים ל-PCR",
        "general": "כללי (אפשר לשנות)",
        "size": "אורך פריימר",
        "product": "אורכי התוצרים הפנימיים",
        "tm": "Tm / GC",
        "complex": "סיכוי להשלמה ולדיימר",
        "chem": "כימיה",
        "snp_pos": "מיקום ה-SNP (ברצף)",
        "allele1": "אלל 1 (כמו ברצף)",
        "allele2": "אלל 2 (האלל הנגזר)",
        "outputs": "מספר תוצאות מבוקש",
        "opt_size": "אורך מיטבי",
        "max_size": "אורך מרבי",
        "min_size": "אורך מזערי",
        "opt_product": "אורך מיטבי",
        "max_product": "אורך מרבי",
        "min_product": "אורך מזערי",
        "max_ratio": "יחס מרבי בין שני התוצרים (היה 1.5)",
        "min_ratio": "יחס מזערי בין שני התוצרים (היה 1.1)",
        "opt_tm": "Tm מיטבי",
        "max_tm": "Tm מרבי",
        "min_tm": "Tm מזערי",
        "max_gc": "GC מרבי (%)",
        "min_gc": "GC מזערי (%)",
        "max_compl": "השלמה מרבית",
        "max_3compl": "השלמה בקצה 3' (דיימר)",
        "salt": "ריכוז מלח (mM)",
        "primer_conc": "ריכוז פריימר (nM)",
        "find": "מצא פריימרים",
        "save": "שמור את הפלט לקובץ TXT",
        "site": "אתר Primer1",
        "help": "עזרה",
        "help_title": "Primer1 Plus - עזרה",
        "unlock": "אפשר שינוי של הפרמטרים המתקדמים (לא מומלץ)",
        "unlock_title": "פרמטרים מתקדמים",
        "unlock_warn": "לא כדאי לשנות את הפרמטרים האלה אם אינך בטוח במה שאתה עושה.\nערכי ברירת המחדל מתאימים לרוב המקרים.\n\nלאפשר בכל זאת לשנות אותם?",
        "help_site": "דף העזרה הרשמי (באתר, באנגלית)",
        "close": "סגור",
        "ready": "מוכן (בלי רשת)",
        "running": "מחשב... (בדרך כלל פחות משנייה)",
        "done": "הסתיים (בלי רשת)",
        "stopped": "נעצר - ראה הודעה",
        "blast_frame": "בדיקה בכל הגנום - NCBI Primer-BLAST (נפתח בדפדפן עם כל השדות ממולאים; שם יש ללחוץ Get Primers)",
        "blast_num": "מספר OUTPUT:",
        "outer": "זוג חיצוני",
        "positive": "זוג חיובי (האלל הנגזר = אלל 2)",
        "blast_info": "אדם, RefSeq genomes, ‏2 אי-התאמות, מרבי 2000",
        "output": "פלט",
        "err": "שגיאה",
        "no_seq": "יש להזין רצף DNA",
        "saved_title": "נשמר",
        "saved": "הקובץ נשמר",
        "not_finished": "ההרצה לא הסתיימה כרגיל.",
        "orig_stops": "גם התוכנה המקורית Primer1 נעצרת על הקלט הזה.",
        "try_change": "נסה לשנות את הפרמטרים (למשל אורך התוצר או אורך הפריימר).",
        "no_outputs": "עדיין אין תוצאות. לחץ קודם על 'מצא פריימרים'.",
        "num_not_number": "מספר ה-OUTPUT חייב להיות מספר",
        "num_not_found": "OUTPUT {num} לא נמצא (יש {count} תוצאות)",
        "no_positive": "אלל 2 (הנגזר) לא מתאים לפריימרים הפנימיים של התוצאה הזו, ולכן הזוג החיובי לא ידוע.",
    },
}


def load_lang():
    try:
        with open(SETTINGS_FILE, encoding="utf-8") as f:
            lang = json.load(f).get("lang", "en")
            return lang if lang in STRINGS else "en"
    except Exception:
        return "en"


def save_lang(lang):
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump({"lang": lang}, f)
    except Exception:
        pass


lang = load_lang()


def T(key, native=False, **kw):
    """Text in the current language. Hebrew is prepared for right-to-left display by tk_hebrew_fix:
    native=True for message boxes (drawn by Windows itself, or by Tk on Linux), otherwise for Tk widgets."""
    text = STRINGS[lang].get(key, STRINGS["en"][key])
    if kw:
        text = text.format(**kw)
    # also in English: some texts have Hebrew (the language button). Text without Hebrew is not changed.
    return htk.prepare_dialog(text) if native else htk.prepare(text)


def is_rtl():
    return lang == "he"


def open_url(url):
    webbrowser.open(url)


def clean(seq):
    return seq.replace("\n", "").replace(" ", "").strip()


# ================= SAVE =================
def save_to_txt():
    file_path = filedialog.asksaveasfilename(
        defaultextension=".txt",
        filetypes=[("Text files", "*.txt")]
    )

    if not file_path:
        return

    seq = clean(text_seq.get("1.0", tk.END))
    result = output.get("1.0", tk.END)

    content = f"""Primer1 Results
====================
Date: {datetime.datetime.now()}

DNA Sequence:
{seq}

====================
RESULTS:
{result}
"""

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)

    messagebox.showinfo(T(native=True, key="saved_title"), T(native=True, key="saved"))


# ================= SNP MARKED WITH [ ] =================
def apply_bracket_marking(raw):
    """
    If the sequence contains a single base in square brackets, e.g. ...ACG[T]GCA...
    (the format produced by yDNA_tool), fill in the SNP position and Allele 1
    automatically. Returns the sequence without the brackets.
    """
    seq = clean(raw)
    m = re.search(r"\[([A-Za-z])\]", seq)
    if m and seq.count("[") == 1 and seq.count("]") == 1:
        pos = m.start() + 1                     # 1-based position of the SNP
        allele = m.group(1).upper()
        entries["snp_pos"].delete(0, tk.END)
        entries["snp_pos"].insert(0, str(pos))
        entries["allele1"].delete(0, tk.END)
        entries["allele1"].insert(0, allele)
    return seq.replace("[", "").replace("]", "")


# ================= RUN (offline, in background) =================
result_queue = queue.Queue()

# order of the 21 parameters after the sequence, as Primer1 expects them
PARAM_ORDER = ["snp_pos", "allele1", "allele2",
               "opt_size", "max_size", "min_size",
               "opt_product", "max_product", "min_product",
               "max_ratio", "min_ratio",
               "opt_tm", "max_tm", "min_tm",
               "max_gc", "min_gc",
               "max_compl", "max_3compl",
               "salt", "primer_conc", "outputs"]


def run_primer():
    seq = apply_bracket_marking(text_seq.get("1.0", tk.END))

    if not seq:
        messagebox.showerror(T(native=True, key="err"), T(native=True, key="no_seq"))
        return

    params = [seq] + [entries[k].get() for k in PARAM_ORDER]
    inputs = " ".join(p.strip() for p in params)

    # run in a background thread so the window does not freeze
    btn_run.config(state="disabled")
    set_status("running")
    output.delete("1.0", tk.END)

    def worker():
        try:
            text, ok, errors = run_primer1_string(inputs, timeout=120.0, return_status=True)
        except Exception as e:
            text, ok, errors = "", False, [str(e)]
        result_queue.put((text, ok, errors))

    threading.Thread(target=worker, daemon=True).start()
    root.after(100, check_result)


def check_result():
    try:
        text, ok, errors = result_queue.get_nowait()
    except queue.Empty:
        root.after(100, check_result)
        return

    output.delete("1.0", tk.END)
    output.insert(tk.END, text)
    btn_run.config(state="normal")

    if ok:
        set_status("done")
    else:
        msg = STRINGS[lang]["not_finished"]
        if errors:
            msg += "\n" + "\n".join(errors)
        else:
            msg += "\n" + STRINGS[lang]["orig_stops"]
        msg += "\n" + STRINGS[lang]["try_change"]
        set_status("stopped")
        messagebox.showwarning("Primer1", htk.prepare_dialog(msg))


# ================= WHOLE-GENOME CHECK (Primer-BLAST) =================
def open_primer_blast(kind):
    designs = parse_outputs(output.get("1.0", tk.END))
    if not designs:
        messagebox.showerror("Primer-BLAST", T(native=True, key="no_outputs"))
        return
    try:
        num = int(e_blast_output.get())
    except ValueError:
        messagebox.showerror("Primer-BLAST", T(native=True, key="num_not_number"))
        return
    design = next((d for d in designs if d["number"] == num), None)
    if design is None:
        messagebox.showerror("Primer-BLAST", T(native=True, key="num_not_found", num=num, count=len(designs)))
        return

    pairs = dict((k, (left, right)) for k, left, right in primer_pairs(design, entries["allele2"].get()))
    if kind not in pairs:
        messagebox.showerror("Primer-BLAST", T(native=True, key="no_positive"))
        return
    left, right = pairs[kind]
    open_url(pair_url(kind, left, right))



# ================= HELP (built in, English / Hebrew) =================
def show_help():
    """A window with the help text (primer1_help.py) in the current language."""
    win = tk.Toplevel(root)
    title = STRINGS[lang]["help_title"]
    win.title(htk.prepare_title(title))
    win.geometry("760x640+60+60")
    rtl = is_rtl()

    bar = tk.Frame(win)
    bar.pack(side="bottom", fill="x", pady=5)
    tk.Button(bar, text=T("close"), command=win.destroy).pack(side="left" if rtl else "right", padx=10)
    tk.Button(bar, text=T("help_site"), bg="mistyrose",
              command=lambda: open_url("https://primer1.soton.ac.uk/primer1help.html")).pack(side="right" if rtl else "left", padx=10)

    frame = tk.Frame(win)
    frame.pack(fill="both", expand=True, padx=8, pady=(8, 0))
    scroll = tk.Scrollbar(frame)
    # Hebrew: lines are broken here, not by Tk (see tk_hebrew_fix: wrap_lines), so wrap="none"
    t = tk.Text(frame, wrap="none" if rtl else "word", padx=8, pady=6, yscrollcommand=scroll.set)
    scroll.config(command=t.yview)
    scroll.pack(side="left" if rtl else "right", fill="y")
    t.pack(side="left", fill="both", expand=True)

    # a regular (proportional) font, not the default fixed-width font of Text widgets
    body_font = tkfont.nametofont("TkDefaultFont").copy()
    body_font.configure(size=11)
    head_font = body_font.copy()
    head_font.configure(weight="bold", size=13)
    t.configure(font=body_font)
    align = "right" if rtl else "left"
    t.tag_configure("p", justify=align, spacing1=2)
    t.tag_configure("h", justify=align, font=head_font, spacing1=10, spacing3=4)

    win.update_idletasks()
    width_px = max(300, t.winfo_width() - 40)   # the visible width of the text, with a margin
    for line in HELP[lang].strip("\n").split("\n"):
        if line.startswith("# "):
            parts, tag = [line[2:]], "h"
        elif rtl:
            parts, tag = htk.wrap_lines(line, body_font, width_px) if line else [""], "p"
        else:
            parts, tag = [line], "p"
        for part in parts:
            htk.text_insert(t, "end", part + "\n", tag) if rtl else t.insert("end", part + "\n", tag)
    if rtl:
        htk.fix_text_widget(t)
    t.configure(state="disabled")
    win.focus_set()

# ================= UI =================
root = tk.Tk()
root.geometry("1000x900+20+20")
unlock_var = tk.BooleanVar(value=False)

DEFAULTS = {
    "snp_pos": "501", "allele1": "X", "allele2": "Y", "outputs": "10",
    "opt_size": "28", "max_size": "30", "min_size": "26",
    "opt_product": "200", "max_product": "300", "min_product": "100",
    "max_ratio": "2", "min_ratio": "1.5",
    "opt_tm": "65", "max_tm": "80", "min_tm": "50", "max_gc": "80", "min_gc": "20",
    "max_compl": "8", "max_3compl": "3",
    "salt": "50", "primer_conc": "50",
}

# the groups of parameters: (frame title key, row, column, [parameter keys])
GROUPS = [
    ("general", 0, 0, ["snp_pos", "allele1", "allele2", "outputs"]),
    ("size", 0, 1, ["opt_size", "max_size", "min_size"]),
    ("product", 0, 2, ["opt_product", "max_product", "min_product", "max_ratio", "min_ratio"]),
    ("tm", 1, 0, ["opt_tm", "max_tm", "min_tm", "max_gc", "min_gc"]),
    ("complex", 1, 1, ["max_compl", "max_3compl"]),
    ("chem", 1, 2, ["salt", "primer_conc"]),
]

entries = {}
advanced_labels = []                 # labels of the locked (advanced) parameters
advanced_unlocked = False            # all parameters except "general" are locked until the user allows changing them
container = None
status_key = "ready"


def set_status(key):
    global status_key
    status_key = key
    status_var.set(T(key))



# ================= READY SEQUENCE: chromosome Y / mitochondria (Primer1 Plus) =================
def fill_from_reference(window_text, allele2):
    """Put the 1,000 bases (SNP marked [X]) in the sequence box; SNP position and Allele 1 fill themselves."""
    text_seq.delete("1.0", tk.END)
    text_seq.insert("1.0", window_text)
    apply_bracket_marking(window_text)
    entries["allele2"].delete(0, tk.END)
    entries["allele2"].insert(0, allele2)


def search_reference(kind, query):
    """Lines for the result list: (label, pos, allele2)."""
    q = query.strip()
    items = []
    if kind == "y":
        if q.replace(",", "").isdigit():
            pos = int(q.replace(",", ""))
            found = pdata.y_by_position(pos)
            if not found:
                return [(T("no_snp_here", pos=f"{pos:,}"), pos, "")]
        else:
            found = pdata.y_by_name(q)
        for pos, ref, alt, names in found:
            items.append((f"{names}  |  {pos:,}  |  {ref}>{alt}", pos, pdata.y_other_allele(pos, ref, alt)))
        return items
    # mitochondria
    m = pdata.parse_mutation(q)
    if m:
        pos, frm, to = m
        if not 1 <= pos <= pdata.MT_LENGTH:
            return []
        if to is None:
            return [(T("no_snp_here", pos=pos), pos, "")]
        branches = ", ".join(pdata.mt_branches_with(pos, to))
        items.append((f"{(frm or '') + str(pos) + to}  |  {branches}", pos, pdata.mt_other_allele(pos, frm, to)))
        return items
    node = pdata.mt_tree().get(q.upper())
    if node:
        name, parent, muts = node
        for tok in muts:
            mm = pdata.parse_mutation(tok)
            if mm and mm[2]:
                items.append((f"{name}: {tok}  |  {mm[0]}", mm[0], pdata.mt_other_allele(*mm)))
    return items


def open_reference(kind):
    """A window to choose a position / SNP from chromosome Y or the mitochondria."""
    win = tk.Toplevel(root)
    title = STRINGS[lang][kind + "_title"]
    win.title(htk.prepare_title(title))
    win.geometry("760x420+80+80")
    rtl = is_rtl()
    side, other = ("right", "left") if rtl else ("left", "right")
    justify = "right" if rtl else "left"

    tk.Label(win, text=T(kind + "_prompt"), anchor="e" if rtl else "w").pack(fill="x", padx=10, pady=(10, 2))
    row = tk.Frame(win)
    row.pack(fill="x", padx=10)
    q = tk.Entry(row, width=40, justify=justify)
    q.pack(side=side, fill="x", expand=True)
    info = tk.StringVar(value="")
    lst = tk.Listbox(win, height=12, justify=justify)
    results = []

    def do_search(event=None):
        lst.delete(0, tk.END)
        results.clear()
        if kind == "y" and pdata._chry is None:
            info.set(T("loading_y"))
            win.update()
        try:
            found = search_reference(kind, q.get())
        except Exception as e:
            found = []
            info.set(str(e))
            return
        results.extend(found)
        for label, pos, a2 in found:
            lst.insert(tk.END, htk.prepare(label))
        info.set(T("found_n", n=len(found)) if found else T("not_found"))
        if len(found) == 1:
            lst.selection_set(0)

    def do_use(event=None):
        sel = lst.curselection()
        if not sel:
            messagebox.showinfo(T(kind + "_title", native=True), T("choose_line", native=True), parent=win)
            return
        label, pos, allele2 = results[sel[0]]
        window_text, base, n_count = (pdata.y_window if kind == "y" else pdata.mt_window)(pos)
        fill_from_reference(window_text, allele2)
        if n_count:
            messagebox.showwarning(T(kind + "_title", native=True), T("has_n", native=True, n=n_count), parent=win)
        set_status_text(T("filled"))
        win.destroy()

    tk.Button(row, text=T("search"), command=do_search).pack(side=other, padx=5)
    q.bind("<Return>", do_search)
    lst.pack(fill="both", expand=True, padx=10, pady=5)
    lst.bind("<Double-1>", do_use)
    tk.Label(win, textvariable=info, fg="gray30", anchor="e" if rtl else "w").pack(fill="x", padx=10)
    bar = tk.Frame(win)
    bar.pack(fill="x", pady=6)
    tk.Button(bar, text=T("use"), bg="lightblue", command=do_use).pack(side=side, padx=10)
    tk.Button(bar, text=T("close"), command=win.destroy).pack(side=other, padx=10)
    q.focus_set()


def set_status_text(text):
    status_var.set(text)


def build_menu():
    """The menu bar (rebuilt when the language changes). Menus are drawn by Windows itself, and by Tk on Linux."""
    bar = tk.Menu(root)
    m = tk.Menu(bar, tearoff=0)
    m.add_command(label=htk.prepare_dialog(STRINGS[lang]["menu_y"]), command=lambda: open_reference("y"))
    m.add_command(label=htk.prepare_dialog(STRINGS[lang]["menu_mt"]), command=lambda: open_reference("mt"))
    bar.add_cascade(label=htk.prepare_dialog(STRINGS[lang]["menu_ref"]), menu=m)
    root.config(menu=bar)

GENERAL_KEYS = GROUPS[0][3]


def apply_lock():
    """Advanced parameters: read-only and greyed out, unless the user allowed changing them."""
    state = "normal" if advanced_unlocked else "disabled"
    for key, e in entries.items():
        if key not in GENERAL_KEYS:
            e.configure(state=state)
    for lbl in advanced_labels:
        lbl.configure(fg="black" if advanced_unlocked else "gray45")


def on_unlock_toggle():
    """The checkbox: ask before unlocking; locking again needs no question."""
    global advanced_unlocked
    if unlock_var.get():
        if not messagebox.askyesno(T("unlock_title", native=True), T("unlock_warn", native=True),
                                   icon="warning", default="no"):
            unlock_var.set(False)
            return
        advanced_unlocked = True
    else:
        advanced_unlocked = False
    apply_lock()


def build_ui(values=None, seq_text="", out_text="", blast_num="1"):
    """Build the whole window in the current language. Called again when the language changes."""
    global container, text_seq, output, btn_run, e_blast_output, status_var

    rtl = is_rtl()
    side = "right" if rtl else "left"          # where things start
    other = "left" if rtl else "right"
    anchor = "e" if rtl else "w"
    frame_anchor = "ne" if rtl else "nw"
    justify = "right" if rtl else "left"

    title = STRINGS[lang]["title"] + f"  [v{APP_VERSION}]"
    root.title(htk.prepare_title(title))
    build_menu()
    if container is not None:
        container.destroy()
    container = tk.Frame(root)
    container.pack(fill="both", expand=True)

    # ---- DNA input ----
    dna_frame = tk.LabelFrame(container, text=T("dna_frame"), labelanchor=frame_anchor, padx=5, pady=5)
    dna_frame.pack(fill="x", padx=5, pady=5)
    text_seq = scrolledtext.ScrolledText(dna_frame, height=5)
    text_seq.pack(fill="x")
    if seq_text:
        text_seq.insert("1.0", seq_text)

    # ---- parameters ----
    params_frame = tk.LabelFrame(container, text=T("params_frame"), labelanchor=frame_anchor, padx=5, pady=5)
    params_frame.pack(fill="x", padx=5, pady=5)

    entries.clear()
    advanced_labels.clear()
    unlock_var.set(advanced_unlocked)
    tk.Checkbutton(params_frame, text=T("unlock"), variable=unlock_var, command=on_unlock_toggle,
                   fg="darkred").grid(row=0, column=0, columnspan=3, sticky="e" if rtl else "w", padx=5)
    for title_key, row, col, keys in GROUPS:
        if rtl:
            col = 2 - col                       # mirror the columns
        frame = tk.LabelFrame(params_frame, text=T(title_key), labelanchor=frame_anchor)
        frame.grid(row=row + 1, column=col, sticky="nsew", padx=5, pady=5)
        for key in keys:
            f = tk.Frame(frame)
            f.pack(fill="x", pady=2)
            lbl = tk.Label(f, text=T(key), width=26, anchor=anchor, justify=justify)
            lbl.pack(side=side)
            e = tk.Entry(f, width=10, justify=justify)
            e.insert(0, (values or DEFAULTS).get(key, DEFAULTS[key]))
            e.pack(side=other)
            entries[key] = e
            if title_key != "general":
                advanced_labels.append(lbl)
    apply_lock()

    for i in range(3):
        params_frame.columnconfigure(i, weight=1)
    for i in range(1, 3):
        params_frame.rowconfigure(i, weight=1)

    # ---- buttons ----
    btn_frame = tk.Frame(container)
    btn_frame.pack(fill="x", pady=5)

    btn_run = tk.Button(btn_frame, text=T("find"), command=run_primer, bg="lightblue")
    btn_run.pack(side=side, padx=10)
    tk.Button(btn_frame, text=T("save"), command=save_to_txt, bg="lightgreen").pack(side=side, padx=10)
    tk.Button(btn_frame, text=T("site"), command=lambda: open_url("https://primer1.soton.ac.uk/primer1.html"),
              bg="mistyrose").pack(side=side, padx=10)
    tk.Button(btn_frame, text=T("help"), command=show_help,
              bg="mistyrose").pack(side=side, padx=10)
    tk.Button(btn_frame, text=T("lang_button"), command=toggle_language, bg="white").pack(side=other, padx=10)

    status_var = tk.StringVar(value=T(status_key))
    tk.Label(btn_frame, textvariable=status_var, fg="gray30").pack(side=side, padx=10)

    # ---- whole-genome check ----
    blast_frame = tk.LabelFrame(container, text=T("blast_frame"), labelanchor=frame_anchor, padx=5, pady=5)
    blast_frame.pack(fill="x", padx=5, pady=2)
    tk.Label(blast_frame, text=T("blast_num")).pack(side=side)
    e_blast_output = tk.Entry(blast_frame, width=5, justify=justify)
    e_blast_output.insert(0, blast_num)
    e_blast_output.pack(side=side, padx=5)
    tk.Button(blast_frame, text=T("outer"), bg="lightyellow",
              command=lambda: open_primer_blast("outer")).pack(side=side, padx=10)
    tk.Button(blast_frame, text=T("positive"), bg="lightyellow",
              command=lambda: open_primer_blast("positive")).pack(side=side, padx=10)
    tk.Label(blast_frame, fg="gray30", text=T("blast_info")).pack(side=side, padx=10)

    # ---- output (the Primer1 results stay in English, left to right) ----
    out_frame = tk.LabelFrame(container, text=T("output"), labelanchor=frame_anchor, padx=5, pady=5)
    out_frame.pack(fill="both", expand=True, padx=5, pady=5)
    output = scrolledtext.ScrolledText(out_frame)
    output.pack(fill="both", expand=True)
    if out_text:
        output.insert("1.0", out_text)


def toggle_language():
    """Switch English <-> Hebrew and rebuild the window, keeping everything the user typed."""
    global lang
    values = {k: e.get() for k, e in entries.items()}
    seq_text = text_seq.get("1.0", "end-1c")
    out_text = output.get("1.0", "end-1c")
    blast_num = e_blast_output.get()
    lang = "en" if lang == "he" else "he"
    save_lang(lang)
    build_ui(values, seq_text, out_text, blast_num)


build_ui()
root.mainloop()
