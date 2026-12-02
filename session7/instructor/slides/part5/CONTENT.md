# Part 5 — Guided lab and recap

> Generated from slides.json. Edit the JSON and rebuild to preserve reproducibility.

**Timing:** 55 minutes, including 45 hands-on.

## Slide 38 — Guided lab and recap

**ID:** p5-objectives\
**Layout:** objectives\
**Minutes:** 1; **hands-on:** 0

### Student-facing content

```text
Objective
Investigate an SMS incident and justify an action.
Main goals
Compare batches and interpret drift.
Separate observations from unknowns.
Test an alert and justify an action.
```

### Embedded Hebrew notes

**משך:** דקה אחת. לפתוח בשם החלק, במטרה ובשלוש תוצאות הלמידה.

**מטרה:** להציג את מטרת החלק: לחקור אירוע SMS חדש באופן עצמאי ולנמק פעולה. נשווה נתונים ודוח, נפריד בין תצפיות לבין אי־ודאות ונשמור דוח עם החלטה קצרה.

**הנחיית הוראה:** יש קוד עובד, דוח מוכן לחלופה ורמזים מדורגים. לא לחשוף את הפתרון. העבודה העצמאית נשארת 45 דקות, והבדיקה העצמית היא דוח ופסקת החלטה קצרה.

**מעבר:** לעבור לכרטיס האירוע החדש ולהסביר מה המצב הידוע לפני החקירה.

## Slide 39 — Your Monitoring Incident

**ID:** p5-01\
**Layout:** diagram_takeaway\
**Minutes:** 1; **hands-on:** 0

### Student-facing content

```text
API healthy
HTTP 200
Normal response time
Monitoring warning
New input patterns
Quality still unknown
Investigate a new synthetic SMS incident independently.
```

### Embedded Hebrew notes

**משך:** דקה אחת לפי התכנון. זמן פתיחת המטרות נכלל במשך החלק ואינו תוספת למעבדה.

**הצגת האירוע:** זהו אירוע אחר מ־Lab 3. בכרטיס כתוב שהשירות זמין, המודל לא השתנה ואין תוויות אמינות או תחזיות תואמות. דגימה ועיבוד טרם אומתו. לא לחשוף את המספרים או ההחלטה הרצויה לפני העבודה.

**הכנה:** הקבצים והסביבה של Lab 3 מוכנים, או שהדוח והתמונות המוכנים זמינים. עבודה אישית ואפשרות לשיחה קצרה לאחר כתיבת מסקנה עצמאית. אין צורך בשירות פעיל או במודל מאומן נוסף.

**מעבר:** נגדיר מה בודקים לעצמנו ואיך מחלקים את 45 דקות החקירה.

## Slide 40 — Mission and Personal Checks

**ID:** p5-02\
**Layout:** plain_takeaway\
**Minutes:** 3; **hands-on:** 0

### Student-facing content

```text
Complete checks and compare both batches.
Test two alert thresholds; keep personal decision notes.
Use evidence, acknowledge uncertainty, name a next step.
```

### Embedded Hebrew notes

**משך:** 3 דקות.

**מטרה:** לפתוח README.md, INCIDENT.md, investigate.py ו־DECISION_NOTES.md. אין צורך בשם, שליחת קובץ או הגשה.

**חלוקת זמן:** 5 הבנת אירוע, 10 קוד, 10 דוח, 10 בדיקת ספים ו־10 החלטה. שומרים את זמני 15/20/10 בשקפי העבודה.

**תמיכה:** שלוש שורות להשלמה; hints בהדרגה. אפשר לחשב ידנית מהסיכום אם אין Python. לא להסיק שוויון התפלגויות רק משוויון ממוצעים.

## Slide 41 — Read the Incident, Complete Checks

**ID:** p5-03\
**Layout:** lab\
**Minutes:** 15; **hands-on:** 15

### Student-facing content

```text
Calculate the URL-share change in percentage points.
Compare the full length distributions.
Lab 4: incident card and data inspection
15 minutes
```

### Embedded Hebrew notes

**משך:** 15 דקות: 5 קריאת כרטיס, 10 השלמת קוד.

**פעולות:** ב־investigate.py להשלים current_share-reference_share, ‏reference_lengths.equals(current_lengths), ו־change_pp>=threshold_pp. הסטודנטים מנסים לפני חשיפת הפתרון.

**תוצאה:** 200 בכל קבוצה; URL ‏10%→70%, הפרש 60pp. התפלגות האורך זהה, ממוצע 75.7. השוואת ספירות מתאימה כי הגדלים שווים.

**בדיקה:** לשאול למה ממוצע זהה אינו מספיק. null בקוד הפתיחה הוא טרם הושלם, לא false. במחברת להריץ reload אחרי שמירה.

## Slide 42 — Generate the Report, Test the Alert

**ID:** p5-04\
**Layout:** lab\
**Minutes:** 20; **hands-on:** 20

### Student-facing content

