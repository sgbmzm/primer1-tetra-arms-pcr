import tkinter as tk
from tkinter import messagebox, scrolledtext, filedialog
import datetime
import threading
import queue
import re

import webbrowser

# Local (offline) Primer1 engine - a Python port of the original Java program
from primer1_engine import run_primer1_string
from primer_blast_link import parse_outputs, primer_pairs, pair_url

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

    messagebox.showinfo("Saved", "File saved successfully")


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
        e_snp_pos.delete(0, tk.END)
        e_snp_pos.insert(0, str(pos))
        e_allele1.delete(0, tk.END)
        e_allele1.insert(0, allele)
    return seq.replace("[", "").replace("]", "")


# ================= RUN (offline, in background) =================
result_queue = queue.Queue()


def run_primer():
    seq = apply_bracket_marking(text_seq.get("1.0", tk.END))

    if not seq:
        messagebox.showerror("Error", "Please enter DNA sequence")
        return

    params = [
        seq,
        e_snp_pos.get(),
        e_allele1.get(),
        e_allele2.get(),
        e_opt_size.get(),
        e_max_size.get(),
        e_min_size.get(),
        e_opt_product.get(),
        e_max_product.get(),
        e_min_product.get(),
        e_max_ratio.get(),
        e_min_ratio.get(),
        e_opt_tm.get(),
        e_max_tm.get(),
        e_min_tm.get(),
        e_max_gc.get(),
        e_min_gc.get(),
        e_max_compl.get(),
        e_max_3compl.get(),
        e_salt.get(),
        e_primer_conc.get(),
        e_outputs.get()
    ]

    inputs = " ".join(p.strip() for p in params)

    # run in a background thread so the window does not freeze
    btn_run.config(state="disabled")
    status_var.set("Running... (usually less than a second)")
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
        status_var.set("Done (offline)")
    else:
        msg = "The run did not finish normally."
        if errors:
            msg += "\n" + "\n".join(errors)
        else:
            msg += "\nThe original Primer1 program also stops on this input."
        msg += "\nTry changing the parameters (e.g. product size or primer length)."
        status_var.set("Stopped - see message")
        messagebox.showwarning("Primer1", msg)


# ================= UI =================
root = tk.Tk()
root.title("Primer1 GUI - Primer design for: Tetra Arms PCR (Offline. Based on Primer1: https://primer1.soton.ac.uk/primer1.html)")
root.geometry("1000x900+20+20")


# ================= DNA INPUT =================
dna_frame = tk.LabelFrame(root, text="Enter DNA sequence (up to 1,000 bases. Mark the SNP like ACG[T]GCA to fill SNP position and Allele 1 automatically)", padx=5, pady=5)
dna_frame.pack(fill="x", padx=5, pady=5)

text_seq = scrolledtext.ScrolledText(dna_frame, height=5)
text_seq.pack(fill="x")


# ================= PARAMETERS =================
params_frame = tk.LabelFrame(root, text="PCR Parameters", padx=5, pady=5)
params_frame.pack(fill="x", padx=5, pady=5)


# ---- Sub Frames ----
general_frame = tk.LabelFrame(params_frame, text="General (change values)")
general_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

size_frame = tk.LabelFrame(params_frame, text="Primer length")
size_frame.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)

product_frame = tk.LabelFrame(params_frame, text="Inner Products lengthes")
product_frame.grid(row=0, column=2, sticky="nsew", padx=5, pady=5)

tm_frame = tk.LabelFrame(params_frame, text="Tm / GC")
tm_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

complex_frame = tk.LabelFrame(params_frame, text="Chance for complementarity and dimer")
complex_frame.grid(row=1, column=1, sticky="nsew", padx=5, pady=5)

chem_frame = tk.LabelFrame(params_frame, text="Chemistry")
chem_frame.grid(row=1, column=2, sticky="nsew", padx=5, pady=5)


def add(parent, label, default):
    f = tk.Frame(parent)
    f.pack(fill="x", pady=2)

    tk.Label(f, text=label, width=22, anchor="w").pack(side="left")
    e = tk.Entry(f, width=10)
    e.insert(0, default)
    e.pack(side="right")
    return e


# ================= GENERAL =================
e_snp_pos = add(general_frame, "SNP position (in sequence)", "501")
e_allele1 = add(general_frame, "Allele 1 (As in sequence)", "X")
e_allele2 = add(general_frame, "Allele 2 (Derived allele)", "Y")
e_outputs = add(general_frame, "Num. of Outputs requested", "10")

# ================= SIZE =================
e_opt_size = add(size_frame, "Opt primer length", "28")
e_max_size = add(size_frame, "Max length", "30")
e_min_size = add(size_frame, "Min length", "26")

