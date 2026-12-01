# Part 5 — Final project demonstration

## Slide 25 — The Complete MLOps Project

Minutes: 5
Layout: compare

- **Before a release** Match the dataset, training run, approved model and tested image.
- **After a release** Match the running version to its record and inspect service health.

> לבקש מהכיתה רק לעקוב בזמן שהמנחה מוצא את רשומת המודל בתיקיית approved ואת גיבוב הקובץ. לקשור את הבדיקה לפלט /version. להסביר אילו ראיות נוצרו במעבדה המקומית ואילו תלויות בפרסום ל־AWS. כך אפשר לבצע את הסיכום גם כשהרשת אינה זמינה.

## Slide 26 — Live End-to-End Demonstration

Minutes: 15
Layout: plain

- Compare v1 and v2, then inspect the CI result.
- Send synthetic ham and spam. Check the running version.
- Restore v1 and repeat the checks.

> לעבור על history של המודל ואז להציג את תוצאת ה־CI השמורה ממפגש 6. להריץ את הדגמת שתי התמונות המאושרות לפי demo-runbook.md. עם סביבת AWS שאושרה מראש אפשר לשלוח את אותן הבקשות דרך ה־ALB. לסיים באימות שמזהה המודל שהוחזר תואם ל־v1.

## Slide 27 — Model Degradation and Retraining Decisions

Minutes: 10
Layout: compare

- **Reference batch** 20 of 200 synthetic messages contain a URL-like pattern.
- **Current batch** 140 of 200. Check trusted labels before judging prediction quality.

> לפתוח את הדוח השמור של Lab 4. בשתי הקבוצות אורך ממוצע של כ־75.7 תווים, אך שיעור הדפוס דמוי הקישור עלה מ־10% ל־70%. אפשר להזמין הצעה אחת לנתון שחסר. התשובה היא תוויות אמת מותאמות לתחזיות. לאחר קבלתן נבדוק precision ו־recall. החלטה לאמן מועמד דורשת עדיין בדיקה ואישור נפרדים לפני שחרור.

## Slide 28 — What We Learned Throughout the Course

Minutes: 5
Layout: plain

- Trace one prediction to an approved model and its training data.
- Recover a known release when service checks fail.
- Use labeled evidence to decide what to train next.

> לחזור להודעה הראשונה ולענות על שאלת הפתיחה בעזרת /version, המניפסט ונתוני האימון. להזכיר את סדר הפעולות בתרחיש תקלה ואת ההבדל בין זמינות לאיכות. לסגור את השירות המקומי ולהציג את פעולת הניקוי הדרושה בענן רק אם הוקמה סביבה באישור.
