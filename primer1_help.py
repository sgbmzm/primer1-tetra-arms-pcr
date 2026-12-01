"""Built-in help for Primer1 Tetra-ARMS PCR, in English and Hebrew (shown by the "Help" button).

Lines that start with "# " are headings. Empty lines separate paragraphs.
Written for this program, based on the Primer1 help page (https://primer1.soton.ac.uk/primer1help.html)
and on the program's defaults.
"""

HELP = {
    "en": """# Primer1 Plus - Help

This program designs four primers for Tetra-primer ARMS-PCR around one SNP: two outer primers and two inner (allele-specific) primers. It runs offline.

# What you need to fill in (every time)

1. DNA sequence: paste the sequence around the SNP, written 5' to 3'. Up to about 1,000 bases (2,000 at most). Spaces, line breaks and digits are ignored; any letter other than A, C, G, T is treated as N.
2. SNP position: the position of the SNP in the sequence, counting from 1.
3. Allele 1: the base at the SNP position, exactly as it is in the sequence.
4. Allele 2: the other base (the derived allele).

Shortcut: mark the SNP in the sequence with square brackets, for example ACG[T]GCA. The SNP position and Allele 1 are then filled in by themselves, and you only need to enter Allele 2.

# Ready sequence: chromosome Y and mitochondria (Primer1 Plus)

Instead of pasting a sequence, use the "Ready sequence" buttons above the sequence box:
- Chromosome Y (hg38): enter an hg38 position (e.g. 20577481) or a SNP name (e.g. M269).
- Mitochondria (rCRS): enter an rCRS position (e.g. 8530), a mutation (e.g. A8530G) or a branch (e.g. T1a1j) to see its mutations.
Choose a line and press "Use the selected line". The program fills in the 1,000 bases around the SNP (the SNP at position 501), Allele 1 (the base in the reference sequence) and Allele 2 (the other allele). The mitochondria is circular, so near position 1 or 16569 the sequence continues from the other end.
Note: the GRCh38 chromosome Y comes from a man of haplogroup R1b, so for some SNPs the reference already has the derived allele; Allele 1 is always the base that is in the sequence.

# Values you may change if needed

All the parameters except "General" are locked (greyed out) by default. To change them, tick "Allow changing the advanced parameters" above them and confirm the warning. Untick it to lock them again.

- Number of outputs: how many primer sets to show (default 10, at most 1000; more takes longer).
- Inner product lengths (optimum, maximum, minimum): the lengths of the two allele-specific products. Change them to fit your gel, or when no results are found.
- Primer length (optimum, maximum, minimum): change when no results are found. Keep the maximum at 35 or less.
- Difference between the two inner products (maximum, minimum): the longer product divided by the shorter one. The minimum must be above 1 so that the two products separate on a gel (this program uses 1.5; the Primer1 website uses 1.1).

# Values to leave as they are, unless you have a specific reason

- Tm (optimum, maximum, minimum) and GC (maximum, minimum): limits on the melting temperature and GC content of each primer. PCR tolerates a range of melting temperatures well.
- Maximum complementarity and 3' complementarity (dimer): limits on primers binding to themselves or to each other. The 3' value must not be larger than the maximum complementarity.
- Salt concentration (mM) and primer concentration (nM): used only to calculate Tm. Change them only to match your real reaction conditions.

# When no results are found

Widen the ranges, one step at a time: the inner product lengths, then the primer length, then lower the minimum difference between the two products (keep it above 1). If the run stops with a message, the original Primer1 program stops on the same input too.

# Checks after the results (Primer1 Plus)

Adapted ready sequence: the reference sequences come from one person (chromosome Y of GRCh38 is from a man of haplogroup R1b; rCRS is H2a2a1). When you choose a ready sequence, the program finds the tested branch in the YFull tree and the group above it (the people who are tested, derived or not). Bases where the whole group differs from the reference are changed to the group's bases, so the primers fit these people. Allele 1 becomes the base of the group (ancestral) and Allele 2 the derived base. The status line says how many bases were changed.

Nearby mutations: after every run the program checks the known mutations (YFull trees of Y and of the mitochondria) inside each primer. This works also for a pasted sequence: it is first found in chromosome Y or in the mitochondria (also on the reverse strand, and also when a few bases differ). If an OUTPUT has a serious or medium finding, a warning shows which OUTPUTs are clean. For details enter the OUTPUT number and press "Nearby mutations".
- SERIOUS: in the last 5 bases at the 3' end, and it affects the tested group (or a large part of it).
- MEDIUM: affects the tested group elsewhere in the primer, a sub-branch at the 3' end, or a common or often-repeating mutation at the 3' end.
- info: the rest (small branches outside the tested group).

Partial local check (chromosome Y and X only): searches the 4 primers, on both strands and with up to 2 mismatches, in all of chromosome Y and in about 3.9 million bases of chromosome X that are very similar to Y (mainly the X-transposed region). It lists other places where a primer can bind and other products (two primers facing each other, up to 3,000 bases). It runs only when you press the button and takes a few seconds. It is NOT a whole-genome check: for that use Primer-BLAST. For mitochondrial primers it says little (copies of mitochondrial DNA in the nucleus are checked only by Primer-BLAST).

Whole genome from the program (needs internet): the program sends the 4 primers to NCBI BLAST (the official interface for programs), against the whole human genome (GRCh38), and analyses the answer here: the intended place of each primer, other places with up to 3 mismatches (and how many in the 3' end), and other products up to 3,000 bases. It can take long (up to 40 minutes); a small window shows the time and can cancel. BLAST finds places with many mismatches less well than Primer-BLAST, so for an official check use also the Primer-BLAST buttons. With a filtering service (such as NetFree), blast.ncbi.nlm.nih.gov and eutils.ncbi.nlm.nih.gov must be open and the service's certificate installed in the computer (or put next to the program as netfree-ca.crt).

# After the results

The results stay in English, exactly as Primer1 writes them. "Save Output to TXT" saves the sequence and the results to a file.

Whole-genome check: enter the OUTPUT number (in "Checks of an OUTPUT") and press "Outer pair", "Positive pair" or "Ancestral pair". The three pairs together check all 4 primers: the outer pair, the inner primer of Allele 2 with the outer primer of the other direction, and the inner primer of Allele 1 with the outer primer of the other direction (which inner primer is forward changes between outputs; the program reads it from the results). The browser opens NCBI Primer-BLAST with both primers and the settings filled in (human, RefSeq representative genomes). Press "Get Primers" there. This part needs a network connection.

# Source

The design engine is a Python port of Primer1 (Ke and Collins, University of Southampton), checked against the original program. The official help page: https://primer1.soton.ac.uk/primer1help.html
""",

    "he": """# Primer1 Plus - עזרה

התוכנה מתכננת ארבעה פריימרים ל-Tetra-primer ARMS-PCR סביב SNP אחד: שני פריימרים חיצוניים ושני פריימרים פנימיים, אחד לכל אלל. היא עובדת בלי רשת.

# מה צריך למלא (בכל פעם)

1. רצף DNA: מדביקים את הרצף שסביב ה-SNP, בכיוון 5' ל-3'. עד כ-1,000 בסיסים (לכל היותר 2,000). רווחים, ירידות שורה ומספרים לא נחשבים; כל אות שאינה A, C, G או T נחשבת N.
2. מיקום ה-SNP: המיקום של ה-SNP ברצף, כשהבסיס הראשון הוא 1.
3. אלל 1: הבסיס שנמצא במיקום ה-SNP, בדיוק כמו שהוא ברצף.
4. אלל 2: הבסיס השני (האלל הנגזר).

קיצור דרך: מסמנים את ה-SNP ברצף בסוגריים מרובעים, למשל ACG[T]GCA. מיקום ה-SNP ואלל 1 יתמלאו לבד, ונשאר רק למלא את אלל 2.

# רצף מוכן: כרומוזום Y ומיטוכונדריה (Primer1 Plus)

במקום להדביק רצף, אפשר להשתמש בכפתורי "רצף מוכן" שמעל תיבת הרצף:
- כרומוזום Y (hg38): מזינים מיקום לפי hg38 (למשל 20577481) או שם SNP (למשל M269).
- מיטוכונדריה (rCRS): מזינים מיקום לפי rCRS (למשל 8530), מוטציה (למשל A8530G) או ענף (למשל T1a1j) כדי לראות את המוטציות שלו.
בוחרים שורה ולוחצים "השתמש בשורה שנבחרה". התוכנה ממלאת את 1,000 הבסיסים שסביב ה-SNP (ה-SNP במיקום 501), את אלל 1 (הבסיס שברצף הייחוס) ואת אלל 2 (האלל השני). המיטוכונדריה מעגלית, ולכן ליד מיקום 1 או 16569 הרצף ממשיך מהקצה השני.
שימו לב: כרומוזום Y של GRCh38 נלקח מאדם בהפלוגרופ R1b, ולכן בחלק מה-SNP-ים הרפרנס כבר מכיל את האלל הנגזר; אלל 1 הוא תמיד הבסיס שנמצא ברצף.

# ערכים שאפשר לשנות לפי הצורך

כל הפרמטרים חוץ מ"כללי" נעולים (באפור) כברירת מחדל. כדי לשנות אותם, מסמנים וי ב"אפשר שינוי של הפרמטרים המתקדמים" שמעליהם ומאשרים את האזהרה. מורידים את הווי כדי לנעול אותם שוב.

- מספר תוצאות מבוקש: כמה סטים של פריימרים להציג (ברירת מחדל 10, לכל היותר 1000; יותר לוקח יותר זמן).
- אורכי התוצרים הפנימיים (מיטבי, מרבי, מזערי): האורכים של שני התוצרים, אחד לכל אלל. משנים כדי להתאים לג'ל, או כשלא נמצאות תוצאות.
- אורך פריימר (מיטבי, מרבי, מזערי): משנים כשלא נמצאות תוצאות. האורך המרבי לא יותר מ-35.
- היחס בין שני התוצרים הפנימיים (מרבי, מזערי): התוצר הארוך חלקי התוצר הקצר. המזערי חייב להיות מעל 1, כדי ששני התוצרים ייפרדו בג'ל (בתוכנה הזו 1.5; באתר Primer1 1.1).

# ערכים שעדיף לא לגעת בהם, אם אין סיבה מיוחדת

- Tm (מיטבי, מרבי, מזערי) ו-GC (מרבי, מזערי): גבולות לטמפרטורת ההתכה ולאחוז ה-GC של כל פריימר. PCR עובד טוב בטווח רחב של טמפרטורות.
- השלמה מרבית והשלמה בקצה 3' (דיימר): גבולות להיצמדות של פריימר לעצמו או לפריימר אחר. ערך ה-3' לא יכול להיות גדול מההשלמה המרבית.
- ריכוז מלח (mM) וריכוז פריימר (nM): משמשים רק לחישוב ה-Tm. משנים רק כדי להתאים לתנאי התגובה האמיתיים.

# כשלא נמצאות תוצאות

מרחיבים את הטווחים, צעד אחד בכל פעם: קודם את אורכי התוצרים הפנימיים, אחר כך את אורך הפריימר, ואחר כך מורידים את היחס המזערי בין שני התוצרים (אבל משאירים אותו מעל 1). אם ההרצה נעצרת עם הודעה, גם התוכנה המקורית Primer1 נעצרת על אותו קלט.

# בדיקות אחרי התוצאות (Primer1 Plus)

רצף מוכן מותאם: רצפי הייחוס לקוחים מאדם אחד (כרומוזום Y של GRCh38 מאדם בהפלוגרופ R1b; ה-rCRS הוא H2a2a1). כשבוחרים רצף מוכן, התוכנה מוצאת בעץ של YFull את הענף הנבדק ואת הקבוצה שמעליו (האנשים שנבדקים, נגזרים או לא). בסיסים שבהם לכל הקבוצה יש בסיס אחר מהרפרנס משתנים לבסיס של הקבוצה, כדי שהפריימרים יתאימו לאנשים האלה. אלל 1 הופך לבסיס של הקבוצה (הקדום), ואלל 2 לבסיס הנגזר. בשורת המצב כתוב כמה בסיסים שונו.

מוטציות קרובות: אחרי כל הרצה התוכנה בודקת את המוטציות הידועות (העצים של YFull ל-Y ולמיטוכונדריה) בתוך כל פריימר. זה עובד גם ברצף שהודבק ביד: התוכנה מוצאת אותו קודם בכרומוזום Y או במיטוכונדריה (גם בגדיל ההפוך, וגם כשכמה בסיסים שונים). אם בפלט יש ממצא חמור או בינוני, קופצת אזהרה שאומרת גם אילו פלטים נקיים. לפרטים מזינים את מספר הפלט ולוחצים "מוטציות קרובות".
- חמור: ב-5 הבסיסים האחרונים בקצה 3', ונוגע לקבוצה הנבדקת (או לחלק גדול ממנה).
- בינוני: נוגע לקבוצה הנבדקת במקום אחר בפריימר, תת-ענף בקצה 3', או מוטציה נפוצה או חוזרת בקצה 3'.
- לידיעה: השאר (ענפים קטנים מחוץ לקבוצה הנבדקת).

בדיקה מקומית חלקית (כרומוזום Y ו-X בלבד): מחפשת את 4 הפריימרים, בשני הגדילים ועם עד 2 אי-התאמות, בכל כרומוזום Y ובכ-3.9 מיליון בסיסים מכרומוזום X שדומים מאוד ל-Y (בעיקר האזור שעבר מ-X ל-Y). היא מציגה מקומות נוספים שבהם פריימר יכול להיקשר, ותוצרים נוספים (שני פריימרים זה מול זה, עד 3,000 בסיסים). היא רצה רק כשלוחצים על הכפתור, ולוקחת כמה שניות. זו לא בדיקה בכל הגנום: לשם כך יש את Primer-BLAST. לפריימרים של המיטוכונדריה היא לא אומרת הרבה (עותקים של DNA מיטוכונדרי בגרעין נבדקים רק ב-Primer-BLAST).

כל הגנום מתוך התוכנה (צריך אינטרנט): התוכנה שולחת את 4 הפריימרים ל-BLAST של NCBI (הממשק הרשמי לתוכנות), מול כל הגנום האנושי (GRCh38), ומנתחת כאן את התשובה: המקום המתוכנן של כל פריימר, מקומות נוספים עם עד 3 אי-התאמות (וכמה מהן בקצה 3'), ותוצרים נוספים עד 3,000 בסיסים. זה יכול לקחת זמן (עד 40 דקות); חלון קטן מראה את הזמן ומאפשר לבטל. BLAST מוצא פחות טוב מ-Primer-BLAST מקומות עם הרבה אי-התאמות, ולכן לבדיקה רשמית כדאי להשתמש גם בכפתורים של Primer-BLAST. עם סינון (כמו נטפרי) צריך שהאתרים blast.ncbi.nlm.nih.gov ו-eutils.ncbi.nlm.nih.gov יהיו פתוחים, ושתעודת האבטחה של הסינון תהיה מותקנת במחשב (או שהקובץ שלה יהיה ליד התוכנה בשם netfree-ca.crt).

# אחרי התוצאות

התוצאות נשארות באנגלית, בדיוק כמו ש-Primer1 כותבת אותן. הכפתור "שמור את הפלט לקובץ TXT" שומר את הרצף ואת התוצאות לקובץ.

בדיקה בכל הגנום: מזינים את מספר הפלט (ב"בדיקות של פלט") ולוחצים "זוג חיצוני", "זוג חיובי" או "זוג קדום". שלושת הזוגות יחד בודקים את כל 4 הפריימרים: הזוג החיצוני, הפנימי של אלל 2 עם החיצוני מהכיוון השני, והפנימי של אלל 1 עם החיצוני מהכיוון השני (איזה פנימי הוא הקדמי משתנה בין הפלטים; התוכנה קוראת את זה מהתוצאות). הדפדפן פותח את NCBI Primer-BLAST עם שני הפריימרים וההגדרות ממולאים (אדם, RefSeq representative genomes). שם לוחצים Get Primers. החלק הזה צריך רשת.

# מקור

מנוע התכנון הוא העברה לפייתון של Primer1 (Ke ו-Collins, אוניברסיטת סאות'המפטון), שנבדקה מול התוכנה המקורית. דף העזרה הרשמי (באנגלית): https://primer1.soton.ac.uk/primer1help.html
""",
}
