import os
import tkinter as tk
from tkinter import scrolledtext, filedialog
import datetime
import json
import threading
import queue
import re

import webbrowser

# Local (offline) Primer1 engine - a Python port of the original Java program
from primer1_engine import run_primer1_string
from primer_blast_link import parse_outputs, primer_pairs, pair_url
import tk_hebrew_fix as htk     # עברית תקינה בווינדוס ובלינוקס: pip install tk-hebrew-fix (https://github.com/sgbmzm/tk_hebrew_fix)
# גופנים: רק גופני ברירת המחדל של Tk (בווינדוס Segoe UI), לא Courier ולא David - בהם שורה עברית מעורבת קופצת.
from app_version import APP_VERSION
from primer1_help import HELP
import primer1_plus_data as pdata      # Primer1 Plus: ready sequences from chromosome Y and mitochondria
import primer1_plus_check as pchk      # Primer1 Plus: nearby mutations, partial local BLAST (Y and X)
import primer1_plus_report as preport
import primer1_plus_tm as ptm          # Tm of the primers in a real reaction (in addition to the Primer1 numbers)
import tkinter.font as tkfont


# ================= LANGUAGE (English / Hebrew) =================
# Hebrew is shown correctly (right-to-left) by tk_hebrew_fix, with the regular Python (Tk 8.6) on Windows and Linux.
# (the file keeps its old name, from when the program was called primer1_GUI, so saved choices are kept)
SETTINGS_FILE = os.path.join(os.path.expanduser("~"), ".primer1_gui_settings.json")

STRINGS = {
    "en": {
        "title": "Primer1 Tetra-ARMS PCR - primers, also for Y-DNA and mtDNA (offline, based on Primer1: https://primer1.soton.ac.uk/primer1.html)",
        "ref_label": "Ready sequence:",
        "btn_y": "Chromosome Y - by position or SNP name",
        "btn_mt": "Mitochondria (MT) - by position, mutation or branch",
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
        "clear_seq": "Clear the sequence",
        "ready_from": "Ready sequence from {kind} (below). It cannot be edited; to use another sequence, choose again or clear.",
        "kind_y": "chromosome Y (hg38)",
        "kind_mt": "the mitochondria (rCRS)",
        "by_brackets": "SNP position and Allele 1 are taken from the [ ] in the sequence.",
        "bad_allele2": "Allele 2 must be one base: A, C, G or T, different from Allele 1.",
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
        "help_title": "Primer1 Tetra-ARMS PCR - Help",
        "unlock": "Show and allow changing the advanced parameters (not recommended unless you know of a specific reason)",
        "unlock_note": "The default values suit most cases.",
        "help_site": "Official help page (website)",
        "close": "Close",
        "ready": "Ready (offline - no network needed)",
        "running": "Running... (usually less than a second)",
        "btn_near": "Nearby mutations",
        "btn_tm": "Reaction settings (for 'real ~')",
        "results_cleared": "The sequence changed: the old results were removed.",
        "btn_local": "Partial local check: chromosome Y and X only",
        "local_running": "Searching chromosome Y and X (a few seconds)...",
        "checks_frame": "Checks of an OUTPUT (enter its number)",
        "done": "Done (offline)",
        "stopped": "Stopped - see message",
        "blast_frame": "Whole genome, Primer-BLAST (in the browser; press 'Get Primers'):",
        "blast_num": "OUTPUT number:",
        "outer": "Outer pair",
        "positive": "Positive pair (derived allele = Allele 2)",
        "ancestral": "Ancestral pair (Allele 1)",
        "blast_info": "Human, 2 mismatches, up to 2000",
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
        "no_positive": "Allele 2 (derived) does not match the inner primers of this output, so the positive and ancestral pairs are not known.",
    },
    "he": {
        "title": "Primer1 Tetra-ARMS PCR - תכנון פריימרים, גם לכרומוזום Y ולדנ\"א מיטוכונדרי (בלי רשת, מבוסס על Primer1: https://primer1.soton.ac.uk/primer1.html)",
        "ref_label": "רצף מוכן:",
        "btn_y": "כרומוזום Y - לפי מיקום או שם SNP",
        "btn_mt": "מיטוכונדריה (MT) - לפי מיקום, מוטציה או ענף",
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
        "clear_seq": "נקה את הרצף",
        "ready_from": "רצף מוכן מ{kind} (למטה). אי אפשר לערוך אותו; לרצף אחר בוחרים שוב או מנקים.",
        "kind_y": "כרומוזום Y (hg38)",
        "kind_mt": "המיטוכונדריה (rCRS)",
        "by_brackets": "מיקום ה-SNP ואלל 1 נלקחים מה-[ ] שברצף.",
        "bad_allele2": "אלל 2 צריך להיות בסיס אחד: A, C, G או T, שונה מאלל 1.",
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
        "help_title": "Primer1 Tetra-ARMS PCR - עזרה",
        "unlock": "הצג ואפשר שינוי של הפרמטרים המתקדמים (לא מומלץ אם אין סיבה מיוחדת שאתה מכיר)",
        "unlock_note": "ערכי ברירת המחדל מתאימים לרוב המקרים.",
        "help_site": "דף העזרה הרשמי (באתר, באנגלית)",
        "close": "סגור",
        "ready": "מוכן (בלי רשת)",
        "running": "מחשב... (בדרך כלל פחות משנייה)",
        "btn_near": "מוטציות קרובות",
        "btn_tm": "הגדרות התגובה (בשביל real ~)",
        "results_cleared": "הרצף השתנה: התוצאות הישנות נמחקו.",
        "btn_local": "בדיקה מקומית חלקית: כרומוזום Y ו-X בלבד",
        "local_running": "מחפש בכרומוזום Y ו-X (כמה שניות)...",
        "checks_frame": "בדיקות של פלט (מזינים את מספרו)",
        "done": "הסתיים (בלי רשת)",
        "stopped": "נעצר - ראה הודעה",
        "blast_frame": "בכל הגנום, Primer-BLAST (בדפדפן; שם לוחצים Get Primers):",
        "blast_num": "מספר OUTPUT:",
        "outer": "זוג חיצוני",
        "positive": "זוג חיובי (האלל הנגזר = אלל 2)",
        "ancestral": "זוג קדום (אלל 1)",
        "blast_info": "אדם, ‏2 אי-התאמות, עד 2000",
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
        "no_positive": "אלל 2 (הנגזר) לא מתאים לפריימרים הפנימיים של התוצאה הזו, ולכן הזוג החיובי והזוג הקדום לא ידועים.",
    },
}


