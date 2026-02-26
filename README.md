# Timetable Generator

An automated timetable scheduling system built in Python that dynamically assigns courses, instructors, and time slots across multiple sections while handling real-world academic constraints.

---

## 📌 Overview

Developed an automated timetable scheduling system that dynamically assigns courses, instructors, and time slots across multiple sections while handling practical constraints such as credit limits and free periods.

Implemented a busy-slot tracking mechanism to manage faculty availability across sections, eliminating the possibility of an instructor being double-booked at the same time.

Implemented custom scheduling logic for theory and lab sessions, including consecutive slot handling for labs, and generated structured, easy-to-read timetables using the `tabulate` library for administrative usability.

---

## ✨ Features

- **Multi-section support** — Generate timetables for multiple sections simultaneously
- **Theory & Lab handling** — Lab sessions are automatically assigned consecutive time slots
- **Instructor conflict prevention** — No faculty member is ever double-booked across sections
- **Credit-based scheduling** — Classes are distributed according to each course's credit count
- **Auto break assignment** — A break slot is automatically inserted per day per section
- **Shared instructor support** — One instructor can be assigned to multiple sections at the same time
- **File export** — Final timetable is exported to `timetable.txt` in a clean grid format

---

## 🗂️ Project Structure

```
├── timetable.py        # Main script — all logic and entry point
└── timetable.txt       # Auto-generated output file (created on run)
```

---

## ⚙️ How It Works

1. **Input Courses** — Enter course name, credits, instructor(s), and type (Theory/Lab)
2. **Input Config** — Set number of sections, working days, and class ending time
3. **Generate** — Scheduling algorithm assigns slots while respecting all constraints
4. **Export** — Timetable is saved to `timetable.txt` as a formatted grid table

---

## 🧠 Scheduling Logic

| Feature | Detail |
|--------|---------|
| Time slots | 8:00 AM onwards, configurable end time |
| Max classes per day | 2 per course per day |
| Lab sessions | Require 2 consecutive slots |
| Break slot | Auto-assigned at 12:00 PM or 1:00 PM |
| Conflict check | `teacher_busy` map prevents double-booking |
| Credit tracking | `credits_left` ensures all credits are placed |

---

## 🔧 Requirements

```bash
pip install tabulate
```

| Library | Purpose |
|--------|---------|
| `tabulate` | Formats and exports timetable as a grid |
| `random` | Randomizes day/slot order for varied schedules |

---

## 🚀 Usage

```bash
python timetable.py
```

Follow the prompts:

```
Course : Data Structures
Credits: 3
***Instructor name can be multiple...***
Instructor : Dr. Smith, Dr. John
***Type of Course...***
Type (y/n) : n
Added: Data Structures | 3 credits | Theory | Dr. Smith, Dr. John

Another Course (y/n) : n

Sections: 2
Working Days (e.g. 5 for Mon-Fri): 5
Last hour for classes: 4

Timetable has been successfully generated.
```

The output is saved to **`timetable.txt`**.

---

## 📄 Output Format

```
Timetable - Section 1

+-----------+-------+-------+-------+-------+-------+
| Day       | 8AM   | 9AM   | 10AM  | 11AM  | 12PM  |
+-----------+-------+-------+-------+-------+-------+
| Monday    | DS    | DS    | BREAK |       |       |
| Tuesday   |       | OS    |       | DS    |       |
...
```

---

## ⚠️ Constraints & Notes

- A course may display a warning if credits could not be fully placed due to a dense schedule
- Lab sessions always occupy 2 back-to-back slots and count as 1 credit
- Working days range from 1 (Monday only) to 6 (Monday to Saturday)
- Class hours range from 8:00 AM up to a maximum of 8:00 PM
