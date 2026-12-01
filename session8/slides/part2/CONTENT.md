# Part 2 — AWS services we actually need

## Slide 5 — AWS Basics — Regions and Services

Minutes: 5
Layout: compare

- **Region** A geographic area where we store the model and run the SMS service.
- **Availability Zone** An isolated location within that Region. Our design uses two zones.

> לפתוח בבחירת אזור אחד לתרגול. בקובצי הרשת מוצאים שתי Availability Zones באותו אזור. להציג במסוף רק אם יש סביבת הדגמה מאושרת, או להראות את ההגדרה המקומית. שינוי אזור במסוף משנה את רשימת המשאבים שנראה. כעת נברר מי רשאי לפעול שם.

## Slide 6 — IAM — Identities, Roles and Permissions

Minutes: 10
Layout: plain

- The publisher role can push an SMS image to ECR.
- The execution role pulls that image and writes logs.
- The app reads its model from disk.

> להגדיר IAM כמנגנון שבודק מי מבקש פעולה ועל איזה משאב. להשוות את מדיניות המפרסם ב־bootstrap למדיניות הביצוע ב־service. ה־task role מיועד לקוד האפליקציה ואינו מקבל הרשאות AWS. המודל כבר ארוז ולכן אין צורך לגשת לדלי בזמן החיזוי.

## Slide 7 — S3 — Object Storage

Minutes: 8
Layout: opening

- **Bucket** A private container for our training data and approved model files.
- **Object key** The name used to retrieve one stored file.

> לפתוח את archive-artifacts.sh ולהראות כיצד נבחרים מפתחות האובייקטים. הדלי הוא מעטפת ההרשאות והאחסון, והמפתח מצביע על הקובץ הרצוי. לא להציג הודעות מהנתונים. להדגים כיצד אפשר לתאר את תוכן הדלי לפי מפתחות בלבד.

## Slide 8 — S3 — Data and Model Versioning

Minutes: 5
Layout: compare

- **Version ID** Which upload of this object key did we use?
- **SHA-256** Do these dataset or model bytes match our release record?

> להסביר שכתיבה חוזרת לאותו מפתח בדלי עם versioning שומרת גרסה נוספת. ה־VersionId ניתן על ידי S3 והגיבוב מחושב מן הבתים. לעיין במניפסט מקומי ולהצביע על dataset_sha256 ועל model_sha256. את מזהה ההעלאה נקבל רק לאחר העלאה מאושרת.

## Slide 9 — ECR — Container Registry

Minutes: 7
Layout: compare

- **Release tag** A readable name for the image we published.
- **Image digest** The content identifier Terraform uses to select the exact image for ECS.

> ECR מחזיק שכבות של תמונות ואת המניפסט שלהן. להראות את הגדרת המאגר עם תגיות בלתי ניתנות לשינוי, ואת החיבור בעזרת סימן @ בהגדרת המשימה. להבדיל בין גיבוב קובץ המודל לבין מזהה תמונת הקונטיינר כולה. עוברים כעת למי שמפעיל אותה.

## Slide 10 — ECS — Container Orchestration

Minutes: 8
Layout: opening

- **Task definition** A recipe for the SMS container, image, port, memory and roles.
- **Service** Keeps one copy of that task running.

> לעבור על שתי ההגדרות ב־ecs.tf. ה־cluster מארגן משימות ושירותים, ה־task definition מתאר מה להריץ, וה־service מבקש מספר עותקים. אם משימה נעצרת, ECS יכול להחליף אותה. עדכון גרסה יוצר תיאור משימה חדש.

## Slide 11 — Fargate — Serverless Compute

Minutes: 7
Layout: opening

- **One SMS task** 0.25 vCPU and 0.5 GB of memory.
- **AWS runs the hosts** Our task receives a network interface and starts the container.

> להבחין בין תזמון המשימה ב־ECS לבין משאבי העיבוד שמספק Fargate. להראות את cpu = 256 ואת memory = 512 בתיאור המשימה. למנחה יש אחריות לבחירת המידות, לתמונה ולכללי הרשת. אין צורך להקים שרת או לעדכן מערכת הפעלה של שרת.

## Slide 12 — CloudWatch — Logs and Metrics

Minutes: 7
Layout: compare

- **Logs** The app records the model version when it serves a prediction.
- **Metrics** Target errors, response time and task CPU help us investigate a slow API.

> להשוות בין שורת הלוג של main.py למדד שנצבר לאורך זמן. המדדים מגיעים מ־ALB ומ־ECS. בקובץ cloudwatch.tf האזעקה סופרת שגיאות 5xx מהיעד, והלוגים נשמרים שבעה ימים. אין כתובת דוא״ל לקבלת התראה. איכות חיזוי תיבדק מאוחר יותר בעזרת תוויות.

## Slide 13 — SageMaker AI — Managed Machine Learning

Minutes: 5
Layout: plain

- A managed training job could run our experiment.
- A managed endpoint could host an approved model.
- Today we train locally and serve with ECS.

> להציג שתי נקודות החלפה אפשריות במחזור החיים. אם המאמץ התפעולי סביב אימונים יגדל, אפשר לשקול עבודת אימון מנוהלת. אם נחליף גם את שכבת השירות אפשר לבחור endpoint מנוהל. בשיעור זה מסתכלים על השירות בלבד וההשוואה אינה דורשת הקמה של משאב.

## Slide 14 — How the Services Work Together

Minutes: 3
Layout: plain

- Keep the training files in S3.
- Publish the packaged model to ECR.
- Serve with ECS on Fargate and inspect operational signals in CloudWatch.

> לעקוב אחרי שלושת הפעלים: שומרים, מפרסמים, משרתים. אפשר להזמין משתתף לציין היכן ימוקם קובץ הנתונים ולהשלים מיד את ההסבר. בתום החלק לצאת להפסקה בת עשר דקות. בחזרה נתחיל ממודל שכבר עבר בדיקה.