def load_lang():
    try:
        with open(SETTINGS_FILE, encoding="utf-8") as f:
            lang = json.load(f).get("lang", "en")
            return lang if lang in STRINGS else "en"
    except Exception:
        return "en"


def load_settings():
    try:
        with open(SETTINGS_FILE, encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save_settings(**changes):
    """Update some keys in the settings file and keep the others."""
    data = load_settings()
    data.update(changes)
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f)
    except Exception:
        pass


def save_lang(lang):
    save_settings(lang=lang)


lang = load_lang()


def T(key, native=False, **kw):
    """Text in the current language. Hebrew is prepared for right-to-left display by tk_hebrew_fix:
    native=True for message boxes: the original text, since htk.showinfo/askyesno/... prepare it themselves."""
    text = STRINGS[lang].get(key, STRINGS["en"][key])
    if kw:
        text = text.format(**kw)
    # also in English: some texts have Hebrew (the language button). Text without Hebrew is not changed.
    return text if native else htk.prepare(text)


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

    htk.showinfo(T(native=True, key="saved_title"), T(native=True, key="saved"))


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
        set_entry("snp_pos", str(pos))
        set_entry("allele1", m.group(1).upper())
    return seq.replace("[", "").replace("]", "")


def set_entry(key, value):
    """Write into an entry, also when it is read-only."""
    e = entries[key]
    state = e.cget("state")
    e.configure(state="normal")
    e.delete(0, tk.END)
    e.insert(0, value)
    e.configure(state=state)


def has_brackets(raw):
    seq = clean(raw)
    return bool(re.search(r"\[([A-Za-z])\]", seq)) and seq.count("[") == 1 and seq.count("]") == 1


