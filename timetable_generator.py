import random
from tabulate import tabulate


ALL_DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
BREAK_CANDIDATES = ['12:00 PM', '1:00 PM']
MAX_PER_DAY = 2

def to_hour(slot):
    time_part, period = slot.split(' ')
    h = int(time_part.split(':')[0])
    if period == 'PM' and h != 12:
        h += 12
    if period == 'AM' and h == 12:
        h = 0
    return h


def build_slots(end_hour_24):
    slots = []
    for h in range(8, end_hour_24 + 1):
        if h < 12:
            slots.append(f"{h}:00 AM")
        elif h == 12:
            slots.append("12:00 PM")
        else:
            slots.append(f"{h - 12}:00 PM")
    return slots


def lab_valid_starts(slots):
    valid = []
    for i in range(len(slots) - 1):
        if to_hour(slots[i + 1]) - to_hour(slots[i]) == 1:
            valid.append(i)
    return valid


def prompt_int(label, default=None, min_val=1, max_val=999):
    while True:
        suffix = f" (default {default})" if default is not None else ""
        raw = input(f"{label}{suffix}: ").strip()
        if raw == '' and default is not None:
            return default
        try:
            val = int(raw)
            if min_val <= val <= max_val:
                return val
            print(f"  Please enter a number between {min_val} and {max_val}.")
        except ValueError:
            print("  Please enter a valid integer.")


def prompt_yes_no(label):
    while True:
        raw = input(f"{label} : ").strip().lower()
        if raw in ('yes', 'y'):
            return True
        if raw in ('no', 'n'):
            return False
        print("  Please enter yes or no.")

def input_courses():
    courses = []
    while True:
        print()
        name = input("Course : ").strip()
        if not name:
            print("  Course cannot be empty.")
            continue

        credits = prompt_int("Credits", min_val=1, max_val=8)

        print("\033[1m\033[30m" + "***Instructor name can be multiple for a particular course so for multiple instructors seperate it using comma.***" + "\033[0m")
        instructors_raw = input("Instructor : ").strip()
        instructors = [i.strip() for i in instructors_raw.split(',') if i.strip()]
        if not instructors:
            print("  At least one instructor is required.")
            continue

        print("\033[1m\033[30m" + "***Type of Course \nIf it is Theory class type 'n' \nElse for Lab class type 'y'.***" + "\033[0m")
        is_lab = prompt_yes_no("Type")

        courses.append({
            'name': name,
            'credits': credits,
            'instructors': instructors,
            'is_lab': is_lab
        })
        print("\033[1m\033[30m" + f"Added: {name}  |  {credits} credits  |  {'Lab' if is_lab else 'Theory'}  |  {', '.join(instructors)}" + "\033[0m")
        
        if not prompt_yes_no("Another Course"):
            break

    return courses

def input_config():

    num_sections = prompt_int("Sections", min_val=1, max_val=8)

    num_days = prompt_int(
        "Working Days (e.g. 5 for Mon-Fri, 6 for Mon-Sat)",
        min_val=1, max_val=6
    )
    active_days = ALL_DAYS[:num_days]
    print("\033[1m\033[30m" + f"Days: {', '.join(active_days)}" + "\033[0m")

    print("\033[1m\033[30m" + "Classes start at 8:00 AM." + "\033[0m")
    print("\033[1m\033[30m" + "Class ending time (e.g. 4 = 4 PM, 6 = 6 PM)." + "\033[0m")
    end_hour_12 = prompt_int(
        "Last hour for classes",
        min_val=1, max_val=8
    )
    end_hour_24 = end_hour_12 + 12
    slots = build_slots(end_hour_24)
    print("\033[1m\033[30m" + f"Time slots: {slots[0]} to {slots[-1]}" + "\033[0m")
    
    return {
        'num_sections': num_sections,
        'active_days': active_days,
        'slots': slots
    }

