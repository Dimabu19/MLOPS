# Part 1 — What should we monitor?

> Generated from slides.json. Edit the JSON and rebuild to preserve reproducibility.

**Timing:** 18 minutes, including 10 hands-on.

## Slide 1 — What should we monitor?

**ID:** p1-objectives\
**Layout:** objectives\
**Minutes:** 1; **hands-on:** 0

### Student-facing content

```text
Objective
Distinguish service health from prediction quality.
Main goals
Calculate signals without message bodies.
Separate prediction counts from quality.
Evaluate when reliable labels exist.
```

### Embedded Hebrew notes

**משך:** דקה אחת. חלק 1 כולו 18 דקות, כולל עשר דקות מעבדה.

**מטרה:** להציג את מטרת החלק: להפריד בין שירות זמין לבין חיזוי נכון. שלוש המטרות הן לזהות סימני שירות, לבדוק תחזיות מול תוויות אמינות ולהעדיף סיכומים ששומרים על פרטיות.

**הנחיית הוראה:** להצביע על שם החלק ושלוש המטרות, בלי ללמד את כל ההסבר מראש. ההצלחה בסוף החלק תהיה מציאת טעות סיווג גם כשבקשת API הצליחה.

**מעבר:** לעבור לתרשים השירות ולשאול אילו בדיקות מוכרות לנו מהמפגשים הקודמים.

**הכנה:** להכין starter.py ו־metadata.csv. אין שמות או הגשה. שבע הדקות שהתפנו נשמרות כזמן גמיש לתמיכה טכנית במהלך המפגש.

## Slide 2 — Is the API Healthy?

**ID:** p1-01\
**Layout:** diagram_questions\
**Minutes:** 1; **hands-on:** 0

### Student-facing content

```text
Request
SMS API
Response
Does /health return HTTP 200?
How long do predictions take?
Are requests failing?
```

### Embedded Hebrew notes

**משך:** דקה אחת. חלק 1 כולו 18 דקות, כולל עשר דקות מעבדה.

**הסבר:** לחבר ל-FastAPI ול-Docker מהמפגשים הקודמים: בקשה מגיעה לשירות ומתקבלת תגובה. אפשר לבדוק זמינות, זמן תגובה ושיעור בקשות שנכשלו. `GET /health` מחזיר אצלנו `HTTP 200` עם `status: ok`. זו בדיקה בסיסית של השירות; היא אינה מריצה בעצמה את כל בקשות החיזוי.

**דוגמה:** בדומה לחנות אינטרנטית: האתר יכול לעלות מהר בלי שנדע אם ההמלצות שלו עוזרות לקונים. גם כאן בדיקות CI והתמונה שנבנתה ב-Docker אינן מדידה מתמשכת של איכות המודל.

**שאלה:** אם `/health` מצליח והחיזוי חוזר מהר, מה אנחנו כבר יודעים? לבקש תשובה אחת לפני ההסבר הבא.

**תשובה צפויה / טעות נפוצה:** יש ראיה לכך שהבקשה שנבדקה הצליחה ולזמן התגובה שלה. מכאן עדיין אי אפשר להסיק שהסיווג נכון, או שכל השירות תקין בכל מצב.

**מעבר:** כעת נסתכל על בקשה אחת שהצליחה מבחינה טכנית, ונשאל אם התשובה שלה שימושית.

## Slide 3 — One Request, Two Checks

**ID:** p1-02\
**Layout:** plain_takeaway\
**Minutes:** 1; **hands-on:** 0

### Student-facing content

```text
HTTP 200: the request succeeded.
Predicted ham; reliable label spam: a mistake.
A quality check needs a matching true label.
```

### Embedded Hebrew notes

**משך:** דקה אחת. להשתמש בזוג תחזית/אמת בלי להציג גוף הודעה.

**הסבר:** רשומה סינתטית sms-01: הבקשה חזרה ב־200, התחזית ham והאמת spam. הטעות נחשפת רק כי סופקה תווית נפרדת. אין צורך שהמרצה יקרא את ההודעה כדי להשוות את שתי התוויות.