def update_seq_state(_event=None):
    """The sequence box and the general fields follow the sequence:
    a ready sequence cannot be edited and its alleles are locked; with [X] in the sequence, the SNP position
    and Allele 1 come from it and are locked."""
    raw = text_seq.get("1.0", tk.END)
    clear_results_if_changed()
    brackets = has_brackets(raw)
    if brackets:
        apply_bracket_marking(raw)
    entries["snp_pos"].configure(state="readonly" if brackets else "normal")
    entries["allele1"].configure(state="readonly" if brackets else "normal")
    entries["allele2"].configure(state="readonly" if ready_ref else "normal")
    text_seq.configure(state="disabled" if ready_ref else "normal", bg="#eeeeee" if ready_ref else "white")
    if ready_ref:
        label = ready_ref["label"]
        seq_info.set(T("ready_from", kind=STRINGS[lang]["kind_" + ready_ref["kind"]]))
        seq_ref.set(htk.prepare(label if len(label) <= 110 else label[:107] + "..."))
    else:
        seq_info.set(T("by_brackets") if brackets else "")
        seq_ref.set("")
    # the line above the box only when there is something to say
    if seq_info.get():
        if not seq_info_label.winfo_ismapped():
            seq_info_label.pack(fill="x", before=text_seq)
    else:
        seq_info_label.pack_forget()


def clear_sequence():
    """The "clear" button: an empty, editable box, and the general fields as at the start."""
    global ready_ref, branch_hint
    ready_ref = None
    branch_hint = None
    text_seq.configure(state="normal")
    text_seq.delete("1.0", tk.END)
    for key in ("snp_pos", "allele1", "allele2"):
        entries[key].configure(state="normal")
        set_entry(key, DEFAULTS[key])
    update_seq_state()


# ================= RUN (offline, in background) =================
result_queue = queue.Queue()
branch_hint = None        # (mitochondrial branch the user chose, the sequence text it was chosen for)
ready_ref = None          # the ready sequence in the box: {"kind": "y"/"mt", "label": ...}, or None
last_check = {}           # the sequence and the nearby-mutation results of the last run
last_run = {}             # SNP position and alleles of the last run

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
        htk.showerror(T(native=True, key="err"), T(native=True, key="no_seq"))
        return
    a1, a2 = entries["allele1"].get().strip().upper(), entries["allele2"].get().strip().upper()
    if a2 not in ("A", "C", "G", "T") or a2 == a1:
        htk.showerror(T(native=True, key="err"), T(native=True, key="bad_allele2"))
        return

    params = [seq] + [entries[k].get() for k in PARAM_ORDER]
    inputs = " ".join(p.strip() for p in params)

    # run in a background thread so the window does not freeze
    btn_run.config(state="disabled")
    set_status("running")
    output.delete("1.0", tk.END)

    snp_index = int(entries["snp_pos"].get() or 0) if entries["snp_pos"].get().strip().isdigit() else 0
    hint = branch_hint[0] if branch_hint and branch_hint[1] == text_seq.get("1.0", tk.END) else None
    global last_run
    last_run = {"snp_index": snp_index, "allele1": a1, "allele2": a2}
    a1, a2 = entries["allele1"].get().strip().upper(), entries["allele2"].get().strip().upper()

    def worker():
        try:
            text, ok, errors = run_primer1_string(inputs, timeout=120.0, return_status=True)
        except Exception as e:
            text, ok, errors = "", False, [str(e)]
        nearby = {}
        try:
            designs = parse_outputs(text)
            loc = pchk.locate(seq) if designs else None
            for d in designs:
                nearby[d["number"]] = pchk.nearby_mutations(seq, d, snp_index, a1, a2, loc, hint)
        except Exception:
            nearby = {}
        result_queue.put((text, ok, errors, seq, nearby))

    threading.Thread(target=worker, daemon=True).start()
    root.after(100, check_result)


def check_result():
    try:
        text, ok, errors, seq, nearby = result_queue.get_nowait()
    except queue.Empty:
        root.after(100, check_result)
        return

    btn_run.config(state="normal")
    global last_check
    last_check = {"seq": seq, "nearby": nearby, "run": last_run, "raw_text": text,
                  "seq_text": text_seq.get("1.0", tk.END)}
    show_results()
    if ok:
        set_status("done")
        summary = preport.summary_text(lang, nearby)
        if summary:
            htk.showwarning(STRINGS[lang]["btn_near"], summary)
    else:
        msg = STRINGS[lang]["not_finished"]
        if errors:
            msg += "\n" + "\n".join(errors)
        else:
            msg += "\n" + STRINGS[lang]["orig_stops"]
        msg += "\n" + STRINGS[lang]["try_change"]
        set_status("stopped")
        htk.showwarning("Primer1", msg)


