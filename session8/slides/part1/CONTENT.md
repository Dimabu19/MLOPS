# Part 1 — Reconnect the lifecycle

## Slide 1 — From Local ML to the Cloud

Minutes: 3
Layout: opening

- **Our question** Which release answered this SMS?
- **Today’s goal** Follow one prediction back to the code, model and data that produced it.

> לפתוח בהצגת הודעת ה־ham הסינתטית שבקובץ smoke.py. להזכיר שהמסווג כבר ענה על בקשות במפגשים הקודמים. היום נלמד לעקוב מתשובת השירות אל קובץ המודל והנתונים. ההדגמה בידי המנחה וניתן לעקוב גם ללא חשבון ענן.

## Slide 2 — What We Have Built

Minutes: 5
Layout: plain

- A labeled SMS dataset and a fitted text classifier.
- A FastAPI service, a Docker image and API tests.
- An Evidently report comparing two batches of messages.

> לעבור בין הקבצים של מפגש 2, האימון במפגש 4, ה־API במפגש 6 והדוח השמור של מפגש 7. להציג שמות קבצים ותוויות בלבד. להדגיש שקובץ המודל כולל גם את אוצר המילים של TF-IDF. להחזיר את הכיתה לשאלה כיצד מחברים את הרכיבים.

## Slide 3 — The Complete ML Lifecycle

Minutes: 8
Layout: diagram
Diagram: lifecycle

- Review labeled evidence before starting the next training run.

> לעקוב לאורך התרשים עם הודעה סינתטית אחת. האימון יוצר מועמד, בדיקה ותיעוד מאפשרים החלטת שחרור, והחיזוי מתבצע כבר בשירות. לאחר השחרור אוספים בנפרד ראיות על הקלט ועל איכות התחזיות. להצביע על החץ החוזר רק לאחר שיש בסיס להחלטה על אימון נוסף.

## Slide 4 — Why Do We Need the Cloud?

Minutes: 4
Layout: compare

- **On the instructor’s laptop** Closing the laptop ends the demonstration.
- **At a shared address** A replacement container can answer at the same address.

> להזמין תשובה קצרה אחת על מה קורה כשמחשבו של המנחה נסגר. אם אין תשובה, להסביר בעצמנו שהשירות צריך להמשיך לקבל בקשות גם לאחר החלפת קונטיינר. הכתובת היציבה נשמרת במהלך חיי השירות. לעבור לבחירת המקום שבו השירות יפעל.
