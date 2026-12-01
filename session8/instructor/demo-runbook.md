# מסלול הדגמה למרצה

כל פקודה מתחילה בשורש המאגר `MLOPS/`, ב־Bash בלינוקס, עם סביבת Python פעילה לפי [רשימת ההכנה](preparation-checklist.md). השתמשו רק בהודעות הסינתטיות של `smoke.py`. יש שני מסלולים לאותה הדגמה: הרצה מקומית שאומתה, וענן בחשבון ייעודי לאחר אישור. התוצאות המקומיות נשמרו ב־[תיקיית הראיות](../evidence/). השעות במסמך המרצה כוללות את הדמו. אם משאב אינו מוכן לאחר דקה של אבחון, עוברים לחלופה באותו חלון זמן.

## 1 · חזרה לנתונים ולהיסטוריה · שקפים 1–4

**נקודת מוצא ומטרה.** צריך רק Python 3 ואת המאגר. פתחו את קובץ המצגת ואת התרשים הראשון. עקבו מהודעה לדאטה בלי להציג הודעות מתוך הקורפוס.

```bash
python3 session8/scripts/evidence.py dataset
python3 session8/scripts/evidence.py ci
```

הפקודה הראשונה מחשבת ספירה ו־SHA-256 מהקובץ בפועל. בהדגמה נצפו 5,574 שורות, 4,827 ham ו־747 spam ו־hash המתחיל ב־`7d039a24`. השנייה קוראת רשומות GitHub אמיתיות שנשמרו מ־Session 6. הרצה מספר 1 עברה בדיקות ובנייה. בהרצה מספר 3 הבדיקות נכשלו והבנייה דולגה. הראו את ה־commit לצד כל תוצאה. אם אין Python פתחו את הקבצים הבאים בעורך. התרגיל הוא לקרוא את השורה האחרונה שהצליחה. [היסטוריית CI שמורה](../evidence/prior-ci.json) · [קבלת baseline](../app/approved/v1/manifest.json)

## 2 · סיור בשירותים · שקפים 5–14

אפשר להעביר את כל הסיור עם Terraform והראיות המקומיות. אם סביבה שהוקמה באישור כבר פעילה, השתמשו בעמודת הניווט. מיקומי המסכים משוערים ותלויים בגרסת ה־Console. בהיעדר הרשאה או נתונים עוברים מיד לקובץ המצוין.

| שקף ושירות | מה להראות ב־Console | מה לבדוק מקומית ומה לומר |
|---|---|---|
| 5 · Region ו־AZ | בורר Region, ואז VPC → Subnets → Availability Zone | ב־`service/network.tf` שני subnets מקבלים שני AZs. יש להתאים לאזור של התמונה. |
| 6 · IAM | IAM → Roles → role של הפרויקט → Trust relationships / Permissions | ב־`bootstrap/iam.tf` ה־subject קובע מיהו המפרסם; ב־`service/iam.tf` ההרשאות של מי שמושך image ושולח logs שונות מאלו של האפליקציה. |
| 7–8 · S3 | S3 → Buckets → דלי הכיתה → Permissions, Properties וב־Objects הפעילו Show versions | פתחו `bootstrap/main.tf` ואת `archive-artifacts.sh`. עקבו אחרי key, VersionId, checksum. הדגימו רק מטא־נתונים. |
| 9 · ECR | ECR → Private registry → Repositories → מאגר הכיתה → Images | השוו תג שכולל Git SHA ל־digest. מקומית פתחו `evidence/docker.json` והסבירו את ההבדל בין image ID מקומי ל־manifest digest מהמאגר. |
| 10 · ECS | ECS → Clusters → השירות → Deployments, Tasks ו־Task definition | ב־`service/ecs.tf` עקבו מ־service ל־task definition ולתמונה. צפו למשימה אחת במצב יציב. |
| 11 · Fargate | בדף Task ראו Launch type, CPU, memory ו־Networking | אותו קובץ מגדיר FARGATE, רבע vCPU וחצי GB. ב־`network.tf` עקבו מה־ENI לנתיב יציאה. |
| 12 · CloudWatch | CloudWatch → Log groups → לוג הקורס; Alarms; Metrics → ApplicationELB, ECS | ב־`cloudwatch.tf` שבעה ימי שמירה ו־alarm ל־target 5XX. בוחרים TargetResponseTime, וב־ECS את CPUUtilization/MemoryUtilization לפי cluster ושירות. |
| 13 · SageMaker AI | אפשר לפתוח את מסך ההסבר על Training jobs ו־Endpoints או את התיעוד המקומשר | המרצה מצביע על שלב אימון או הגשה שאפשר להחליף. אין job, endpoint או Model Monitor במסלול זה. |
| 14 · חיבור | עברו מהמאגר אל השירות ואל לוג הגרסה | פתחו את תרשים הארכיטקטורה וחזרו על מי שומר, מי מושך ומי מנטר. |