def show_results():
    """The Primer1 results, with the estimate for a real reaction added beside each Tm ("| real ~")."""
    text = last_check.get("raw_text", "")
    run = last_check.get("run", {})
    try:
        designs = parse_outputs(text)
        if designs:
            text = ptm.annotate(text, last_check.get("seq", ""), designs, run.get("snp_index", 0),
                                run.get("allele1", ""), run.get("allele2", ""), tm_settings())
    except Exception:
        pass
    output.delete("1.0", tk.END)
    output.insert(tk.END, text)


def clear_results_if_changed():
    """The results belong to the sequence they were computed for: when the sequence changes, they are removed."""
    global last_check
    if last_check and last_check.get("seq_text") != text_seq.get("1.0", tk.END):
        last_check = {}
        try:
            output.delete("1.0", tk.END)
            set_status_text(T("results_cleared"))
        except (NameError, tk.TclError):
            pass


# ================= WHOLE-GENOME CHECK (Primer-BLAST) =================
def open_primer_blast(kind):
    designs = parse_outputs(output.get("1.0", tk.END))
    if not designs:
        htk.showerror("Primer-BLAST", T(native=True, key="no_outputs"))
        return
    try:
        num = int(e_blast_output.get())
    except ValueError:
        htk.showerror("Primer-BLAST", T(native=True, key="num_not_number"))
        return
    design = next((d for d in designs if d["number"] == num), None)
    if design is None:
        htk.showerror("Primer-BLAST", T(native=True, key="num_not_found", num=num, count=len(designs)))
        return

    pairs = dict((k, (left, right)) for k, left, right in primer_pairs(design, entries["allele2"].get()))
    if kind not in pairs:
        htk.showerror("Primer-BLAST", T(native=True, key="no_positive"))
        return
    left, right = pairs[kind]
    open_url(pair_url(kind, left, right))



# ================= CHECKS OF AN OUTPUT =================
def chosen_design():
    """The design whose number is in the OUTPUT number box, or None (after a message)."""
    designs = parse_outputs(output.get("1.0", tk.END))
    if not designs:
        htk.showerror("Primer1", T(native=True, key="no_outputs"))
        return None
    try:
        num = int(e_blast_output.get())
    except ValueError:
        htk.showerror("Primer1", T(native=True, key="num_not_number"))
        return None
    design = next((d for d in designs if d["number"] == num), None)
    if design is None:
        htk.showerror("Primer1", T(native=True, key="num_not_found", num=num, count=len(designs)))
    return design


def show_nearby():
    design = chosen_design()
    if design is None:
        return
    n = design["number"]
    res = last_check.get("nearby", {}).get(n)
    if res is None:
        res = (None, None, None, [])
    show_text_window(preport.S[lang]["near_title"].format(n=n),
                     preport.nearby_text(lang, n, design, res, len(last_check.get("seq", ""))))


def tm_settings():
    st = dict(ptm.DEFAULTS)
    st.update({k: v for k, v in load_settings().get("tm", {}).items() if k in ptm.DEFAULTS})
    return st


def edit_tm_settings():
    """A small window: MgCl2, dNTPs and primer concentrations; saved only in the settings file on this computer."""
    rtl = is_rtl()
    s = preport.S[lang]
    win = tk.Toplevel(root)
    win.title(htk.prepare_title(s["tm_set_title"]))
    win.transient(root)
    tk.Label(win, text=htk.prepare(s["tm_set_info"]), fg="gray30", justify="right" if rtl else "left").pack(padx=10, pady=(8, 2))
    st = tm_settings()
    fields = {}
    for key, label in (("mg", "tm_set_mg"), ("dntp", "tm_set_dntp"), ("outer_uM", "tm_set_outer"), ("inner_uM", "tm_set_inner")):
        row = tk.Frame(win)
        row.pack(fill="x", padx=10, pady=3)
        tk.Label(row, text=htk.prepare(s[label])).pack(side="right" if rtl else "left")
        e = tk.Entry(row, width=8, justify="center")
        e.insert(0, str(st[key]))
        e.pack(side="left" if rtl else "right", padx=5)
        fields[key] = e

    def save():
        try:
            values = {k: float(e.get()) for k, e in fields.items()}
        except ValueError:
            htk.showerror(s["tm_set_title"], s["tm_set_bad"], parent=win)
            return
        save_settings(tm=values)
        win.destroy()
        if last_check.get("raw_text"):
            show_results()

    def reset():
        for k, e in fields.items():
            e.delete(0, tk.END)
            e.insert(0, str(ptm.DEFAULTS[k]))

    bar = tk.Frame(win)
    bar.pack(pady=8)
    tk.Button(bar, text=htk.prepare(s["tm_set_ok"]), command=save, bg="lightgreen").pack(side="left", padx=5)
    tk.Button(bar, text=htk.prepare(s["tm_set_reset"]), command=reset).pack(side="left", padx=5)