# ================= PRODUCT =================
e_opt_product = add(product_frame, "Opt length", "200")
e_max_product = add(product_frame, "Max length", "300")
e_min_product = add(product_frame, "Min length", "100")
e_max_ratio = add(product_frame, "Max 2 amplicons diff (was 1.5)", "2")
e_min_ratio = add(product_frame, "Min 2 amplicons diff (was 1.1)", "1.5")

# ================= TM / GC =================
e_opt_tm = add(tm_frame, "Opt Tm", "65")
e_max_tm = add(tm_frame, "Max Tm", "80")
e_min_tm = add(tm_frame, "Min Tm", "50")
e_max_gc = add(tm_frame, "Max GC", "80")
e_min_gc = add(tm_frame, "Min GC", "20")

# ================= COMPLEXITY =================
e_max_compl = add(complex_frame, "Max complementarity", "8")
e_max_3compl = add(complex_frame, "3' complementarity (Dimer)", "3")

# ================= CHEMISTRY =================
e_salt = add(chem_frame, "Salt concentration (mM)", "50")
e_primer_conc = add(chem_frame, "primer concentration (nM)", "50")



# make grid expand nicely
for i in range(3):
    params_frame.columnconfigure(i, weight=1)
for i in range(2):
    params_frame.rowconfigure(i, weight=1)


# ================= BUTTONS =================
btn_frame = tk.Frame(root)
btn_frame.pack(fill="x", pady=5)

btn_run = tk.Button(btn_frame, text="Find Primers", command=run_primer, bg="lightblue")
btn_run.pack(side="left", padx=10)
tk.Button(btn_frame, text="Save Output to TXT", command=save_to_txt, bg="lightgreen").pack(side="left", padx=10)
tk.Button(btn_frame, text="Open Primer1 Website", command=lambda: open_url("https://primer1.soton.ac.uk/primer1.html"), bg="mistyrose").pack(side="left", padx=10)
tk.Button(btn_frame, text="Open Help Page", command=lambda: open_url("https://primer1.soton.ac.uk/primer1help.html"), bg="mistyrose").pack(side="left", padx=10)

status_var = tk.StringVar(value="Ready (offline - no network needed)")
tk.Label(btn_frame, textvariable=status_var, fg="gray30").pack(side="left", padx=10)


# ================= WHOLE-GENOME CHECK (Primer-BLAST) =================
def open_primer_blast(kind):
    designs = parse_outputs(output.get("1.0", tk.END))
    if not designs:
        messagebox.showerror("Primer-BLAST", "No primer outputs yet. Press 'Find Primers' first.")
        return
    try:
        num = int(e_blast_output.get())
    except ValueError:
        messagebox.showerror("Primer-BLAST", "Output number must be a number")
        return
    design = next((d for d in designs if d["number"] == num), None)
    if design is None:
        messagebox.showerror("Primer-BLAST", f"OUTPUT {num} not found (there are {len(designs)} outputs)")
        return

    pairs = dict((k, (left, right)) for k, left, right in primer_pairs(design, e_allele2.get()))
    if kind not in pairs:
        messagebox.showerror(
            "Primer-BLAST",
            "Allele 2 (derived) does not match the inner primers of this output, "
            "so the positive pair is not known.")
        return
    left, right = pairs[kind]
    open_url(pair_url(kind, left, right))


blast_frame = tk.LabelFrame(
    root,
    text="Check in the whole genome - NCBI Primer-BLAST (opens in the browser with everything filled in; press 'Get Primers' there)",
    padx=5, pady=5)
blast_frame.pack(fill="x", padx=5, pady=2)

tk.Label(blast_frame, text="OUTPUT number:").pack(side="left")
e_blast_output = tk.Entry(blast_frame, width=5)
e_blast_output.insert(0, "1")
e_blast_output.pack(side="left", padx=5)
tk.Button(blast_frame, text="Outer pair", bg="lightyellow",
          command=lambda: open_primer_blast("outer")).pack(side="left", padx=10)
tk.Button(blast_frame, text="Positive pair (derived allele = Allele 2)", bg="lightyellow",
          command=lambda: open_primer_blast("positive")).pack(side="left", padx=10)
tk.Label(blast_frame, fg="gray30",
         text="Human, RefSeq representative genomes, 2 mismatches, max product 2000").pack(side="left", padx=10)

# ================= OUTPUT =================
out_frame = tk.LabelFrame(root, text="Output", padx=5, pady=5)
out_frame.pack(fill="both", expand=True, padx=5, pady=5)

output = scrolledtext.ScrolledText(out_frame)
output.pack(fill="both", expand=True)


root.mainloop()