## 3 · הכנת המודל ו־MLflow · שקף 15, חזרה בשקף 25

**נקודת מוצא.** בסביבה מותקנות תלויות `requirements-lab.txt`; ההדגמה עובדת גם עם פלט שמור. התחילו בהשוואה ל־manifest המאושר. הפעילו מעקב מקומי מתוך תיקיית העבודה כך שגם backend הניסויים נשאר בשטח הדמו.

```bash
mkdir -p session8/.work
(cd session8/.work && python ../scripts/train.py --mlflow)
python -m json.tool session8/.work/comparison.json
python -m json.tool session8/app/approved/v2/manifest.json
```

הקוד בודק את hash הקורפוס, מנרמל טקסט לצורך זיהוי כפילויות, שומר דוגמה אחת לכל מפתח ומפצל לפי התווית. ההתאמה של TF-IDF מבוצעת רק על שורות האימון. בחרו בעיניים את ה־recall הגבוה בין ה־challengers שעברו את רצפת ה־precision. במחשב החזרה נצפו שלוש ריצות MLflow שהסתיימו, פיצול 3,611/774/774 ובחירת alpha=0.1. אימון חוזר יכול לשחזר מדדים ותכונות אך ליצור serialization שונה. ממשיכים לארוז את העותק המאושר עם ה־hash שלו.

לממשק המקומי פתחו טרמינל שני עם אותה סביבה. הפקודה הבאה מריצה שירות על loopback. פתחו `http://127.0.0.1:5000`, בחרו `session8_sms` והשוו את שלוש הריצות האחרונות. כל אימון מוסיף שלוש ריצות להיסטוריה. עצרו ב־Ctrl+C. אם ה־UI לא זמין, פתחו את הרשומות השמורות עם run IDs. [ריצות MLflow](../evidence/mlflow-runs.json) · [מדדי המועמדים](../evidence/model-comparison.json)

```bash
(cd session8/.work && mlflow ui --backend-store-uri "sqlite:///$(pwd)/mlflow.db" --host 127.0.0.1 --port 5000)
```

## 4 · בדיקה, בניית תמונה והגשה מקומית · שקפים 16–17 ו־19

**נקודת מוצא.** שני מודלים מאושרים נמצאים במאגר. הקוד בודק את ה־hash לפני הטעינה. ה־Docker daemon מקומי ופועל. השתמשו תחילה בגרסה אחת כדי להראות מה משתנה.

```bash
python session8/scripts/approve.py v1
python -m pytest -q session8/app
bash session8/scripts/check-image.sh v1
python3 session8/scripts/evidence.py ci
```

`approve.py` בוחר קבלה שאושרה מראש ומעתיק את הזוג לתיקיית ה־build. `check-image.sh` מריץ מחדש את בדיקות ה־API, יוצר image ל־linux/amd64, מפעיל קונטיינר זמני על loopback ומאמת את הגרסה ואת חתימות הקבצים. נצפו 8 בדיקות שעברו, `health=200`, דוגמת ham שסווגה ham, דוגמת spam שסווגה spam ו־422 עבור הודעה ריקה. כשל לפני smoke דורש בדיקת hash, תלויות ו־Docker. הקונטיינר הזמני נסגר בסיום. ללא Docker הריצו את המסלול הבא או קראו את הפלט השמור. [בדיקות Docker](../evidence/docker.json) · [פלט HTTP](../evidence/local-http.txt)

**בדיקה ידנית עם שני טרמינלים.** בראשון בחרו v1 והפעילו Uvicorn. בשני הריצו את קבוצת ה־smoke או רק בקשה בודדת. הצביעו בחלון הראשון על `prediction_served model_version=v1`; הבקשה עצמה אינה נרשמת. עצרו את השרת ב־Ctrl+C.

```bash
python session8/scripts/approve.py v1
(cd session8/app && python -m uvicorn main:app --host 127.0.0.1 --port 8000 --no-access-log)
```