def run_local_blast():
    design = chosen_design()
    if design is None:
        return
    n = design["number"]
    seq = last_check.get("seq", "")
    set_status_text(T("local_running"))

    done = queue.Queue()

    def worker():
        try:
            loc = pchk.locate(seq) if seq else None
            res = pchk.local_blast(design, loc)
            done.put(preport.blast_text(lang, n, design, loc, res))
        except Exception as e:
            done.put(str(e))

    def wait():
        try:
            text = done.get_nowait()
        except queue.Empty:
            root.after(100, wait)
            return
        set_status_text(T("done"))
        show_text_window(preport.S[lang]["lb_title"].format(n=n), text)

    threading.Thread(target=worker, daemon=True).start()
    root.after(100, wait)



# ================= HELP (built in, English / Hebrew) =================
def show_help():
    """A window with the help text (primer1_help.py) in the current language."""
    show_text_window(STRINGS[lang]["help_title"], HELP[lang],
                     (T("help_site"), lambda: open_url("https://primer1.soton.ac.uk/primer1help.html")))


def show_text_window(title, text, extra_button=None, geometry="760x640+60+60"):
    """A window with a text in the current language. Lines that start with "# " are headings."""
    win = tk.Toplevel(root)
    win.title(htk.prepare_title(title))
    win.geometry(geometry)
    rtl = is_rtl()

    bar = tk.Frame(win)
    bar.pack(side="bottom", fill="x", pady=5)
    tk.Button(bar, text=T("close"), command=win.destroy).pack(side="left" if rtl else "right", padx=10)
    if extra_button:
        tk.Button(bar, text=extra_button[0], bg="mistyrose",
                  command=extra_button[1]).pack(side="right" if rtl else "left", padx=10)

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

    lines = text.strip("\n").split("\n")

    def render(width_px):
        """Insert the text, broken to the width of the window (Hebrew: by us, so Tk does not reverse the lines)."""
        t.configure(state="normal")
        t.delete("1.0", "end")
        for line in lines:
            if line.startswith("# "):
                parts, tag = (htk.wrap_lines(line[2:], head_font, width_px) if rtl else [line[2:]]), "h"
            elif rtl:
                parts, tag = htk.wrap_lines(line, body_font, width_px) if line else [""], "p"
            else:
                parts, tag = [line], "p"
            for part in parts:
                htk.text_insert(t, "end", part + "\n", tag) if rtl else t.insert("end", part + "\n", tag)
        t.configure(state="disabled")

    if rtl:
        htk.fix_text_widget(t)
        # the width is known only after the window is shown, and it changes when the window is resized:
        # break the lines again each time (a short wait, so dragging the edge does not redo it many times)
        state = {"width": 0, "job": None}

        def rewrap():
            state["job"] = None
            w = t.winfo_width() - 2 * 8 - 24          # padx on both sides and a small margin
            if w > 100 and abs(w - state["width"]) > 15:
                state["width"] = w
                top = t.yview()[0]
                render(w)
                t.yview_moveto(top)

        def on_configure(_event=None):
            if state["job"]:
                win.after_cancel(state["job"])
            state["job"] = win.after(150, rewrap)

        t.bind("<Configure>", on_configure, add="+")
        render(600)                                   # until the real width is known
    else:
        render(0)
    win.focus_set()

# ================= UI =================
root = tk.Tk()


def set_maximized(on):
    try:
        if on:
            if root.tk.call("tk", "windowingsystem") == "x11":
                root.attributes("-zoomed", True)
            else:
                root.state("zoomed")
        return True
    except tk.TclError:
        return False


def restore_window():
    """The size and place the window had when it was closed (the first time: 1000x900, or less on a small screen)."""
    win = load_settings().get("window", {})
    if win.get("geometry"):
        root.geometry(win["geometry"])
    else:
        w = min(1000, root.winfo_screenwidth() - 40)
        h = min(900, root.winfo_screenheight() - 80)
        root.geometry(f"{w}x{h}+20+20")
    if win.get("zoomed"):
        set_maximized(True)


def on_close():
    try:
        x11 = root.tk.call("tk", "windowingsystem") == "x11"
        zoomed = bool(root.attributes("-zoomed")) if x11 else root.state() == "zoomed"
        win = load_settings().get("window", {})
        if not zoomed:
            win["geometry"] = root.geometry()
        win["zoomed"] = zoomed
        save_settings(window=win)
    except Exception:
        pass
    root.destroy()


