from django.shortcuts import render
from django.db.models import Avg, Sum
from .models import OEERecord
from datetime import datetime


def dashboard_view(request):
    qs = OEERecord.objects.all()

    # ================= FILTERS =================
    line = request.GET.get("line")
    shift = request.GET.get("shift")
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")

    if line:
        qs = qs.filter(line=line)

    if shift:
        qs = qs.filter(shift=shift)

    # ✅ SAFE DATE FILTER (works for DateTimeField + SQL Server)
    if start_date and end_date:
        qs = qs.filter(date__date__range=[start_date, end_date])

    # ================= KPI =================
    kpis = qs.aggregate(
        oee=Avg("oee"),
        availability=Avg("availability"),
        performance=Avg("performance"),
        quality=Avg("quality"),
    )

    total_records = qs.count()

    # ================= TABLE 1: Station × Shift =================
    summary = qs.values("station", "shift").annotate(
        avg_oee=Avg("oee"),
        total_oee=Sum("oee")
    ).order_by("station", "shift")

    # ================= TABLE 2: Line Summary =================
    line_summary = qs.values("line").annotate(
        availability=Avg("availability"),
        performance=Avg("performance"),
        quality=Avg("quality"),
    ).order_by("line")

    # ================= CHART 1: OEE BY STATION =================
    bar_qs = qs.values("station").annotate(avg_oee=Avg("oee")).order_by("station")
    bar_labels = [x["station"] for x in bar_qs]
    bar_values = [round(float(x["avg_oee"]), 2) for x in bar_qs]

    # ================= CHART 2: OEE BY LINE =================
    line_bar_qs = qs.values("line").annotate(avg_oee=Avg("oee")).order_by("line")
    line_bar_labels = [x["line"] for x in line_bar_qs]
    line_bar_values = [round(float(x["avg_oee"]), 2) for x in line_bar_qs]

    # ================= CHART 3: DAILY OEE TREND =================
    trend_qs = qs.values("date").annotate(avg_oee=Avg("oee")).order_by("date")
    trend_labels = [x["date"].strftime("%Y-%m-%d") for x in trend_qs]
    trend_values = [round(float(x["avg_oee"]), 2) for x in trend_qs]

    # ================= CHART 4: APQ TREND =================
    apq_qs = qs.values("date").annotate(
        availability=Avg("availability"),
        performance=Avg("performance"),
        quality=Avg("quality"),
    ).order_by("date")

    availability_series = [round(float(x["availability"]), 2) for x in apq_qs]
    performance_series = [round(float(x["performance"]), 2) for x in apq_qs]
    quality_series = [round(float(x["quality"]), 2) for x in apq_qs]

    # ================= CHART 5: PIE (OEE DISTRIBUTION) =================
    good = qs.filter(oee__gte=0.85).count()
    average = qs.filter(oee__gte=0.6, oee__lt=0.85).count()
    poor = qs.filter(oee__lt=0.6).count()
    pie_data = [good, average, poor]

    # ================= CHART 6: PARETO =================
    pareto_qs = qs.values("station").annotate(
        loss=1 - Avg("oee")
    ).order_by("-loss")[:5]

    pareto_labels = [x["station"] for x in pareto_qs]
    pareto_values = [round(float(x["loss"]), 2) for x in pareto_qs]

    # ================= DROPDOWNS =================
    lines = OEERecord.objects.values_list("line", flat=True).distinct()
    shifts = OEERecord.objects.values_list("shift", flat=True).distinct()

    context = {
        "kpis": kpis,
        "total_records": total_records,

        "summary": summary,
        "line_summary": line_summary,

        "bar_labels": bar_labels,
        "bar_values": bar_values,

        "line_bar_labels": line_bar_labels,
        "line_bar_values": line_bar_values,

        "trend_labels": trend_labels,
        "trend_values": trend_values,

        "availability_series": availability_series,
        "performance_series": performance_series,
        "quality_series": quality_series,

        "pie_data": pie_data,
        "pareto_labels": pareto_labels,
        "pareto_values": pareto_values,

        "lines": lines,
        "shifts": shifts,
    }

    return render(request, "oee/dashboard.html", context)