def generate_timetable(courses, active_days, num_sections, slots):
    valid_starts = lab_valid_starts(slots)

    section_instructor = {}
    for course in courses:
        section_instructor[course['name']] = {}
        if len(course['instructors']) == 1:
            for s in range(num_sections):
                section_instructor[course['name']][s] = course['instructors'][0]
        else:
            shuffled = course['instructors'][:]
            random.shuffle(shuffled)
            for s in range(num_sections):
                section_instructor[course['name']][s] = shuffled[s % len(shuffled)]

    teacher_busy = {}

    def mark_busy(instructor, day, slot):
        teacher_busy.setdefault(instructor, {}).setdefault(day, {})[slot] = True

    def is_busy(instructor, day, slot):
        return teacher_busy.get(instructor, {}).get(day, {}).get(slot, False)

    timetables = []
    for _ in range(num_sections):
        tt = {}
        for day in active_days:
            tt[day] = {slot: None for slot in slots}
        timetables.append(tt)

    for course in courses:
        groups = {}
        for s in range(num_sections):
            inst = section_instructor[course['name']][s]
            groups.setdefault(inst, []).append(s)

        for instructor, section_list in groups.items():
            credits_left = course['credits']
            shared = len(section_list) > 1

            day_order = active_days[:]
            random.shuffle(day_order)
            day_idx = 0

            while credits_left > 0 and day_idx < len(day_order) * 6:
                day = day_order[day_idx % len(day_order)]
                day_idx += 1

                if course['is_lab']:
                    starts = valid_starts[:]
                    random.shuffle(starts)

                    for i in starts:
                        slot_a = slots[i]
                        slot_b = slots[i + 1]

                        if is_busy(instructor, day, slot_a):
                            continue
                        if is_busy(instructor, day, slot_b):
                            continue
                        if not all(
                            timetables[s][day][slot_a] is None and
                            timetables[s][day][slot_b] is None
                            for s in section_list
                        ):
                            continue

                        for s in section_list:
                            timetables[s][day][slot_a] = {
                                'course': course['name'],
                                'instructor': instructor,
                                'is_lab': True,
                                'shared': shared
                            }
                            timetables[s][day][slot_b] = {
                                'course': course['name'],
                                'instructor': instructor,
                                'is_lab': True,
                                'shared': shared
                            }
                        mark_busy(instructor, day, slot_a)
                        mark_busy(instructor, day, slot_b)
                        credits_left -= 1
                        break

                else:
                    
                    want = min(credits_left, MAX_PER_DAY)
                    start_order = list(range(len(slots)))
                    random.shuffle(start_order)
                    placed_today = 0

                    for start_idx in start_order:
                        if placed_today > 0:
                            break
                        consecutive = []
                        for k in range(want):
                            idx = start_idx + k
                            if idx >= len(slots):
                                break
                            if k > 0:
                                gap = to_hour(slots[idx]) - to_hour(slots[idx - 1])
                                if gap != 1:
                                    break
                            slot = slots[idx]
                            if is_busy(instructor, day, slot):
                                break
                            if not all(timetables[s][day][slot] is None for s in section_list):
                                break
                            consecutive.append(slot)

                        if not consecutive:
                            continue

                        for slot in consecutive:
                            for s in section_list:
                                timetables[s][day][slot] = {
                                    'course': course['name'],
                                    'instructor': instructor,
                                    'is_lab': False,
                                    'shared': shared
                                }
                            mark_busy(instructor, day, slot)
                            credits_left -= 1
                            placed_today += 1

            if credits_left > 0:
                print(f"  Warning: {course['name']} ({instructor}) - "
                      f"{credits_left} credit(s) could not be placed. "
                      f"Schedule may be too dense.")

    for tt in timetables:
        for day in active_days:
            first_pick = random.choice(BREAK_CANDIDATES)
            seen = set()
            ordered = []
            for c in [first_pick] + BREAK_CANDIDATES:
                if c not in seen:
                    seen.add(c)
                    ordered.append(c)

            break_slot = None
            for candidate in ordered:
                if candidate in tt[day] and tt[day][candidate] is None:
                    break_slot = candidate
                    break

            if break_slot:
                tt[day][break_slot] = {'is_break': True}

    return timetables, section_instructor

def format_cell(cell):
    if cell is None:
        return ''
    if cell.get('is_break'):
        return 'BREAK'
    lab  = ' [LAB]'    if cell['is_lab'] else ''
    sync = ' [SHARED]' if cell['shared'] else ''
    return f"{cell['course']}{lab}{sync}\n{cell['instructor']}"


def short_slot_label(slot):
    h = to_hour(slot)
    if h < 12:
        return f"{h}AM"
    elif h == 12:
        return "12PM"
    else:
        return f"{h - 12}PM"


def print_instructor_assignments(courses, section_instructor, num_sections):
    for course in courses:
        lab_tag = ' [LAB]' if course['is_lab'] else ''

        by_instructor = {}
        for s in range(num_sections):
            inst = section_instructor[course['name']][s]
            by_instructor.setdefault(inst, []).append(f"Section {s + 1}")

        for inst, secs in by_instructor.items():
            sync = '  (shared - same time slot)' if len(secs) > 1 else ''


def export_all_sections(timetables, active_days, slots, output_file='timetable.txt'):
    short_headers = [short_slot_label(s) for s in slots]
    with open(output_file, 'w', encoding='utf-8') as f:
        for si, tt in enumerate(timetables):
            f.write(f"Timetable - Section {si + 1}\n\n")
            rows = []
            for day in active_days:
                row = [day]
                for slot in slots:
                    row.append(format_cell(tt[day][slot]))
                rows.append(row)
            f.write(tabulate(rows, headers=['Day'] + short_headers, tablefmt='grid'))
            f.write('\n\n')
            if si < len(timetables) - 1:
                f.write('=' * 80 + '\n\n')
    print("\033[1m\033[30m" + f"\nTimetable has been successfully generated." + "\033[0m")


def main():
    courses = input_courses()
    if not courses:
        print("No courses added. Exiting.")
        return

    config       = input_config()
    active_days  = config['active_days']
    num_sections = config['num_sections']
    slots        = config['slots']

    timetables, section_instructor = generate_timetable(
        courses, active_days, num_sections, slots
    )

    print_instructor_assignments(courses, section_instructor, num_sections)

    export_all_sections(timetables, active_days, slots)


if __name__ == '__main__':
    main()