```bash
python session8/scripts/smoke.py http://127.0.0.1:8000 --version v1
curl -sS http://127.0.0.1:8000/version
curl -sS -H 'Content-Type: application/json' -d '{"message":"Can we meet in the classroom at five today?"}' http://127.0.0.1:8000/predict
```

## 5 · הקמה ופרסום בענן, רק לאחר אישור · הכנה לשקפים 7–19

**הכנה מחוץ לזמן השיעור.** עובד/ת עם פרופיל AWS מורשה לחשבון כיתה ייעודי, ענף ורוויזיה שמכילים את קובצי השחרור ב־Git, AWS CLI v2, Terraform, Linux עם `flock`, Docker, `jq` ו־`curl`. יש לבדוק את העלויות, ה־Region, ה־CIDR ואת הרשאות יצירת הרשת, IAM ו־PassRole מראש. בחרו בהתקנה מקומית של Terraform וב־default workspace. שני קובצי state מקומיים נדרשים עד אחרי הניקוי. בחזרה שנערכה כאן לא בוצעו פקודות AWS, לא נוצרו משאבים ולא הופעל workflow מרוחק.

**א. Bootstrap.** העתיקו קובצי דוגמה רק בהקמה ראשונה. החליפו את מספר החשבון ואת כתובת ה־TEST-NET שבקבצים בערכי הכיתה. אל תכניסו credentials לתוך tfvars. אין להשתמש ב־0.0.0.0/0. בחרו שם פרויקט ייחודי לחשבון ולאזור. שמרו מקומית את תוכנית השינויים ואת פלט ה־bootstrap.

```bash
export AWS_PROFILE=classroom
boot=session8/terraform/bootstrap
svc=session8/terraform/service
cp -n "$boot/terraform.tfvars.example" "$boot/terraform.tfvars"
cp -n "$svc/terraform.tfvars.example" "$svc/terraform.tfvars"
${EDITOR:-vi} "$boot/terraform.tfvars" "$svc/terraform.tfvars"
terraform -chdir="$boot" init -lockfile=readonly
terraform -chdir="$boot" workspace show
terraform -chdir="$boot" validate
terraform -chdir="$boot" plan
```

בדקו שהחשבון והאזור תואמים לאישור ושבתכנית מופיעים דלי פרטי עם versioning ומאגר ECR. רק אחרי אישור ליצירה מריצים את הפקודה הבאה, בודקים שוב את התכנית המוצגת ועונים `yes`. בשלב זה טרם קיימים ALB ומשימה. לאחר הפעלה ראשונה של S3 Versioning המתינו 15 דקות לפני הכתיבה הראשונה. [פרטי ארכיטקטורה ומחיר](../ARCHITECTURE.md)

```bash
terraform -chdir="$boot" apply
export AWS_REGION="$(terraform -chdir="$boot" output -raw aws_region)"
bucket=$(terraform -chdir="$boot" output -raw bucket_name)
repo=$(terraform -chdir="$boot" output -raw repository_name)
account=$(terraform -chdir="$boot" output -raw aws_account_id)
aws sts get-caller-identity --query Account --output text
aws s3api get-bucket-versioning --bucket "$bucket" --expected-bucket-owner "$account"
```

**ב. ארכיון מאושר.** כאשר `Status` הוא `Enabled` והחשבון תואם, העלו את הקורפוס הציבורי ואת שני המודלים אל הדלי הפרטי. הפלט הצפוי של כל העלאה הוא JSON עם bucket, key ו־VersionId של הקבלה האחרונה. השתמשו ב־VersionId כדי להציג את רשומת הקשר המדויקת. אפשר לחזור על הפעולה; S3 עשוי ליצור גרסאות חדשות שיישארו עד הניקוי.

```bash
mkdir -p session8/.work
bash session8/scripts/archive-artifacts.sh v1 > session8/.work/archive-v1.json
bash session8/scripts/archive-artifacts.sh v2 > session8/.work/archive-v2.json
key=$(jq -er .receipt.key session8/.work/archive-v1.json)
vid=$(jq -er .receipt.version_id session8/.work/archive-v1.json)
aws s3api get-object --bucket "$bucket" --key "$key" --version-id "$vid" --expected-bucket-owner "$account" session8/.work/receipt-v1.json
jq '{model_version,source_revision,image_tag,dataset,model,manifest}' session8/.work/receipt-v1.json
```

