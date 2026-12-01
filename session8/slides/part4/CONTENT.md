# Part 4 — Production essentials

## Slide 21 — Security — Protecting Data and Applications

Minutes: 10
Layout: compare

- **Classroom** Allow one instructor IPv4 address. Use synthetic messages over HTTP.
- **Production** Use HTTPS, authentication, private workloads and controlled outbound access.

> להראות את אילוץ /32 ואת חוקי האבטחה ליציאה ולכניסה. מסר נשלח לכיתה ב־HTTP ולכן כל ההדגמות סינתטיות. לדון בהבדל בין הצפנה בתעבורה לבין הרשאה למשתמש. בזמן חיזוי האפליקציה מדפיסה את גרסת המודל ואינה מוסיפה את גוף ההודעה ללוג.

## Slide 22 — Cloud Costs — What Are We Paying For?

Minutes: 10
Layout: opening

- **Four-hour US East example** About $0.20 for baseline Fargate, load balancer hours and three public IPv4 addresses.
- **Additional charges** Storage, requests, logs, alarms, capacity and traffic.

> לכתוב את שלושת הרכיבים: כ־0.049 דולר למשימה, כ־0.090 לשעות ALB וכ־0.060 לכתובות IPv4. זהו אומדן חלקי בהנחות המפורטות ב־ARCHITECTURE.md. לבדוק עלות לאזור ולזמן ההוראה בפועל. לסיים בהסבר על פירוק תחילה של תשתית ההגשה ואחר כך של מאגרי הקורס.

## Slide 23 — Monitoring, Failure and Rollback

Minutes: 12
Layout: plain

- Check target health, errors and the running model version.
- Restore the previous image digest through Terraform.
- Repeat the same smoke checks against the restored release.

> לקשר בין אות לתגובה: יעד לא בריא מצדיק בדיקת תהליך, פורט וכללי אבטחה. אם התקלה התחילה לאחר שחרור, חוזרים ל־digest ידוע באמצעות אותו בעל מצב, Terraform. להציג את החזרה המקומית v1 → v2 → v1 כשאין ענן מאושר. אפשר לתת לכיתה להציע את בדיקת האימות הראשונה.

## Slide 24 — From MLOps to LLMOps (optional)

Minutes: 3
Layout: compare

- **SMS classifier** Record the model version, dataset hash and labeled evaluation.
- **Language model** Also record the prompt version, model settings and evaluation examples.

> לקשור את תיעוד הגרסה לשירות שמייצר טקסט: שינוי הנחיה עשוי לשנות תשובה גם אם מודל הבסיס קבוע. לשמור דוגמאות הערכה ולהריץ אותן מחדש בעת שינוי. אם מדלגים על השקף, להשתמש בשלוש הדקות להשוואת התוצאות אחרי החזרת הגרסה.