**תיקון מהשבוע שעבר:** לומר: ״בשבוע שעבר הצעתי למדוד precision ו־recall על זרם חי בלי תוויות אמת. זו הייתה טעות. זרם לא מתויג לבדו לא מאפשר זאת; אם יש תוויות אמינות ותחזיות תואמות, אפשר לחשב גם עבור מודל פעיל.״

**מעבר:** אילו מדדים כן נוכל לחשב מלוג לא מתויג?

## Slide 4 — Service Health vs Prediction Quality

**ID:** p1-03\
**Layout:** diagram_takeaway\
**Minutes:** 1; **hands-on:** 0

### Student-facing content

```text
Service health
Prediction quality
Did the request
succeed?
Was the classification
correct?
Status · latency · errors
Compare with reliable labels.
Service health ≠ prediction quality.
```

### Embedded Hebrew notes

**משך:** דקה אחת. חלק 1 כולו 18 דקות, כולל עשר דקות מעבדה.

**הסבר:** בצד שמאל שואלים אם הבקשה הצליחה, כמה זמן לקחה, והאם בקשות נכשלות. בצד ימין משווים את החיזוי לתווית אמינה. אפשר לקבל שירות זמין עם חיזויים חלשים, וגם מודל טוב בתוך שירות שאינו זמין. היום המוקד הוא המקרה הראשון.

**דוגמה:** בדיקות ה-API מ-Session 6 יכלו לוודא שמוחזר השדה `label` ושערכו הוא `spam` או `ham`. הן לא הוכיחו שהערך מתאים לכל הודעה. גם הרשומה הסינתטית הקודמת עומדת בצורת התגובה המצופה.

**שאלה ותשובה צפויה:** מה חסר כדי לבדוק את צד האיכות? תשובה: לדעת מה הייתה התווית הנכונה ולהשוות אליה. אם אין עדיין תוויות, אפשר לעקוב אחרי סימנים אחרים, אך לא לקרוא להם מדידת נכונות.

**מעבר:** כעת נוסיף כמה סימנים פשוטים מעבר ל-HTTP, תוך שמירה על ההבחנה בין סימן עקיף לבין איכות שנמדדה.

## Slide 5 — Signals Beyond HTTP

**ID:** p1-04\
**Layout:** plain\
**Minutes:** 1; **hands-on:** 0

### Student-facing content

```text
Inputs: message length and URL-like patterns.
Prediction counts show patterns, not accuracy.
Precision and recall need reliable true labels.
```

### Embedded Hebrew notes

**משך:** דקה אחת. חלק 1 כולו 18 דקות, כולל עשר דקות מעבדה.

**הסבר:** אפשר לתאר את הקלט באמצעות אורך הודעות ותדירות דפוסים דמויי קישור, ולספור כמה חיזויים הם `spam` וכמה `ham`. אלה סימנים שקל להשוות בין תקופות. קישור אינו הוכחה ל-spam, ושינוי במספר חיזויי spam אינו אומר שהמודל נעשה טוב או רע יותר.

**דוגמה:** ייתכן שהגיעו יותר הודעות פרסום ולכן גדל מספר חיזויי ה-spam. ייתכן גם שהמודל התחיל לטעות. בלי מידע נוסף שתי האפשרויות עדיין פתוחות. כשהתוויות האמינות מגיעות, אפשר להשוות ולחשב `precision` ו-`recall` עבור spam.

**שאלה ותשובה צפויה:** אם יש רק חיזויים, האם אפשר למדוד את דיוק הסיווג? לא. נדרשות תוויות אמת אמינות שמתאימות להודעות שנבדקו; לעיתים הן מגיעות באיחור או רק למדגם.

**מעבר:** כדי לקבל את הסימנים האלה אין צורך לשמור אוטומטית את כל תוכן ההודעות הפרטיות.