```text
Inspect both features in the report.
Test thresholds of 60 and 70 percentage points.
Lab 4: 10 minutes for the report; 10 for threshold tests
20 minutes
```

### Embedded Hebrew notes

**משך:** 20 דקות: 10 דוח ו־10 שינוי סף.

**פעולות:** להפיק דוח בסיס ואז להריץ investigate.py עם ‎--threshold-pp 60 ו־70. הסף כולל שוויון; התוצאות true ואז false. לשמור תוצאה לפני החלפת investigation.json בהרצה הבאה.

**השוואה:** ב־Evidently URL מסומן והאורך אינו מסומן. כלל הסף האישי נפרד מהמבחנים של הכלי. שינוי הסף אינו משנה נתונים או דוח ואינו אומר דבר חדש על איכות.

**שאלה:** אם העלינו סף וההתראה נעלמה, האם data drift נעלם? לא. האם הוכחנו שהמודל מדויק? גם לא.

**חלופה:** לחשב את שני תנאי הסף ידנית ולהשתמש בדוח המוכן. לבדוק את ההתפלגות מהנתונים או להשאיר אותה לא מאומתת.

## Slide 43 — Choose and Justify an Action

**ID:** p5-05\
**Layout:** lab\
**Minutes:** 10; **hands-on:** 10

### Student-facing content

```text
Keep monitoring, investigate, or consider retraining?
Give evidence, one uncertainty and a concrete next step.
Lab 4 decision worksheet: 3–5 sentences
10 minutes
```

### Embedded Hebrew notes

**משך:** 10 דקות.

**פעולות:** למלא לעצמכם DECISION_NOTES.md: תוצאות טכניות והחלטה ב־3–5 משפטים. אין שמות או הגשה.

**תשובה צפויה:** לחקור את השינוי באיסוף/עיבוד ולתכנן מדגם מתויג עם תחזיות תואמות. אפשר להשאיר שירות פעיל בזמן חקירה. אין הוכחה לפגיעה באיכות או הצדקה אוטומטית לאימון.

**בדיקת הבנה:** לחפש מספרים ומכנים, ההבחנה בין סף לדאטה, אי־ודאות על איכות וצעד הבא קונקרטי. אפשר להעריך מודל פעיל בעזרת מדגם חדש שכבר מתויג; אסור להסיק איכות מהקבצים הלא מתויגים האלה.

## Slide 44 — Share Findings and Recap

**ID:** p5-06\
**Layout:** diagram_takeaway\
**Minutes:** 3; **hands-on:** 0

### Student-facing content

```text
Check
service
Compare
data
Read
the report
Investigate
the cause
Decide
and monitor
Share one finding, one uncertainty and one justified action.
```

### Embedded Hebrew notes

**משך:** 3 דקות לפי התכנון; לא להוסיף את זמן הפעילות שוב.

**שיתוף:** לבקש שני סיכומים קצרים ולחזור על המסלול: שירות, נתונים, דוח, חקירה והחלטה. בתרחיש החדש שיעור URL עלה מ־10% ל־70% והאורך נשאר 75.7; אין נתוני איכות.

**סיכום מעשי:** HTTP 200 אינו הוכחה לתחזית נכונה. drift אינו הוכחה לירידה באיכות. בדיקת סיבה ותוויות יכולה לשנות החלטה, ואימון מחדש הוא אפשרות מותנית ולא תגובה אוטומטית.

**שאלת המשך:** איזו ראיה חדשה עשויה להצדיק פעולה אחרת? באג מאומת, איכות יציבה לאורך מדגם מתאים, או פגיעה מתמשכת באיכות. לא לדרוש מסקנה חזקה יותר מהראיות.

**מעבר:** הבדיקה העצמית הקצרה הופכת למסמך החלטה שאפשר להמשיך ממנו בשלב הבא בקורס.

## Slide 45 — Carry Evidence into Session 8

**ID:** p5-07\
**Layout:** plain_takeaway\
**Minutes:** 2; **hands-on:** 0

### Student-facing content

```text
Keep your report and decision worksheet.
Record the next check and who should own it.
Monitoring decisions connect evidence to the next lifecycle step.
```

### Embedded Hebrew notes

**משך:** 2 דקות לפי התכנון; לא להוסיף את זמן הפעילות שוב.

**סיום והעברה:** לבקש לשמור את הדוח ואת ההמלצה יחד, לציין איזו בדיקה תבוצע ומי אחראי. אלו הראיות והאי־ודאות שנעביר למפגש 8; אין להמציא כאן סדר יום שלא סוכם למפגש הבא.

**שאלת יציאה:** מהי בדיקה אחת שתבצעו לפני שינוי מודל? לקבל תשובה קונקרטית כגון אימות דגימה ועיבוד או איסוף תוויות אמינות ותחזיות תואמות.

**בדיקת הבנה:** להזכיר שההחלטה יכולה להשתנות עם ראיות חדשות. להודות על ההשתתפות ולסיים בזמן; הרחבה או הפסקות הן מעבר ל־180 הדקות המתוכננות.

