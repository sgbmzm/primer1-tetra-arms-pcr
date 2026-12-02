# Primer1 Tetra-ARMS PCR

> Includes ready sequences of chromosome Y (GRCh38/hg38) and the mitochondria (rCRS).
> The **Ready sequence** buttons (above the sequence box) fill in the 1,000 bases around a SNP chosen by position or by name (Y), or by position,
> mutation or branch (mitochondria), with Allele 1 and Allele 2. See "Ready sequence" below.

(formerly `primer1_GUI`)

[עברית למטה](#עברית)

This tool designs primers for **Tetra-primer ARMS-PCR**, based on Primer1. It runs **offline**; no network connection is needed.
The interface is in **English or Hebrew** (the button at the side of the window switches; the choice is saved).
The **Help** button opens a built-in help window, in the language of the interface.

## Download

These links always download the newest official version:

| System | File |
|---|---|
| Windows (single file, no installation) | [win_x64_onefile.exe](https://github.com/sgbmzm/primer1-tetra-arms-pcr/releases/latest/download/primer1-tetra-arms-pcr_win_x64_onefile.exe) |
| Windows (installer) | [win_x64_installer.exe](https://github.com/sgbmzm/primer1-tetra-arms-pcr/releases/latest/download/primer1-tetra-arms-pcr_win_x64_installer.exe) |
| Windows (folder, zip) | [win_x64_onedir.zip](https://github.com/sgbmzm/primer1-tetra-arms-pcr/releases/latest/download/primer1-tetra-arms-pcr_win_x64_onedir.zip) |
| Linux x64 (single file) | [linux_x64_onefile](https://github.com/sgbmzm/primer1-tetra-arms-pcr/releases/latest/download/primer1-tetra-arms-pcr_linux_x64_onefile) |
| Linux x64 (folder, zip) | [linux_x64_onedir.zip](https://github.com/sgbmzm/primer1-tetra-arms-pcr/releases/latest/download/primer1-tetra-arms-pcr_linux_x64_onedir.zip) |
| Mac (Apple Silicon) | [mac_arm64_app.zip](https://github.com/sgbmzm/primer1-tetra-arms-pcr/releases/latest/download/primer1-tetra-arms-pcr_mac_arm64_app.zip) |

All versions: [Releases](https://github.com/sgbmzm/primer1-tetra-arms-pcr/releases); what changed in each: [CHANGELOG.md](CHANGELOG.md). Linux: after downloading, run `chmod +x` on the file.

## Which values to change in the main window

| | Field | What to do |
|---|---|---|
| **Must fill in, every time** | DNA sequence | Paste the sequence around the SNP, 5' to 3', up to about 1,000 bases |
| | SNP position | Position of the SNP in the sequence (counting from 1) |
| | Allele 1 | The base at the SNP position, as it is in the sequence |
| | Allele 2 | The other base (the derived allele) |
| **May change if needed** (after unlocking) | Num. of Outputs requested | How many primer sets to show (default 10, at most 1000) |
| | Inner product lengths (opt, max, min) | To fit your gel, or when no results are found |
| | Primer length (opt, max, min) | When no results are found. Keep the maximum at 35 or less |
| | Difference between the 2 inner products (max, min) | Longer product divided by the shorter one. The minimum must stay above 1 so the two products separate on a gel |
| **Leave as is, unless you have a specific reason** | Tm (opt, max, min), GC (max, min) | Limits on each primer; PCR tolerates a range of Tm well |
| | Max complementarity, 3' complementarity (Dimer) | Limits on primers binding to themselves or each other. The 3' value must not be larger than the max complementarity |
| | Salt and primer concentration | Used only to calculate Tm. Change only to match your real reaction |

All the parameters except "General" are **locked and hidden by default** (so the results have more room). To change them, tick
"Show and allow changing the advanced parameters" (not recommended unless you know of a specific reason); untick to lock and hide them again.

**Shortcut:** mark the SNP in the sequence with square brackets, e.g. `...ACG[T]GCA...` (the format yDNA_tool produces).
The SNP position and Allele 1 are then filled in automatically, and only Allele 2 is left.

**No results?** Widen the ranges one step at a time: inner product lengths, then primer length, then lower the minimum
difference between the two products (keep it above 1).

## Ready sequence: chromosome Y and mitochondria

| Button | Enter | Example |
|---|---|---|
| Chromosome Y (hg38) | hg38 position, or SNP name | `20577481`, `M269` |
| Mitochondria (rCRS) | rCRS position, mutation, or branch (lists its mutations) | `8530`, `A8530G`, `T1a1j` |

The program fills in 1,000 bases around the SNP (the SNP at position 501), Allele 1 = the base in the reference, Allele 2 = the other allele.
The GRCh38 chromosome Y comes from a man of haplogroup R1b, so for some SNPs the reference has the derived allele.
The mitochondria is circular: near 1 or 16569 the sequence continues from the other end.

Data, in `data/` (built by `tools/build_data.py`):
- `chrY_GRCh38.seq.gz`: chromosome Y GRCh38 (NC_000024.10), from yDNA_tool.
- `y_snps_hg38.zip`: Y SNP names and hg38 positions (from Msnps_hg38 of y-mt-dna-analyzer, YBrowse), indexed by name and by position.
- `mt_tree.tsv.gz`: the mitochondrial tree (YFull MTree) with the mutations of each branch.
- `rCRS_NC_012920.1.fasta`: the mitochondrial reference rCRS (NC_012920.1), a plain FASTA file.

## Checks after the results

- **Adapted ready sequence.** The references come from one person (GRCh38 chromosome Y: haplogroup R1b-U152>L2>Z258>L20 in the YFull tree; rCRS: H2a2a1).
  When a ready sequence is chosen, the tested branch and the group above it (the people tested, derived or not) are found in the YFull tree,
  and bases where the whole group differs from the reference are changed to the group's bases. Allele 1 = the group's (ancestral) base, Allele 2 = the derived base.
- **"| real ~" beside each Tm in the results**: the Primer1 Tm stays as on its site; beside it, an estimate for a real
  reaction (SantaLucia values with magnesium, typical 2x master mix; inner primers as a range on the two alleles, with their mismatches),
  and after each OUTPUT a suggested annealing to start with (1-3 degrees below the weakest primer) and short notes.
  "Reaction settings" changes MgCl2, dNTPs and primer concentrations (saved locally). Needs `biopython`.
- **Nearby mutations** (automatic after each run, and the button "Nearby mutations"): known mutations of the YFull trees inside each primer,
  graded SERIOUS / MEDIUM / info by the 3' end (last 5 bases) and by how much of the tested group they affect. Works for a pasted sequence too
  (it is located in chromosome Y or the mitochondria, on either strand, even with a few different bases).
- **Partial local check: chromosome Y and X only** (a button; a few seconds): the 4 primers, both strands, up to 2 mismatches,
  in all of chromosome Y and ~3.9 Mb of chromosome X that is very similar to Y (mainly the X-transposed region).
  Lists other binding sites and other products up to 3,000 bases. **Not** a whole-genome check - use Primer-BLAST for that.

More data, in `data/`:
- `y_tree.tsv.gz`: the YFull Y tree (version in the file) with the hg38 position of each SNP (built by `tools/build_y_tree.py`).
- `chrX_Y_similar.seq.gz`: the regions of chromosome X (NC_000023.11) that are very similar to Y, without the PARs (built by `tools/build_x_homolog.py`; list in `tools/x_homolog_report.md`).
- The reference sequences were checked once against NCBI and UCSC: `tools/verify_result.md`.

## Whole-genome check (NCBI Primer-BLAST)

After the primers are found, choose an OUTPUT number and press "Outer pair", "Positive pair" or "Ancestral pair" (the three pairs together check all 4 primers). The browser opens
Primer-BLAST with both primers and the settings already filled in:
Homo sapiens, RefSeq representative genomes, at least 2 mismatches (2 at the 3' end), maximum unintended product 2000.
The 3' region is 5 bases for the outer pair and 2 for the positive and ancestral pairs, because the inner primer carries a deliberate mismatch near its 3' end.
The positive pair is the inner primer of Allele 2 (the derived allele) with the outer primer of the other direction; the ancestral pair is the inner primer of Allele 1 with the outer primer of the other direction (Primer1 chooses per output which inner primer is forward; the program reads it from the results).
Press "Get Primers" in the browser to run it (this part needs a network connection).

### How to read the Primer-BLAST results

After "Get Primers" the page may take a minute or two. Then, under the table of the two primers, there is the list "Products on target templates". Each entry is one product: the name of the chromosome (for example NC_000024.10 = chromosome Y, NC_012920.1 = mitochondria, NC_000023.11 = chromosome X), "product length", and the two primers lined up on the genome. In the line of the genome, a dot (.) is a base that matches the primer and a letter is a mismatch.

The expected products: their lengths are at the end of each OUTPUT in the results of this program.
- Outer pair: one product, on the right chromosome, with the length "Product size of two outer primers".
- Positive pair and ancestral pair: one product each, with the length "Product size for ... allele" of that allele.
- In the inner primer a letter (a mismatch) at the 3rd base from the 3' end is normal: Primer1 puts it there on purpose. In one of the two inner primers there is also a mismatch at the last base: that is the allele that the reference genome does not have. This is normal too, and the product still appears.
- The same product may appear more than once, if the database has more than one human assembly: the same chromosome and the same length is the same place.

Signs of a problem:
- Another product: another chromosome, or another place on the same chromosome, especially when its length is within what you run on the gel and there are no letters in the last 5 bases at the 3' end of the primers.
- For chromosome Y: a product on chromosome X with a similar length. Then women and men will also give a product (parts of Y are almost identical to X).
- For the mitochondria: a product on a chromosome of the nucleus (copies of mitochondrial DNA in the nucleus, NUMTs).
- A product of one primer with itself ("Forward primer" on both sides, or "Reverse primer" on both sides) is also another product.
- A product with several mismatches near the 3' end, or much longer than the expected product, is usually not a problem.
- "No target templates were found": not even the expected product was found. Check that the sequence and the OUTPUT number are right.

If there is a problem, try another OUTPUT (the check is per OUTPUT number).

## About

The design engine (`primer1_engine.py`) is a Python port of **Primer1** by Xiayi Ke and Andrew Collins (University of Southampton).
The original Java source is at https://primer1.soton.ac.uk/primer1_source/ and the web service is at https://primer1.soton.ac.uk/primer1.html
The port was checked against the original Java program on 600 random test inputs, and the output was identical on every one, character for character.

The built-in help (`primer1_help.py`) was written for this program, based on the official Primer1 help page
(https://primer1.soton.ac.uk/primer1help.html) and on the program's defaults.

Hebrew is shown right-to-left with the regular Python (Tk 8.6) on Windows and Linux, using
[`tk_hebrew_fix`](https://github.com/sgbmzm/tk_hebrew_fix), installed from PyPI (at least 0.6; the build always takes the newest version).
To run from the source: `pip install tk-hebrew-fix biopython`, then `python primer1_tetra_arms_pcr.py`.

**Version:** `app_version.py`. The build (`.github/workflows/build_all_systems.yml`) runs only by hand:
a normal (unofficial) run builds only Windows x64 and Linux x64 and replaces everything in the `auto-build` pre-release;
an "official" run builds all systems (including Mac) and creates the release `vX.Y.Z`, marked Latest and never overwritten
(raise `APP_VERSION` first). The two are separate, so an unofficial build never touches the official files.

References:
- Collins A, Ke X. Primer1: Primer Design Web Service for Tetra-Primer ARMS-PCR. The Open Bioinformatics Journal, 2012, 6:55-58.
- Ye S, Dhillon S, Ke X, Collins AR, Day INM. An efficient procedure for genotyping single nucleotide polymorphisms. Nucleic Acids Research, 2001, 29(17):E88.

---

<div dir="rtl">

## עברית

התוכנה מתכננת פריימרים ל-Tetra-primer ARMS-PCR. היא עובדת **בלי רשת**.
הממשק **בעברית או באנגלית**: הכפתור בצד החלון מחליף שפה, והבחירה נשמרת.
הכפתור **עזרה** פותח חלון עזרה מובנה, בשפת הממשק.

### הורדה

הקישורים האלה מורידים תמיד את הגרסה הרשמית החדשה ביותר:

| מערכת | קובץ |
|---|---|
| ווינדוס (קובץ אחד, בלי התקנה) | [win_x64_onefile.exe](https://github.com/sgbmzm/primer1-tetra-arms-pcr/releases/latest/download/primer1-tetra-arms-pcr_win_x64_onefile.exe) |
| ווינדוס (מתקין) | [win_x64_installer.exe](https://github.com/sgbmzm/primer1-tetra-arms-pcr/releases/latest/download/primer1-tetra-arms-pcr_win_x64_installer.exe) |
| ווינדוס (תיקייה, zip) | [win_x64_onedir.zip](https://github.com/sgbmzm/primer1-tetra-arms-pcr/releases/latest/download/primer1-tetra-arms-pcr_win_x64_onedir.zip) |
| לינוקס x64 (קובץ אחד) | [linux_x64_onefile](https://github.com/sgbmzm/primer1-tetra-arms-pcr/releases/latest/download/primer1-tetra-arms-pcr_linux_x64_onefile) |
| לינוקס x64 (תיקייה, zip) | [linux_x64_onedir.zip](https://github.com/sgbmzm/primer1-tetra-arms-pcr/releases/latest/download/primer1-tetra-arms-pcr_linux_x64_onedir.zip) |
| מק (Apple Silicon) | [mac_arm64_app.zip](https://github.com/sgbmzm/primer1-tetra-arms-pcr/releases/latest/download/primer1-tetra-arms-pcr_mac_arm64_app.zip) |

כל הגרסאות: [Releases](https://github.com/sgbmzm/primer1-tetra-arms-pcr/releases); מה השתנה בכל גרסה: [CHANGELOG.md](CHANGELOG.md). בלינוקס: אחרי ההורדה יש להריץ `chmod +x` על הקובץ.

### רצף מוכן: כרומוזום Y ומיטוכונדריה

בכפתורי **רצף מוכן** שמעל תיבת הרצף:
- **כרומוזום Y (hg38):** מיקום לפי hg38 (למשל `20577481`) או שם SNP (למשל `M269`).
- **מיטוכונדריה (rCRS):** מיקום (למשל `8530`), מוטציה (למשל `A8530G`) או ענף (למשל `T1a1j`, ואז מוצגות המוטציות שלו).

התוכנה ממלאת את 1,000 הבסיסים שסביב ה-SNP (ה-SNP במיקום 501), את אלל 1 (הבסיס שברפרנס) ואת אלל 2 (האלל השני).

הנתונים נמצאים בתיקייה `data`:
- `chrY_GRCh38.seq.gz` - הרצף של כרומוזום Y לפי hg38.
- `y_snps_hg38.zip` - שמות ה-SNP-ים בכרומוזום Y והמיקומים שלהם (מתוך Msnps_hg38).
- `rCRS_NC_012920.1.fasta` - הרצף המיטוכונדרי rCRS.
- `mt_tree.tsv.gz` - עץ המיטוכונדריה של YFull, עם המוטציות של כל ענף.

### אילו ערכים לשנות בחלון הראשי

| | שדה | מה לעשות |
|---|---|---|
| **חובה למלא, בכל פעם** | רצף DNA | מדביקים את הרצף שסביב ה-SNP, בכיוון 5' ל-3', עד כ-1,000 בסיסים |
| | מיקום ה-SNP | המיקום של ה-SNP ברצף (הבסיס הראשון הוא 1) |
| | אלל 1 | הבסיס שבמיקום ה-SNP, כמו שהוא ברצף |
| | אלל 2 | הבסיס השני (האלל הנגזר) |
| **אפשר לשנות לפי הצורך** (אחרי ביטול הנעילה) | מספר תוצאות מבוקש | כמה סטים של פריימרים להציג (ברירת מחדל 10, לכל היותר 1000) |
| | אורכי התוצרים הפנימיים (מיטבי, מרבי, מזערי) | כדי להתאים לג'ל, או כשלא נמצאות תוצאות |
| | אורך פריימר (מיטבי, מרבי, מזערי) | כשלא נמצאות תוצאות. האורך המרבי לא יותר מ-35 |
| | היחס בין שני התוצרים הפנימיים (מרבי, מזערי) | התוצר הארוך חלקי הקצר. המזערי חייב להישאר מעל 1, כדי ששני התוצרים ייפרדו בג'ל |
| **עדיף לא לגעת, אם אין סיבה מיוחדת** | Tm (מיטבי, מרבי, מזערי), GC (מרבי, מזערי) | גבולות לכל פריימר; PCR עובד טוב בטווח רחב של Tm |
| | השלמה מרבית, השלמה בקצה 3' (דיימר) | גבולות להיצמדות של פריימר לעצמו או לפריימר אחר. ערך ה-3' לא יכול להיות גדול מההשלמה המרבית |
| | ריכוז מלח וריכוז פריימר | משמשים רק לחישוב ה-Tm. משנים רק כדי להתאים לתנאי התגובה האמיתיים |

כל הפרמטרים חוץ מ"כללי" **נעולים ומוסתרים כברירת מחדל** (כדי שלתוצאות יהיה יותר מקום). כדי לשנות אותם, מסמנים וי ב"הצג ואפשר שינוי של הפרמטרים המתקדמים" (לא מומלץ אם אין סיבה מיוחדת שאתה מכיר).
מורידים את הווי כדי לנעול ולהסתיר אותם שוב.

**קיצור דרך:** מסמנים את ה-SNP ברצף בסוגריים מרובעים, למשל `...ACG[T]GCA...` (הפורמט ש-yDNA_tool מייצר).
מיקום ה-SNP ואלל 1 יתמלאו לבד, ונשאר רק למלא את אלל 2.

**אין תוצאות?** מרחיבים את הטווחים צעד אחד בכל פעם: קודם את אורכי התוצרים הפנימיים, אחר כך את אורך הפריימר,
ואחר כך מורידים את היחס המזערי בין שני התוצרים (אבל משאירים אותו מעל 1).

### בדיקות אחרי התוצאות

- **רצף מוכן מותאם.** רצפי הייחוס לקוחים מאדם אחד (כרומוזום Y של GRCh38: הפלוגרופ R1b-U152>L2>Z258>L20 בעץ של YFull; rCRS: ‏H2a2a1).
  כשבוחרים רצף מוכן, התוכנה מוצאת בעץ של YFull את הענף הנבדק ואת הקבוצה שמעליו (האנשים שנבדקים, נגזרים או לא),
  ובסיסים שבהם לכל הקבוצה יש בסיס אחר מהרפרנס משתנים לבסיס של הקבוצה. אלל 1 = הבסיס של הקבוצה (הקדום), אלל 2 = הבסיס הנגזר.
- **"| real ~" ליד כל Tm בתוצאות**: ה-Tm של Primer1 נשאר כמו באתר; לידו הערכה לתגובה אמיתית (ערכי SantaLucia עם מגנזיום,
  מאסטר מיקס 2x רגיל; בפנימיים טווח על שני האללים, עם אי-ההתאמות), ואחרי כל OUTPUT אנילינג מוצע להתחלה (1-3 מעלות מתחת לפריימר החלש) והערות קצרות.
  "הגדרות התגובה" משנה MgCl2, ‏dNTPs וריכוזי פריימרים (נשמר במחשב בלבד).
- **מוטציות קרובות** (אוטומטית אחרי כל הרצה, וגם בכפתור "מוטציות קרובות"): מוטציות ידועות מהעצים של YFull בתוך כל פריימר,
  בדרגות חמור / בינוני / לידיעה, לפי קצה 3' (5 הבסיסים האחרונים) ולפי כמה מהקבוצה הנבדקת הן נוגעות. עובד גם ברצף שהודבק ביד
  (התוכנה מוצאת אותו בכרומוזום Y או במיטוכונדריה, בכל גדיל, גם כשכמה בסיסים שונים).
- **בדיקה מקומית חלקית: כרומוזום Y ו-X בלבד** (בכפתור; כמה שניות): 4 הפריימרים, בשני הגדילים, עם עד 2 אי-התאמות,
  בכל כרומוזום Y ובכ-3.9 מיליון בסיסים מכרומוזום X שדומים מאוד ל-Y (בעיקר האזור שעבר מ-X ל-Y).
  מציגה מקומות קישור נוספים ותוצרים נוספים עד 3,000 בסיסים. **זו לא** בדיקה בכל הגנום - לשם כך יש את Primer-BLAST.

נתונים נוספים בתיקייה `data`:
- `y_tree.tsv.gz` - עץ ה-Y של YFull, עם המיקום ב-hg38 של כל SNP.
- `chrX_Y_similar.seq.gz` - האזורים בכרומוזום X שדומים מאוד ל-Y (בלי אזורי ה-PAR). הרשימה ב-`tools/x_homolog_report.md`.
- רצפי הייחוס נבדקו פעם אחת מול NCBI ו-UCSC: ‏`tools/verify_result.md`.

### בדיקה בכל הגנום (NCBI Primer-BLAST)

אחרי שנמצאו פריימרים, בוחרים מספר OUTPUT ולוחצים "זוג חיצוני", "זוג חיובי" או "זוג קדום" (שלושת הזוגות יחד בודקים את כל 4 הפריימרים). הדפדפן פותח את Primer-BLAST
עם שני הפריימרים וההגדרות כבר ממולאים: אדם, RefSeq representative genomes, לפחות 2 אי-התאמות (2 בקצה 3'),
ותוצר לא רצוי באורך של עד 2000. שם לוחצים Get Primers. החלק הזה צריך רשת.

#### איך לקרוא את התוצאות של Primer-BLAST

אחרי Get Primers הדף יכול לקחת דקה-שתיים. אחר כך, מתחת לטבלה של שני הפריימרים, יש רשימה בשם Products on target templates. כל פריט בה הוא תוצר אחד: שם הכרומוזום (למשל NC_000024.10 = כרומוזום Y, ‏NC_012920.1 = מיטוכונדריה, ‏NC_000023.11 = כרומוזום X), האורך (product length), ושני הפריימרים מסודרים מול הגנום. בשורה של הגנום, נקודה (.) היא בסיס שמתאים לפריימר, ואות היא אי-התאמה.

התוצרים הצפויים: האורכים שלהם כתובים בסוף כל OUTPUT בתוצאות של התוכנה הזו.
- זוג חיצוני: תוצר אחד, בכרומוזום הנכון, באורך של Product size of two outer primers.
- זוג חיובי וזוג קדום: תוצר אחד לכל אחד, באורך של Product size for ... allele של האלל שלו.
- בפריימר הפנימי, אות (אי-התאמה) בבסיס השלישי מקצה 3' היא רגילה: Primer1 שם אותה בכוונה. באחד משני הפנימיים יש גם אי-התאמה בבסיס האחרון: זה האלל שאין בגנום הרפרנס. גם זה רגיל, והתוצר עדיין מופיע.
- אותו תוצר יכול להופיע יותר מפעם אחת, אם במאגר יש יותר מגרסה אחת של הגנום האנושי: אותו כרומוזום ואותו אורך הם אותו מקום.

סימנים לבעיה:
- תוצר נוסף: בכרומוזום אחר, או במקום אחר באותו כרומוזום, במיוחד כשהאורך שלו בטווח שרואים בג'ל, ואין אותיות ב-5 הבסיסים האחרונים בקצה 3' של הפריימרים.
- בכרומוזום Y: תוצר בכרומוזום X באורך דומה. אז גם נשים, וכל הגברים, ייתנו תוצר (חלקים מ-Y כמעט זהים ל-X).
- במיטוכונדריה: תוצר בכרומוזום של הגרעין (עותקים של DNA מיטוכונדרי בגרעין, NUMTs).
- תוצר של פריימר אחד עם עצמו (Forward primer משני הצדדים, או Reverse primer משני הצדדים) הוא גם תוצר נוסף.
- תוצר עם כמה אי-התאמות ליד קצה 3', או ארוך בהרבה מהתוצר הצפוי, בדרך כלל לא מפריע.
- No target templates were found: לא נמצא אפילו התוצר הצפוי. כדאי לבדוק שהרצף ומספר ה-OUTPUT נכונים.

אם יש בעיה, אפשר לנסות OUTPUT אחר (הבדיקה היא לפי מספר OUTPUT).

### על התוכנה

מנוע התכנון הוא העברה לפייתון של **Primer1** (Ke ו-Collins, אוניברסיטת סאות'המפטון).
הוא נבדק מול התוכנה המקורית על 600 קלטים אקראיים, והפלט היה זהה בכולם, תו בתו.
חלון העזרה נכתב לתוכנה הזו, על סמך דף העזרה הרשמי של Primer1 וברירות המחדל של התוכנה.
העברית מוצגת נכון עם הפייתון הרגיל, בווינדוס ובלינוקס, בעזרת [`tk_hebrew_fix`](https://github.com/sgbmzm/tk_hebrew_fix), שמותקן מ-PyPI (הבנייה לוקחת תמיד את הגרסה האחרונה).
כדי להריץ מהקוד: `pip install tk-hebrew-fix biopython`, ואז `python primer1_tetra_arms_pcr.py`.

</div>
