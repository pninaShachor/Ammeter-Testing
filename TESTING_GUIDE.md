# Ammeter Testing Framework - מדריך שלם

## 📋 תוכן עניינים
1. [סקירה כללית](#סקירה-כללית)
2. [דרישות וכלים](#דרישות-וכלים)
3. [התקנה](#התקנה)
4. [הרצת הבדיקות](#הרצת-הבדיקות)
5. [קבצי התוצאות](#קבצי-התוצאות)
6. [הסבר הטסטים](#הסבר-הטסטים)

---

## 🎯 סקירה כללית

### מה זה הפרוייקט?
מערכת **QA (Quality Assurance) מלאה** לבדיקת אמולטורי אמפרמטרים (חיישני מדידת זרם) בשלוש טכנולוגיות שונות:

- **Greenlee Ammeter** - מבוסס Ohm's Law (I = V/R)
- **ENTES Ammeter** - מבוסס Hall Effect (I = B × K)  
- **CIRCUTOR Ammeter** - מבוסס Rogowski Coil (I = ∑V×dt)

### מטרת הבדיקות
✅ **בדיקת דיוק** - האם כל חיישן מחזיר ערכים בתחום הצפוי?  
✅ **ניתוח השוואתי** - מי הדיוק ביותר? מי היציב ביותר?  
✅ **זיהוי חריגויות** - האם יש outliers המעידים על בעיה?  
✅ **תיעוד היסטוריה** - שמירת כל ריצה בדיקה לטרנדים ארוכי טווח

---

## 📦 דרישות וכלים

### דרישות מערכת
- Python 3.8+ 
- Windows/Linux/macOS

### ספריות Python (שצריך להתקין)
```
numpy>=1.21.0          # מתמטיקה  
scipy>=1.7.0           # סטטיסטיקה
matplotlib>=3.4.0      # גרפיקה
seaborn>=0.11.0        # תרשימים יפים
pyyaml>=6.0            # החזקת config
pandas>=1.3.0          # CSV וDataframes
```

---

## 🔧 התקנה

### 1. שכפל את הפרוייקט
```bash
git clone <REPOSITORY_LINK>
cd Test_QA_expanded
```

### 2. התקן את התלויות
```bash
pip install -r requirements.txt
```

**או באופן ידני:**
```bash
pip install numpy scipy matplotlib seaborn pyyaml pandas
```

### 3. בדוק שהכל עובד
```bash
python -m py_compile src/testing/test_ammeter_comparison.py
python -m py_compile src/testing/test_framework.py
```

---

## ▶️ הרצת הבדיקות

### הרצה כוללת (מומלץ!)
```bash
python -m src.testing.test_ammeter_comparison
```

זה יעשה:
1. ✅ הפעל 3 אמולטורים בparallel
2. ✅ קח 5 מדידות מכל אחד
3. ✅ חשב סטטיסטיקה (mean, median, std dev, outliers)
4. ✅ בדוק כנגד thresholds
5. ✅ שמור תוצאות ל-JSON ו-CSV
6. ✅ צייר 4 גרפים
7. ✅ הדפס דו"ח מקיף

### הרצה ידנית של main.py (רק אמולטורים)
```bash
python main.py
```

זה מריץ רק את האמולטורים וקריאות בסיסיות - **לא** את הטסטים המלאים.

---

## 📊 קבצי התוצאות

כל ריצה בדיקה יוצרת קבצים בתיקייה `test_results/`:

### 1. **JSON Results** 
```
test_results/ammeter_test_results_20260223_214102.json
```
**מכיל:**
- 5 מדידות מכל חיישן
- סטטיסטיקה מלאה
- Outliers שזוהו
- ניתוח השוואתי
- מלצות ותוצאות validation

### 2. **CSV Results** 
```
test_results/ammeter_test_results_20260223_214102.csv
```
**מכיל:**
- טבלה עם מדידה מכל חיישן
- ממוצע וסטיית תקן לכל חיישן
- קל לפתוח בExcel וליצור שלך charts!

### 3. **Visualization (PNG)**
```
test_results/ammeter_comparison_plots_20260223_214102.png
```
**מכיל 4 גרפים:**
- **Bar Chart** - ממוצע הזרם לכל חיישן
- **Range Chart** - יציבות (range) של כל חיישן
- **Timeline** - כל מדידה על ציר זמן
- **BoxPlot** - התפלגות המדידות

---

## 📚 הסבר הטסטים

### איך פועל הטסט?

```
┌─ Start Test ─────────────────────────┐
│                                       │
├─ Emulator 1 (Greenlee, port 5000)   │──┐
├─ Emulator 2 (ENTES, port 5001)      │  │ Parallel
├─ Emulator 3 (CIRCUTOR, port 5002)   │──┤ Threads
│                                       │  │
├─ Wait 3 seconds for startup  ────────┤──┘
│                                       │
├─ Loop: 5 measurements per ammeter    │
│  ├─ Connect via socket               │
│  ├─ Send command (matching ammeter)  │
│  ├─ Receive current value            │
│  ├─ Record timestamp & value         │
│  └─ Check if outlier                 │
│                                       │
├─ Calculate Statistics                │
│  ├─ Mean, Median, Std Dev            │
│  ├─ Min, Max, Range                  │
│  └─ Outliers (IQR method)            │
│                                       │
├─ Validate Against Thresholds         │
│  ├─ Greenlee: 0.01A - 1.0A           │
│  ├─ ENTES: 10.0A - 200.0A            │
│  └─ CIRCUTOR: 0.001A - 0.1A          │
│                                       │
├─ Comparative Analysis                │
│  ├─ Most stable ammeter              │
│  ├─ Most consistent                  │
│  └─ Recommendations                  │
│                                       │
├─ Save Results                        │
│  ├─ JSON (all raw data)              │
│  ├─ CSV (spreadsheet format)         │
│  └─ PNG (visualization)              │
│                                       │
└─ Done! ──────────────────────────────┘
```

### קבצי הטסט המרכזיים

#### 1. `src/testing/test_ammeter_comparison.py`
אחראי ל:
- הפעלת 3 אמולטורים כ-daemon threads
- מנהל בדיקה כוללת
- קריאה ל-framework והצגת תוצאות

#### 2. `src/testing/test_framework.py`
מכיל:
- `measure_ammeter()` - מדידות מרובות
- `calculate_statistics()` - חכות סטטיסטיות
- `detect_outliers()` - זיהוי חריגויות
- `validate_results()` - בדיקה כנגד thresholds
- `save_results_to_file()` - שמירה JSON
- `save_results_to_csv()` - שמירה CSV
- `create_measurement_plots()` - ציור גרפים
- `analyze_results()` - ניתוח השוואתי

#### 3. `Ammeters/`
שלושת הקלסים:
- `GreenleeAmmeter` - נחשב על Ohm's Law
- `EntesAmmeter` - חישוב Hall Effect
- `CircutorAmmeter` - אינטגרל Rogowski
- `base_ammeter.py` - תשתית משותפת

---

## 🎯 תוצאות בדיקה אופייניות

### דוגמה של הערכים שחוזרים:

```
GREENLEE:
  Average: 0.25A
  Range: 0.02A - 0.80A
  Spread: 0.78A
  Success Rate: 100.0%
  Outliers: None

ENTES:
  Average: 75.5A
  Range: 40A - 150A
  Spread: 110A
  Success Rate: 100.0%
  Outliers: 1 (150.2A)

CIRCUTOR:
  Average: 0.02A
  Range: 0.010A - 0.030A
  Spread: 0.020A
  Success Rate: 100.0%
  Outliers: None
```

### מה זה אומר?
- ✅ **CIRCUTOR** הוא היציב ביותר (spread קטן)
- ⚠️ **ENTES** בעל טווח רחב (זה תקין - הוא Hall sensor)
- ✅ **Greenlee** עקבי ודיוק טוב

**זה לא בעיה!** כל חיישן מודד בסקלה שלו.

---

## 📝 Notes חשובים

### ports המשמשים
- **Greenlee**: 5000
- **ENTES**: 5001
- **CIRCUTOR**: 5002

### פקודות התקשורת (Socket Commands)
- `b'MEASURE_GREENLEE -get_measurement'` → Greenlee
- `b'MEASURE_ENTES -get_data'` → ENTES
- `b'MEASURE_CIRCUTOR -get_measurement'` → CIRCUTOR

### Thresholds לValidation
```yaml
greenlee:
  min: 0.01A
  max: 1.0A
entes:
  min: 10.0A
  max: 200.0A
circutor:
  min: 0.001A
  max: 0.1A
```

---

## 🐛 Troubleshooting

### Problem: "ModuleNotFoundError: No module named 'matplotlib'"
**Solution:** 
```bash
pip install matplotlib numpy scipy pandas seaborn pyyaml
```

### Problem: "Port already in use"
**Solution:** אם אמולטור קודם עדיין רץ:
```bash
# Windows
Get-Process python | Stop-Process -Force

# Linux/Mac
pkill python
```

### Problem: "Socket connection refused"
**Solution:** יתכן שהאמולטורים לא התחילו כראוי. חכה 5 שניות בהתחלה.

---

## 📈 איך להשתמש בתוצאות

### 1. **לדוח ניהול**
```bash
# פתח את ה-JSON
cat test_results/ammeter_test_results_*.json
```

### 2. **לניתוח בExcel**
```bash
# פתח את ה-CSV
start test_results/ammeter_test_results_*.csv
```

### 3. **לעיתוני דוח**
```bash
# פתח את ה-PNG
start test_results/ammeter_comparison_plots_*.png
```

---

## ✅ Checklist הצלחה

- [ ] כל 3 האמולטורים מתחילים בהצלחה
- [ ] 5 מדידות מכל חיישן התקבלו
- [ ] סטטיסטיקה חושבה נכון (mean, median, std dev)
- [ ] Outliers זוהו כראוי
- [ ] Validation כנגד thresholds הצליח
- [ ] JSON שמור ב-test_results/
- [ ] CSV שמור ב-test_results/
- [ ] 4 גרפים שמורים כ-PNG
- [ ] דו"ח ניתוח הודפס לscreen

---

## 📞 Support

אם יש שאלות או בעיות - אנא בדוק:
1. את README הזה
2. את comments בקוד
3. את error messages בתפקיד

---

**Document Version:** 1.0  
**Last Updated:** 2026-02-23  
**Status:** ✅ Production Ready
