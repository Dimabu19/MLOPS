# Part 3 — One AWS reference architecture

## Slide 15 — Preparing Data and Model Artifacts

Minutes: 10
Layout: diagram
Diagram: architecture-1

- Keep the fitted vocabulary and classifier together. Record the dataset and model hashes.

> לפתוח את model-comparison.json ולהראות 5,574 שורות מקור ו־5,159 הודעות ייחודיות. לאחר הפיצול מתאימים את אוצר המילים רק על נתוני האימון. ההשוואה מבוססת על validation. ב־v2 התקבלו precision של 0.978 ו־recall של 0.9271 עבור spam. הנתונים השמורים למבחן הסופי נשארים סגורים.

## Slide 16 — Packaging Our ML Application

Minutes: 10
Layout: diagram
Diagram: architecture-2

- The image carries FastAPI and the reviewed model. The running app loads the model from disk.

> להצביע על ההתפצלות בתרשים. עותק נשמר ב־S3, ועותק מאושר מאותו מקור מוכנס לתמונה המקומית. לפתוח את Dockerfile ולהראות את הוראות COPY ואת בדיקת הגיבוב בזמן טעינת השירות. להריץ או להציג תוצאות של check-image.sh עבור אחת הגרסאות.

## Slide 17 — GitHub Actions and ECR Integration

Minutes: 10
Layout: diagram
Diagram: architecture-3

- After tests pass, an instructor can start publication. GitHub obtains temporary AWS credentials through OIDC.

> לפתוח את קובץ ה־workflow ולעבור מ־check אל publish. העבודה השנייה מופעלת ידנית בענף הראשי, לאחר הצלחת הבדיקות. בהרצה של evidence.py ci אפשר להראות את הישגי מפגש 6: בבדיקה שנכשלה שלב בניית התמונה דולג. הראיה שייכת למפגש הקודם. בפרסום עתידי נרשום digest ממשי מ־ECR.

## Slide 18 — Deploying FastAPI to ECS/Fargate

Minutes: 15
Layout: diagram
Diagram: architecture-4

- Terraform selects the digest. Security groups admit the instructor at the load balancer and forward to port 8000.

> להראות ב־network.tf רשת VPC ושתי רשתות משנה ציבוריות בשני אזורי זמינות. ה־ALB פונה לכתובת הפרטית של המשימה. כלל האבטחה של המשימה מקבל בקשות רק מקבוצת האבטחה של ה־ALB. כתובת ה־IP הציבורית של המשימה מאפשרת יציאה למשיכת התמונה. הציגו את בדיקת /health בקבוצת היעד ובדקו את מסלול הגרסה ב־rollout.sh.

## Slide 19 — Testing and Monitoring Our Cloud API

Minutes: 15
Layout: diagram
Diagram: architecture-5

- Check /health, /version and both synthetic labels. A blank message should return 422.

> להפעיל smoke.py על כתובת שאושרה, או להשתמש בשתי התמונות שנבדקו מקומית. להראות את קוד ההחזרה, הגרסה, ותחזית אחת מכל מחלקה. לאחר מכן לעקוב אחר observe.sh ולזהות את יעד ה־ALB, קבוצת הלוגים ואזעקת 5xx. שגיאת קלט 422 אינה שגיאת שרת.

## Slide 20 — The Complete AWS Architecture

Minutes: 5
Layout: diagram
Diagram: architecture-6

- Review input changes offline using separate synthetic batches.

> לסכם לאורך שלושה מסלולים: פרסום מודל, בקשת חיזוי ותחקור. אפשר לבקש ממשתתף להסביר מה יקרה אם מאגר S3 לא יהיה זמין בזמן שהשירות כבר רץ. התמונה כוללת את המודל. חלונות Evidently נבנו בנפרד ואין חץ מלוגי השירות אליהם. לצאת להפסקה של עשר דקות.
