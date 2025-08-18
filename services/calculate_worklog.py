from datetime import datetime, timedelta

def calculate_work_hours(clock_in_str, clock_out_str):
    fmt = "%Y-%m-%d %H:%M"

    try:
        clock_in = datetime.strptime(clock_in_str, fmt)
        clock_out = datetime.strptime(clock_out_str, fmt)

        # ✅ กรณีขาดงาน: clock_out <= clock_in
        if clock_out <= clock_in:
            return {
                "normal_hours": 0.0,
                "ot_hours": 0.0
            }

    except Exception:
        # ✅ กรณี format ผิด ก็ถือว่าขาดงาน
        return {
            "normal_hours": 0.0,
            "ot_hours": 0.0
        }

    work_start = clock_in.replace(hour=8, minute=0)
    work_end = clock_in.replace(hour=17, minute=0)
    lunch_start = clock_in.replace(hour=12, minute=0)
    lunch_end = clock_in.replace(hour=13, minute=0)

    normal = 0.0
    ot = 0.0

    # OT ก่อนเวลา
    if clock_in < work_start:
        ot += (min(clock_out, work_start) - clock_in).total_seconds() / 3600
        clock_in = max(clock_in, work_start)

    # OT หลังเวลา
    if clock_out > work_end:
        ot += (clock_out - max(clock_in, work_end)).total_seconds() / 3600
        clock_out = min(clock_out, work_end)

    duration = clock_out - clock_in

    # หักพักเที่ยงถ้ามี overlap
    if clock_in < lunch_end and clock_out > lunch_start:
        overlap = min(clock_out, lunch_end) - max(clock_in, lunch_start)
        duration -= overlap

    if duration.total_seconds() < 0:
        duration = timedelta(seconds=0)

    normal = duration.total_seconds() / 3600

    return {
        "normal_hours": round(max(normal, 0), 2),
        "ot_hours": round(max(ot, 0), 2)
    }
