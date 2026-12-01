# אבחון תוך כדי הדגמה

הריצו את הפקודות מהשורש `MLOPS/`. הקציבו עד דקה לאבחון מול הכיתה. אפשר להשלים את ההדגמה בזמן המתוכנן בעזרת [הראיות המקומיות](../evidence/). התקלות הקשורות ל־AWS להלן הן תרחישי הפעלה צפויים. לא בוצעה פריסה בחשבון בזמן הכנת השיעור.

| סימן | בדיקה ופעולה | מה מציגים בינתיים |
|---|---|---|
| `ModuleNotFoundError` או pickle לא תואם | בדקו `python --version` ו־`python -m pip check` בתוך `session8/.venv`. התקינו מהמפרט המתאים ל־Python 3.10. בחרו מחדש release מקומי מאושר. | המניפסט מציג את גרסאות sklearn, numpy ו־joblib. |
| checksum שגוי או `bundle/manifest.json` חסר | הריצו `python session8/scripts/approve.py v1`. השוו SHA עם `sha256sum session8/app/approved/v1/model.joblib`. אם הקובץ המאושר השתנה, שחזרו עותק מוכר מהמאגר. | קבלת הגרסה והסבר על מקור אמון; אין לטעון joblib שהתקבל ממקור לא מוכר. |
| מדדים חוזרים אבל קובץ חדש מקבל hash שונה | הסתכלו על חלוקת הדאטה, הפרמטרים, גרסאות הספריות ומדדי ה־validation. serialization יכולה להשתנות בין תהליכים. שחרור קיים ממשיך להתייחס ל־bytes שנבדקו. | [השוואה שמורה](../evidence/model-comparison.json). |
| 422 בבקשה תקינה לכאורה | בדקו JSON עם שדה `message`, ערך טקסט שאינו ריק לאחר חיתוך רווחים ועד 2,048 תווים. גוף השגיאה מושמט לטובת הודעה בטוחה. | דוגמת ה־curl שבמסמך ההרצה. |
| שרת אחר מאזין ב־18080 | הריצו `python session8/scripts/rehearse.py --port 18081`. לדמו הידני עצרו רק תהליך שלכם. | השוו model_version ו־model_sha256 בתמליל שלוש ההרצות. |
| Docker מחזיר permission denied או אינו זמין | בדקו `docker version`, שה־daemon פעיל ושחשבון המרצה מורשה להשתמש בו. בחזרת הבנייה הראשונה התקבל reset בזמן ש־Uvicorn עלה; הסקריפט מנסה שוב לזמן מוגבל. בכשל מתמשך בדקו startup ובחירת bundle. | דמו Uvicorn מקומי או [שתי תמונות שנבדקו](../evidence/docker.json). |
| Terraform init אינו מצליח להוריד ספק | השוו גרסה ו־lockfile, גישה ל־registry או mirror ומערכת הפעלה. ב־sandbox שאוסר socket מקומי ייתכן כשל plugin handshake גם כאשר הקובץ תקין. הרצה מקומית מורשית פתרה זאת בחזרה. | קוד HCL ותוצאות 7 mock plans. |
| S3 VersionId חסר או 404 בדלי חדש | בדקו חשבון ו־region, את `get-bucket-versioning` ואת זמן ההפעלה הראשונית. המתינו להתפשטות ורק אז חזרו על ההעלאה. שחרור שלם מזוהה בקבלה שנכתבת אחרונה. | עקבו ב־`archive-artifacts.sh` אחר שלוש התלויות. |
| CI ירוק אבל אין תמונה | בדקו ענף, אירוע ידני, job publish והאם קיים immutable tag לאותה רוויזיה. ב־AccessDenied בדקו audience, subject, הרשאות לפרויקט ו־id-token: write. | הרצת CI קודמת מראה בנייה/דילוג; ההרצה המקומית מספקת תוצאת מפגש 8. |
| `ImageNotFound` או CannotPullContainerError | השוו region, כתובת ECR ו־digest. בדקו execution role, יציאה דרך ה־IGW, public IP ו־TCP 443. אל תנסו tag כמו latest במקום digest. | פתחו את `ecs.tf` ואת אימות `data.aws_ecr_image.approved`. |
| שירות אינו מגיע ליציבות או ALB מחזיר 503 | בדקו ECS → service events/stopped reason, target group → Health, port 8000, `/health`, target type ip וכללי ALB→task. בדקו אם המשימה הופסקה מחוסר זיכרון. | `bash session8/scripts/observe.sh` בסביבה מאושרת, או הדמו המקומי. |
| הדפדפן ממתין ללא תשובה | ודאו שאתם ברשת בעלת ה־/32 שהוגדר ושה־URL מתחיל ב־HTTP. DNS של ALB שנמחק והוקם מחדש עשוי להשתנות. בדקו את output העדכני. | `smoke.py` מול loopback. |
| אין נקודות בגרף או מצב INSUFFICIENT_DATA | בחרו region, טווח זמן, namespace וממדים נכונים. שלחו דוגמאות סינתטיות מאושרות ותנו זמן לדיווח. בדקו log retention, execution role ויעד בריא. 422 אינו 5XX. | שורת ה־logger בקוד והגדרת ה־alarm. |
| v1 ו־v2 נותנות אותן שתי תוויות | זו תוצאה תקינה לדוגמאות שנבחרו. אמתו hash מול הקבלה, source revision ו־task definition. שום דוגמה יחידה אינה מודדת recall. | טבלת validation משווה מדגם גדול יותר. |
| נצפה שינוי ב־URL-like | בדקו חתך זמן ואופן יצירת הדגל. בלי התאמה לתוויות אין מדד ירידה באיכות. רשמו איזה מדגם מורשה צריך להשיג לפני retraining. | [טבלת התכונות](../evidence/drift-summary.json). |
| cleanup נעצר או אחד ה־states חסר | עצרו, אמתו project/account/region וגיבוי state. בדקו משימות, ALB, VPC ו־log group עם תגיות הפרויקט. שחזרו את ה־state המקורי, פתרו תלות והריצו שוב עם אישור. אל תרוקנו ידנית דלי שאינו מזוהה ומאושר. | תכנית שני השורשים והמלאי שבמסמך ההרצה. |