restore_window()
root.protocol("WM_DELETE_WINDOW", on_close)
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
advanced_frames = []                 # the frames of the advanced parameters: hidden while they are locked
advanced_unlocked = False            # all parameters except "general" are locked until the user allows changing them
container = None
status_key = "ready"


def set_status(key):
    global status_key
    status_key = key
    status_var.set(T(key))



# ================= READY SEQUENCE: chromosome Y / mitochondria =================
def fill_from_reference(window_text, allele2):
    """Put the 1,000 bases (SNP marked [X]) in the sequence box, instead of what was there;
    SNP position and Allele 1 fill themselves. The box and the alleles are locked (see update_seq_state)."""
    text_seq.configure(state="normal")
    text_seq.delete("1.0", tk.END)
    text_seq.insert("1.0", window_text)
    apply_bracket_marking(window_text)
    set_entry("allele2", allele2)


def search_reference(kind, query):
    """Lines for the result list: (label, pos, allele2, branch hint or None)."""
    q = query.strip()
    items = []
    if kind == "y":
        if q.replace(",", "").isdigit():
            pos = int(q.replace(",", ""))
            found = pdata.y_by_position(pos)
            if not found:
                return [(T("no_snp_here", pos=f"{pos:,}"), pos, "", None)]
        else:
            found = pdata.y_by_name(q)
        for pos, ref, alt, names in found:
            items.append((f"{names}  |  {pos:,}  |  {ref}>{alt}", pos, pdata.y_other_allele(pos, ref, alt), None))
        return items
    # mitochondria
    m = pdata.parse_mutation(q)
    if m:
        pos, frm, to = m
        if not 1 <= pos <= pdata.MT_LENGTH:
            return []
        if to is None:
            return [(T("no_snp_here", pos=pos), pos, "", None)]
        branches = ", ".join(pdata.mt_branches_with(pos, to))
        items.append((f"{(frm or '') + str(pos) + to}  |  {branches}", pos, pdata.mt_other_allele(pos, frm, to), None))
        return items
    node = pdata.mt_tree().get(q.upper())
    if node:
        name, parent, muts = node
        for tok in muts:
            mm = pdata.parse_mutation(tok)
            if mm and mm[2]:
                items.append((f"{name}: {tok}  |  {mm[0]}", mm[0], pdata.mt_other_allele(*mm), name))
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
        for label, pos, a2, hint in found:
            lst.insert(tk.END, htk.prepare(label))
        info.set(T("found_n", n=len(found)) if found else T("not_found"))
        if len(found) == 1:
            lst.selection_set(0)

    def do_use(event=None):
        sel = lst.curselection()
        if not sel:
            htk.showinfo(T(kind + "_title", native=True), T("choose_line", native=True), parent=win)
            return
        global branch_hint
        label, pos, allele2, hint = results[sel[0]]
        window_text, base, n_count = (pdata.y_window if kind == "y" else pdata.mt_window)(pos)
        # the bases where the whole tested group differs from the reference are changed to the group's bases
        try:
            window_text, allele2, changed, br, grp = pchk.adapt_window(window_text, allele2, hint)
        except Exception:
            changed, grp = [], None
        global ready_ref
        ready_ref = {"kind": kind, "label": label}
        fill_from_reference(window_text, allele2)
        branch_hint = (hint, text_seq.get("1.0", tk.END))     # used only while the sequence is not changed
        update_seq_state()
        if n_count:
            htk.showwarning(T(kind + "_title", native=True), T("has_n", native=True, n=n_count), parent=win)
        note = STRINGS[lang]["filled"]
        if changed:
            note += preport.S[lang]["adapted"].format(k=len(changed), g=grp)
        set_status_text(htk.prepare(note))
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



GENERAL_KEYS = GROUPS[0][3]


def apply_lock():
    """Advanced parameters: read-only and greyed out, unless the user allowed changing them."""
    state = "normal" if advanced_unlocked else "disabled"
    for key, e in entries.items():
        if key not in GENERAL_KEYS:
            e.configure(state=state)
    for lbl in advanced_labels:
        lbl.configure(fg="black" if advanced_unlocked else "gray45")
    # locked: only the "general" group is shown, so the results get more room
    for fr in advanced_frames:
        if advanced_unlocked:
            fr.grid()
        else:
            fr.grid_remove()


