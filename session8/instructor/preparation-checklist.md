# הכנת המרצה וחזרה מוקדמת

הכינו מחשב Linux עם Bash, Python 3.10 (בחזרה 3.10.22), Git ושטח פנוי ל־Docker ולסביבה המדעית. להצגה נדרש קורא PPTX עם תמיכה בעברית. Aptos ו־Aptos Display ישמרו על הפריסה שנבדקה. הסטודנטים צריכים רק לראות את המסך. עבדו משורש `MLOPS/`. התלויות, ספק Terraform ותמונת הבסיס של Docker דורשים רשת בהתקנה הראשונה; לאחר חזרת ההכנה אפשר ללמד את כל השיעור מאותו מחשב ללא רשת.

## יום לפני השיעור

1. פתחו את [המצגת](../presentation/session8.pptx) בתצוגת מציג. בדקו את שקף 20 ואת כיווניות ההערות. עברו על כותרות 14 ו־20 וסמנו אחריהן הפסקה.
2. התקינו את כלי הדמו. תלויות היישום, ה־MLflow ו־Evidently נמצאות במפרט המעבדה; אין צורך להוריד מחדש את הקורפוס.
3. הריצו את הפקודות הבאות לפי הסדר. בכל shell חדש הפעילו מחדש את ה־venv. קבצים מחושבים נכתבים תחת `session8/.work`.
4. פתחו את שני קובצי ה־HTML ואת קבלת v1. התאמנו על הצגת המידע כאשר רשת ה־Wi-Fi מנותקת.
5. אם מתוכננת הדגמת AWS, בקשו אישור נפרד לחשבון, Region, חלון חיוב וניקוי. בלי אישור השתמשו במסלול המקומי ובקוד Terraform. אל תחברו credentials לשירות ההדרכה.
   
```bash
python3.10 -m venv session8/.venv
source session8/.venv/bin/activate
python -m pip install -r session8/app/requirements-lab.txt
mkdir -p session8/.work
python3 session8/scripts/check_session.py --with-guide
python3 session8/scripts/evidence.py all
(cd session8/.work && python ../scripts/train.py --mlflow)
python session8/scripts/approve.py v1
python -m pytest -q session8/app
python session8/scripts/test_cloud_workflow.py
docker version
bash session8/scripts/check-image.sh v1
bash session8/scripts/check-image.sh v2
python session8/scripts/rehearse.py
python session8/scripts/drift.py
```

**בדיקת סיום.** ודאו ש־`rehearse.py` הסתיים ב־v1 אחרי v2, שבשני הסבבים נצפו ham ו־spam, ושה־422 התקבל. ב־`session8/.work/drift/monitoring_report.html` חפשו `has_url` ו־`message_length`. אם מתקבלת שגיאת התקנה, עדיין אפשר לפתוח במחשב ללא סביבה פעילה את [תמליל ה־API](../evidence/local-http.txt), [השוואת המודלים](../evidence/model-comparison.json), [ה־CI הקודם](../evidence/prior-ci.json) ואת [דו״ח Evidently ממפגש 7](../../session7/lab4/output/monitoring_report.html).

## Terraform בחזרה ללא חשבון AWS

השתמשו ב־Terraform 1.16.4 כפי שנבדק, ב־provider AWS 6.66.0 ובשני ה־lockfiles. בשלב זה Terraform מוריד או קורא את הספק המקומי, ואילו `terraform test` משתמש ב־mock providers ובתכניות מדומות. אין צורך ב־tfvars אמיתיים, ב־state של סביבת אמת או ב־AWS CLI כדי להעביר את הסיור. לחזרה הראשונית עם אינטרנט הריצו:

```bash
terraform fmt -check -recursive session8/terraform
for stage in bootstrap service; do
  root="session8/terraform/$stage"
  terraform -chdir="$root" init -backend=false -lockfile=readonly
  terraform -chdir="$root" validate
  terraform -chdir="$root" test -no-color
done
```

ודאו שהתקבלו 3 בדיקות שעברו ב־bootstrap ו־4 ב־service. שמרו את checkout ואת הספריות שכבר אותחלו לחזרה ללא רשת. אם המחשב סגור להורדות השתמשו ב־provider mirror של הארגון וב־lockfile, או עברו לתוצאות השמורות ב־[דו״ח האימות](../VALIDATION.md). בענן מאושר בלבד משתמשים ב־`terraform init` הרגיל וב־plan אמיתי לפי [מסמך ההרצה](demo-runbook.md).

## אם הוזמנה הדגמת ענן

- תאם/י מפעיל אחד שמחזיק בשני ה־states, כולל גיבוי פרטי, ובעל הרשאות לשחזר ולנקות. בדקו את `AWS_PROFILE`, החשבון, ה־Region ויכולת שימוש בשני AZs. בדקו את כתובת היציאה הציבורית המדויקת במקום שבו ייערך השיעור.
- ודאו שחלון התקציב כולל הכנה וניקוי. בדקו את אומדן ארבע השעות מול המחירים באזור. הגדירו את דלי הקורס בלבד ואת שם הפרויקט הייחודי. תעדו היכן לבדוק חיוב לאחר הכיתה. [הנחות עלות](../ARCHITECTURE.md)
- הקימו את ה־bootstrap לפני הפרסום. שמרו version IDs ו־digests אמיתיים לשתי הגרסאות. אם משתמשים ב־GitHub, בדקו את ה־OIDC subject בפועל ואת דרישות האישור בסביבה. אפשר להשתמש במפרסם המקומי.
- השלימו עליות v1 ו־v2 וחזרה ל־v1, בדקו את ה־ALB מאותה רשת ואת נתיבי הלוגים. שמרו רק פלט מסונן של `smoke.py` ונתוני תפעול מותרים. אם אין חלון מספיק לפריסה, העבירו את חלק השירותים עם mock plan ותמליל מקומי.

## עשר דקות לפני תחילת השיעור

פתחו את המצגת, שני טרמינלים מהשורש, קבלת השחרור, `local-http.txt` ודו״ח drift. הקטינו את מספר הלשוניות, הגדילו את הכתב והסתירו פרטי חשבון וחומר פרטי. ודאו שפורט 18080 פנוי ל־rehearse; פורט 8000 משמש את הדמו הידני. בדקו שתמונות v1 ו־v2 מקומיות והופקו באותה חזרה. השתמשו ברשומות במקום להמתין לעדכון Console בזמן השיעור.

## לאחר השיעור

סגרו את התהליכים הידניים, שמרו את הראיות שצריך, ואם נוצרו משאבים בענן פעלו לפי סעיף הניקוי במסמך ההרצה עם אישור מפורש. רשמו את שעת סיום המשאבים בפועל. עצירת התרגול המקומי אינה מפסיקה את החיוב בענן.