**מדגם עדכני מתויג:** כן, אפשר להעביר מדגם חדש שכבר מתויג דרך המודל הפעיל ולחשב precision/recall על המדגם. להעריך את אותה גרסת מודל וסף החלטה, לא לאמן על מדגם ההערכה, ולא להכליל לפרודקשן בלי דגימה מתאימה. תוויות שמגיעות באיחור מאפשרות הערכה של תחזיות שנשמרו.

## Slide 6 — Monitor Without Private Messages

**ID:** p1-05\
**Layout:** plain_takeaway\
**Minutes:** 1; **hands-on:** 0

### Student-facing content

```text
Request totals, error rates, and prediction counts.
Message-length summaries and URL-like frequencies.
Model version.
Prefer summaries over private SMS text.
```

### Embedded Hebrew notes

**משך:** דקה אחת.

**שאלה:** אילו מדדים אפשר להגדיר להודעות בלי לקרוא את גופן? לבקש שלוש הצעות לפני חשיפת פתרון.

**תשובה ואנלוגיה:** בדומה למהנדס תקשורת שלא קורא כל packet: מספר בקשות, שגיאות, זמני תגובה, אורכים וספירות תחזית מתארים דפוסים. אורך ודגל קישור מחושבים מתוך הקלט במערכת; בחינת הסיכום אינה דורשת קריאת גוף ההודעה בידי המהנדס.

**מעבר:** לפתוח metadata.csv ללא הודעות וללא אמת. את labels.csv נחשוף רק אחרי החישוב הראשון.

## Slide 7 — Lab 1: Monitor Without Reading

**ID:** p1-06\
**Layout:** lab\
**Minutes:** 11; **hands-on:** 10

### Student-facing content

```text
Calculate HTTP errors and predicted spam share.
Reveal labels separately.
Explain which evidence makes quality measurable.
Open the Lab 1 guide.
10 minutes
```

### Embedded Hebrew notes

**משך:** 11 דקות: דקה להצגה ואז עשר דקות תרגול. הצגה בדקה 6–7 של חלק 1, עבודה בדקה 7–17 וסיכום בדקה 17–18.

**מטרה:** לפתוח labs/lab1/README.md. אין צורך בגוף הודעה, בהתקנות או בשרת חי. להשאיר labels.csv סגור בתחילה.

**פעולות:** 2 דקות בחירת מדדים; 4 דקות השלמת error_rate ו־spam_rate ב־starter.py; ‏3 דקות הרצה עם ‎--with-labels; דקה בדיקה עצמית. אין שמות או הגשה.

**פתרון:** שיעור שגיאות 0%, תחזיות spam ‏50%, זמן ממוצע 55ms. אחרי תוויות: TP=2, FP=1, FN=1, TN=2; precision ו־recall ‏66.7% במדגם בלבד. הפתרונות במדריך העברי.

**בדיקת הבנה:** שיעור תחזיות spam אינו precision. אותן תחזיות מקבלות מדד איכות רק כאשר מתווספת אמת תואמת. בלי Python לחשב מהטבלה ולחשוף תוויות בדף העבודה.

**מעבר:** לסכם מה ניתן למדוד ללא אמת ומה דורש מדגם מתויג.

## Slide 8 — What Did Health Checks Miss?

**ID:** p1-07\
**Layout:** plain_takeaway\
**Minutes:** 1; **hands-on:** 0

### Student-facing content

```text
A successful request can contain a wrong prediction.
Reliable labels help reveal mistakes.
Next: what if incoming SMS patterns change?
```

### Embedded Hebrew notes

**משך:** דקה אחת; חלק 1 מסתיים אחרי 18 דקות.

**שאלה:** מה אפשר למדוד בלי תוויות? מה התווסף בהרצה השנייה?

**תשובה:** מדדי שירות, קלט וספירות תחזית זמינים בלוג. מדדי איכות דורשים תחזית ואמת לאותן דוגמאות. אפשר להעריך מודל חי עם מדגם עדכני מתויג; אין מדדי איכות מזרם לא מתויג לבדו.

**מעבר:** כעת נשווה דפוסי קלט. שינוי בנתונים אינו מבטיח ירידה באיכות.