def on_unlock_toggle():
    """The checkbox: show (and allow changing) the advanced parameters, or hide and lock them again."""
    global advanced_unlocked
    advanced_unlocked = bool(unlock_var.get())
    rebuild()

def build_ui(values=None, seq_text="", out_text="", blast_num="1"):
    """Build the whole window in the current language. Called again when the language changes."""
    global container, text_seq, output, btn_run, e_blast_output, status_var, seq_info, seq_ref, seq_info_label

    rtl = is_rtl()
    side = "right" if rtl else "left"          # where things start
    other = "left" if rtl else "right"
    anchor = "e" if rtl else "w"
    frame_anchor = "ne" if rtl else "nw"
    justify = "right" if rtl else "left"

    title = STRINGS[lang]["title"] + f"  [v{APP_VERSION}]"
    root.title(htk.prepare_title(title))
    if container is not None:
        container.destroy()
    container = tk.Frame(root)
    container.pack(fill="both", expand=True)

    # ---- DNA input ----
    dna_frame = tk.LabelFrame(container, text=T("dna_frame"), labelanchor=frame_anchor, padx=5, pady=5)
    dna_frame.pack(fill="x", padx=5, pady=5)
    ref_row = tk.Frame(dna_frame)
    ref_row.pack(fill="x", pady=(0, 4))
    bold_font = tkfont.nametofont("TkDefaultFont").copy()
    bold_font.configure(weight="bold")
    tk.Label(ref_row, text=T("ref_label"), font=bold_font).pack(side=side, padx=5)
    tk.Button(ref_row, text=T("btn_y"), command=lambda: open_reference("y"), bg="#cfe2ff",
              relief="raised", bd=2, padx=8, cursor="hand2").pack(side=side, padx=5)
    tk.Button(ref_row, text=T("btn_mt"), command=lambda: open_reference("mt"), bg="#d1f0d8",
              relief="raised", bd=2, padx=8, cursor="hand2").pack(side=side, padx=5)
    tk.Button(ref_row, text=T("clear_seq"), command=clear_sequence, bg="#fff2cc",
              padx=8, cursor="hand2").pack(side=side, padx=(15, 5))
    seq_ref = tk.StringVar()      # which ready sequence: names | position | alleles (left to right, at the other end of the row)
    tk.Label(ref_row, textvariable=seq_ref, fg="navy", font=bold_font).pack(side=other, padx=5)
    seq_info = tk.StringVar()
    seq_info_label = tk.Label(dna_frame, textvariable=seq_info, fg="navy", anchor=anchor, justify=justify)
    text_seq = scrolledtext.ScrolledText(dna_frame, height=4)
    text_seq.pack(fill="x")
    if seq_text:
        text_seq.insert("1.0", seq_text)
    for ev in ("<KeyRelease>", "<<Paste>>", "<<Cut>>"):
        text_seq.bind(ev, lambda e: root.after_idle(update_seq_state), add="+")

    # ---- parameters ----
    params_frame = tk.LabelFrame(container, text=T("params_frame"), labelanchor=frame_anchor, padx=5, pady=5)
    params_frame.pack(fill="x", padx=5, pady=5)

    entries.clear()
    advanced_labels.clear()
    advanced_frames.clear()
    unlock_var.set(advanced_unlocked)
    # the box first (at the right in Hebrew), then the explanation; a click on the text also ticks the box.
    # Each text is shorter than 200 bytes: Tk 8.6 on Windows draws longer text in pieces, and Hebrew "jumps".
    unlock_row = tk.Frame(params_frame)
    unlock_row.grid(row=0, column=0, columnspan=3, sticky="e" if rtl else "w", padx=5)
    tk.Checkbutton(unlock_row, variable=unlock_var, command=on_unlock_toggle).pack(side=side)
    for key, color in (("unlock", "darkred"), ("unlock_note", "gray30")):
        lbl = tk.Label(unlock_row, text=T(key), fg=color, cursor="hand2")
        lbl.pack(side=side)
        lbl.bind("<Button-1>", lambda e: (unlock_var.set(not unlock_var.get()), on_unlock_toggle()))
    for title_key, row, col, keys in GROUPS:
        if rtl:
            col = 2 - col                       # mirror the columns
        frame = tk.LabelFrame(params_frame, text=T(title_key), labelanchor=frame_anchor)
        # locked: only "general" is shown, its fields in one row across the window (less height)
        compact = title_key == "general" and not advanced_unlocked
        if compact:
            frame.grid(row=row + 1, column=0, columnspan=3, sticky="nsew", padx=5, pady=2)
        else:
            frame.grid(row=row + 1, column=col, sticky="nsew", padx=5, pady=5)
        if title_key != "general":
            advanced_frames.append(frame)
        for key in keys:
            f = tk.Frame(frame)
            if compact:
                f.pack(side=side, padx=8, pady=2)
                lbl = tk.Label(f, text=T(key), anchor=anchor, justify=justify)
            else:
                f.pack(fill="x", pady=2)
                lbl = tk.Label(f, text=T(key), width=26, anchor=anchor, justify=justify)
            lbl.pack(side=side)
            e = tk.Entry(f, width=6 if compact else 10, justify=justify)
            e.insert(0, (values or DEFAULTS).get(key, DEFAULTS[key]))
            e.pack(side=side if compact else other, padx=(4, 0) if compact else 0)
            entries[key] = e
            if title_key != "general":
                advanced_labels.append(lbl)
    apply_lock()
    update_seq_state()

    for i in range(3):
        params_frame.columnconfigure(i, weight=1)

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
    tk.Button(btn_frame, text=T("btn_tm"), command=edit_tm_settings, bg="#d9f2ff").pack(side=side, padx=10)
    tk.Button(btn_frame, text=T("lang_button"), command=toggle_language, bg="white").pack(side=other, padx=10)

    status_var = tk.StringVar(value=T(status_key))
    tk.Label(btn_frame, textvariable=status_var, fg="gray30").pack(side=side, padx=10)

    # ---- checks of an output: nearby mutations, partial local BLAST ----
    checks_all = tk.LabelFrame(container, text=T("checks_frame"), labelanchor=frame_anchor, padx=5, pady=2)
    checks_all.pack(fill="x", padx=5, pady=2)
    checks_frame = tk.Frame(checks_all)
    checks_frame.pack(fill="x")
    tk.Label(checks_frame, text=T("blast_num")).pack(side=side)
    e_blast_output = tk.Entry(checks_frame, width=5, justify=justify)
    e_blast_output.insert(0, blast_num)
    e_blast_output.pack(side=side, padx=5)
    tk.Button(checks_frame, text=T("btn_near"), bg="#ffe0b3", command=show_nearby).pack(side=side, padx=10)
    tk.Button(checks_frame, text=T("btn_local"), bg="#e6d9ff", command=run_local_blast).pack(side=side, padx=10)

    # ---- whole-genome check (second row of the same frame) ----
    blast_frame = tk.Frame(checks_all)
    blast_frame.pack(fill="x", pady=(3, 0))
    tk.Label(blast_frame, text=T("blast_frame")).pack(side=side, padx=(0, 5))
    tk.Button(blast_frame, text=T("outer"), bg="lightyellow",
              command=lambda: open_primer_blast("outer")).pack(side=side, padx=10)
    tk.Button(blast_frame, text=T("positive"), bg="lightyellow",
              command=lambda: open_primer_blast("positive")).pack(side=side, padx=10)
    tk.Button(blast_frame, text=T("ancestral"), bg="lightyellow",
              command=lambda: open_primer_blast("ancestral")).pack(side=side, padx=10)
    tk.Label(blast_frame, fg="gray30", text=T("blast_info")).pack(side=side, padx=10)

    # ---- output (the Primer1 results stay in English, left to right) ----
    out_frame = tk.LabelFrame(container, text=T("output"), labelanchor=frame_anchor, padx=5, pady=5)
    out_frame.pack(fill="both", expand=True, padx=5, pady=5)
    output = scrolledtext.ScrolledText(out_frame, wrap="word")   # a long line breaks between words, not inside one
    output.pack(fill="both", expand=True)
    if out_text:
        output.insert("1.0", out_text)


def rebuild():
    """Build the window again, keeping everything the user typed."""
    values = {k: e.get() for k, e in entries.items()}
    seq_text = text_seq.get("1.0", "end-1c")
    out_text = output.get("1.0", "end-1c")
    blast_num = e_blast_output.get()
    build_ui(values, seq_text, out_text, blast_num)


def toggle_language():
    """Switch English <-> Hebrew and rebuild the window, keeping everything the user typed."""
    global lang
    lang = "en" if lang == "he" else "he"
    save_lang(lang)
    rebuild()


build_ui()
root.mainloop()