**ג. פרסום תמונות.** בחרו באחת משתי דרכי הפרסום. בדרך המקומית עובדים מאותה רוויזיה נקייה ומאושרת. הסקריפט מאמת את מספר החשבון, בונה ובודק לפני העלאה ראשונה ומחזיר digest. אם תג immutable כבר קיים, מתקבל ה־digest הקיים. לא ייווצר שירות ECS בשלב זה.

```bash
bash session8/scripts/publish-image.sh v1
bash session8/scripts/publish-image.sh v2
```

בדרך של GitHub הגדירו מראש OIDC provider קיים בחשבון. הגדירו ב־bootstrap את `github_oidc_subject` ל־subject המדויק של main, כולל מזהים immutable אם נדרשים במאגר. לאחר apply מאושר, קחו את הערכים מהפלט. ב־GitHub → Settings → Secrets and variables → Actions → Variables הגדירו `S8_AWS_REGION`, `S8_ECR_URL` ו־`S8_PUBLISHER_ROLE`. ב־Actions → Session 8 SMS releases → Run workflow בחרו main ו־v1 ואז v2. צפו שמטריצת הבדיקות תצליח לפני publish וש־Job summary יכיל digest. התפקיד מוגבל ל־ECR; ההרשאה לפריסה נשארת אצל מפעיל Terraform. ההרצה ב־GitHub זמינה רק לאחר שהקבצים מגיעים למאגר המרוחק ובעל החשבון מאשר פרסום.

**ד. זיהוי שתי גרסאות לפריסה/שחזור.** מאותה רוויזיה שבה פורסמו התמונות, שמרו את ה־digests לפני התחלת ההחלפות. אם GitHub פרסם, ודאו שה־commit המקומי שווה ל־head SHA של הריצה. אימות תוצאה ריקה או `None` הוא סיבה לעצור ולבדוק את התג וה־Region.

```bash
revision=$(git rev-parse HEAD)
digest_for() {
  aws ecr describe-images --registry-id "$account" --repository-name "$repo" \
    --image-ids "imageTag=$1-$revision" --query 'imageDetails[0].imageDigest' --output text
}
v1_digest=$(digest_for v1)
v2_digest=$(digest_for v2)
printf '%s\n' "$v1_digest" "$v2_digest"
```

## 6 · פריסה, אימות ושחזור · שקפים 18–23

**רק בסביבה מאושרת.** התחילו מ־v1. סקריפט rollout בודק שה־digest קיים במאגר הנכון, מציג Terraform plan ומבקש להקליד `deploy` לפני ביצועו. רשת, ALB, task definition, service וניטור שייכים לאותו service state. ה־cluster וה־target group שייכים לשיעור הזה. הקמתם אורכת זמן; הכינו מראש.

```bash
bash session8/scripts/rollout.sh "$v1_digest"
api=$(terraform -chdir="$svc" output -raw api_url)
python session8/scripts/smoke.py "$api" --version v1 --source-revision "$revision"
bash session8/scripts/observe.sh
```

**פלט צפוי בענן.** `desired=running=1`, יעד healthy בפורט 8000, /version תואם לקבלת v1, שתי הדוגמאות חוזרות עם 200 והריקה עם 422. ב־observe נראים מצב פריסת ECS, סיבת בריאות יעד אם ישנה, מצב alarm ולוגים מעשר הדקות האחרונות. חפשו `prediction_served` וגרסה. ALB עם יעד לא בריא או timeout מצדיקים מעבר ל[טיפול בתקלות](troubleshooting.md). בענן לא נצפתה תוצאה בשלב ההכנה הזה.

**עדכון וחזרה.** שמרו את v1 ב־ECR. בדקו בכל סבב גם את זהות המודל וגם את התשובות. החזרה מתבצעת דרך אותו Terraform ובאותו סקריפט שביצע את העדכון.

```bash
bash session8/scripts/rollout.sh "$v2_digest"
python session8/scripts/smoke.py "$api" --version v2 --source-revision "$revision"
bash session8/scripts/rollout.sh "$v1_digest"
python session8/scripts/smoke.py "$api" --version v1 --source-revision "$revision"
bash session8/scripts/observe.sh
```

**מסלול מקומי לפי אותם שלבים.** הציגו את הנתיב בקוד והפעילו את שני mock plans מהתכנית בהכנה. עבור החלק המעשי הפעילו את הפקודה הבאה. היא מפעילה Uvicorn על loopback, מחליפה תהליך בין גרסאות, בודקת בריאות/חתימה/תוויות ומסיימת ב־v1. אין בה ALB. בחזרה המקומית נצפתה השורה האחרונה `Verified v1 → v2 → v1`. [תמליל ההרצה](../evidence/local-http.txt)

```bash
python session8/scripts/rehearse.py
```

## 7 · הדמו המסכם והחלטת retraining · שקפים 25–28

עמדו בתחילת שקף 26 עם המודלים שמורים והכלים פתוחים. דקות 0–3: הראו את ריצות MLflow ואת בחירת v2. דקות 3–5: הציגו את ה־commit וה־conclusion של ה־CI. דקות 5–11: העבירו את ההודעות הקבועות ל־API והציגו את זהות הגרסה; בענן מוכן השתמשו ב־smoke ובדמו המקומי ב־rehearse. דקות 11–15: ודאו חזרה ל־v1 וקשרו לקבלת השחרור. אם זמן ההחלפה בענן חורג, הציגו את תמליל החזרה המקומי והסבירו איזה שלב בענן עדיין ממתין.

```bash
python3 -m json.tool session8/evidence/mlflow-runs.json
python3 session8/scripts/evidence.py ci
python session8/scripts/rehearse.py
python3 session8/scripts/evidence.py drift
python session8/scripts/drift.py
```

בשקף 27 פתחו בדפדפן את `session8/.work/drift/monitoring_report.html`. נצפו 20/200 ו־140/200 דגלי URL-like, ואצל Evidently השתנתה אחת משתי העמודות. אורך ההודעות הממוצע בשני החלונות הוא 75.7. השלב הבא הוא לוודא שהחלונות מייצגים ולהשיג תוויות מאומתות תואמות לחיזויים ממדגם מורשה. רק אז משווים precision/recall ומחליטים אם לבחון מועמד נוסף. חלופה ללא חיבור או התקנה היא ה־HTML השמור ממפגש 7. [דו״ח שמור](../../session7/lab4/output/monitoring_report.html) · [הנתונים המסוכמים](../evidence/drift-summary.json)

## 8 · סיום וניקוי

**מקומי.** סקריפטי הבדיקה עוצרים את ה־containers והתהליכים שהם יוצרים. סגרו את השרת הידני ואת ממשק MLflow ב־Ctrl+C. אפשר לשמור את קבלות הגרסה, התמונות המקומיות והדו״ח לשיעור הבא. אין צורך למחוק דבר בתיקיות של מפגשים קודמים.

**הרסני בענן — לאחר אישור מפורש בלבד.** ודאו ששני ה־states הם המקוריים, החשבון והאזור נכונים וה־project, הדלי והמאגר הם הייעודיים לכיתה. שמרו ראיות שצריך לשמר לפני ריקון. השתמשו באותה תיקיית עבודה ובאותו default workspace ששימשו בהקמה. זו הפקודה היחידה בתרגיל שמסירה את הסביבה כולה.

```bash
bash session8/scripts/cleanup.sh
```

הסקריפט מבקש להקליד את שם הפרויקט ומציג תכנית destroy לכל שלב. קראו כל תכנית לפני הקלדת `yes`. תחילה מוסרים service ומשימות, listener, ALB, קבוצת היעדים, תפקידי המשימה, alarm, log group והרשת. לאחר מכן מוסרים המשאבים שב־bootstrap; `force_destroy` ו־`force_delete` מרוקנים את כל גרסאות האובייקטים, delete markers ותמונות ECR של דלי ומאגר הקורס. ספק OIDC משותף שנקרא כ־data source נשאר בניהול החשבון. אם state אבד, שחזרו אותו ובדקו מלאי לפי תגיות לפני כל ניסיון נוסף.

**אימות אחרי ניקוי מאושר.** ודאו שה־state בשני השורשים נקי ממשאבים מנוהלים. בדקו ב־ECS שאין משימה פעילה, ב־EC2 → Load Balancers שאין ALB של הפרויקט, וב־ECR, S3 ו־CloudWatch שהמאגר, הדלי, ה־alarm וקבוצת הלוגים הוסרו. בדקו באותו Region את מלאי התגיות ואת נתוני החיוב כשהם מתעדכנים; דוחות עלות עשויים להתעדכן באיחור. במקרה של שגיאת תלות, השאירו את ה־state במקומו והיעזרו במסמך התקלות.
