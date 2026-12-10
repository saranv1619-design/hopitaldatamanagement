(function () {
  "use strict";

  const numberFormat = new Intl.NumberFormat(undefined, { maximumFractionDigits: 0 });
  const moneyFormat = new Intl.NumberFormat(undefined, { maximumFractionDigits: 2 });
  const percentFormat = new Intl.NumberFormat(undefined, { style: "percent", maximumFractionDigits: 1 });
  const byId = (id) => document.getElementById(id);
  let dashboard;

  function filtered(rows) {
    const year = byId("year-filter").value;
    const hotel = byId("hotel-filter").value;
    return rows.filter((row) => {
      const yearMatches = !year || String(row.year) === year;
      const hotelMatches = !hotel || row.hotel === hotel;
      return yearMatches && hotelMatches;
    });
  }

  function combine(rows) {
    const totals = rows.reduce((result, row) => {
      ["bookings", "cancellations", "cancellation_observations", "repeat_guest_bookings", "repeat_guest_observations", "completed", "adr_sum", "adr_count", "estimated_room_revenue", "weekend_nights", "weekday_nights"].forEach((key) => {
        result[key] = (result[key] || 0) + (Number(row[key]) || 0);
      });
      return result;
    }, {});
    totals.cancellation_rate = totals.cancellation_observations ? totals.cancellations / totals.cancellation_observations : null;
    totals.repeat_guest_booking_share = totals.repeat_guest_observations ? totals.repeat_guest_bookings / totals.repeat_guest_observations : null;
    totals.average_adr = totals.adr_count ? totals.adr_sum / totals.adr_count : null;
    return totals;
  }

  function selectedPerformance(metrics) {
    const year = byId("year-filter").value;
    const hotel = byId("hotel-filter").value;
    if (year && hotel) {
      return metrics.performance_by_year_hotel.find((row) => String(row.year) === year && row.hotel === hotel) || combine([]);
    }
    if (year) {
      return metrics.performance_by_year.find((row) => String(row.year) === year) || combine([]);
    }
    if (hotel) {
      return metrics.performance_by_hotel.find((row) => row.hotel === hotel) || combine([]);
    }
    return metrics.performance_all[0] || combine([]);
  }

  function sumBy(rows, labelField, valueField) {
    const totals = new Map();
    rows.forEach((row) => {
      if (row[labelField] === null || row[labelField] === undefined) return;
      const label = String(row[labelField]);
      const previous = totals.get(label) || { [labelField]: label, [valueField]: 0 };
      previous[valueField] += Number(row[valueField]) || 0;
      totals.set(label, previous);
    });
    return Array.from(totals.values());
  }

  function aggregateBreakdown(rows, categoryField) {
    const grouped = new Map();
    rows.forEach((row) => {
      if (row[categoryField] === null || row[categoryField] === undefined) return;
      const key = String(row[categoryField]);
      const item = grouped.get(key) || {
        [categoryField]: key,
        bookings: 0,
        cancellations: 0,
        cancellation_observations: 0,
        cancellation_rate: 0,
        weekend_nights: 0,
        weekday_nights: 0,
        estimated_room_revenue: 0,
        adr_sum: 0,
        adr_count: 0,
      };
      item.bookings += Number(row.bookings) || 0;
      item.cancellations += Number(row.cancellations) || 0;
      item.cancellation_observations += Number(row.cancellation_observations) || 0;
      item.weekend_nights += Number(row.weekend_nights) || 0;
      item.weekday_nights += Number(row.weekday_nights) || 0;
      item.estimated_room_revenue += Number(row.estimated_room_revenue) || 0;
      item.adr_sum += Number(row.adr_sum) || 0;
      item.adr_count += Number(row.adr_count) || 0;
      grouped.set(key, item);
    });
    return Array.from(grouped.values()).map((item) => {
      item.cancellation_rate = item.cancellation_observations ? item.cancellations / item.cancellation_observations : null;
      item.average_adr = item.adr_count ? item.adr_sum / item.adr_count : null;
      return item;
    });
  }

  function setText(id, value) {
    byId(id).textContent = value;
  }

  function renderKpis(metrics) {
    const result = selectedPerformance(metrics);
    setText("kpi-bookings", numberFormat.format(result.bookings || 0));
    setText("kpi-completed", numberFormat.format(result.completed || 0));
    setText("kpi-canceled", numberFormat.format(result.cancellations || 0));
    setText("kpi-cancellation", result.cancellation_rate === null ? "—" : percentFormat.format(result.cancellation_rate));
    setText("kpi-adr", result.average_adr === null ? "—" : moneyFormat.format(result.average_adr));
    setText("kpi-revenue", moneyFormat.format(result.estimated_room_revenue || 0));
    setText("kpi-repeat", result.repeat_guest_booking_share === null ? "—" : percentFormat.format(result.repeat_guest_booking_share));
  }

  function monthlyAggregates(metrics) {
    const rows = filtered(metrics.monthly_trend);
    const monthly = new Map();
    rows.forEach((row) => {
      const key = `${row.year}-${String(row.arrival_month).padStart(2, "0")}`;
      const item = monthly.get(key) || { period: key, bookings: 0, adr_sum: 0, adr_count: 0, revenue: 0 };
      item.bookings += Number(row.bookings) || 0;
      item.adr_sum += Number(row.adr_sum) || 0;
      item.adr_count += Number(row.adr_count) || 0;
      item.revenue += Number(row.estimated_room_revenue) || 0;
      monthly.set(key, item);
    });
    return Array.from(monthly.values())
      .map((item) => ({ ...item, average_adr: item.adr_count ? item.adr_sum / item.adr_count : null }))
      .sort((a, b) => a.period.localeCompare(b.period));
  }

  function renderCharts(metrics) {
    const segmentRows = aggregateBreakdown(filtered(metrics.by_market_segment), "market_segment");
    HotelCharts.renderBarChart(byId("segment-chart"), segmentRows, "market_segment", "bookings", (value) => numberFormat.format(value));
    HotelCharts.renderBarChart(byId("segment-cancel-chart"), segmentRows, "market_segment", "cancellations", (value) => numberFormat.format(value));

    const leadRows = aggregateBreakdown(filtered(metrics.by_lead_time), "lead_time_bucket")
      .map((row) => ({ ...row, rate: row.cancellation_rate }))
      .sort((a, b) => ["0-7 days", "8-30 days", "31-90 days", "91-180 days", "181-365 days", "366+ days"].indexOf(a.lead_time_bucket) - ["0-7 days", "8-30 days", "31-90 days", "91-180 days", "181-365 days", "366+ days"].indexOf(b.lead_time_bucket));
    HotelCharts.renderBarChart(byId("lead-chart"), leadRows, "lead_time_bucket", "rate", (value) => percentFormat.format(value));

    const hotelRows = aggregateBreakdown(filtered(metrics.by_hotel), "hotel");
    HotelCharts.renderBarChart(byId("hotel-chart"), hotelRows, "hotel", "bookings", (value) => numberFormat.format(value));

    const customerRows = aggregateBreakdown(filtered(metrics.by_customer_type), "customer_type");
    HotelCharts.renderBarChart(byId("customer-chart"), customerRows, "customer_type", "bookings", (value) => numberFormat.format(value));

    const depositRows = aggregateBreakdown(filtered(metrics.by_deposit_type), "deposit_type");
    HotelCharts.renderBarChart(byId("deposit-chart"), depositRows, "deposit_type", "cancellation_rate", (value) => percentFormat.format(value));

    const channelRows = aggregateBreakdown(filtered(metrics.by_distribution_channel), "distribution_channel");
    HotelCharts.renderBarChart(byId("channel-chart"), channelRows, "distribution_channel", "bookings", (value) => numberFormat.format(value));
    HotelCharts.renderBarChart(byId("channel-risk-chart"), channelRows, "distribution_channel", "cancellation_rate", (value) => percentFormat.format(value));

    const countryRows = aggregateBreakdown(filtered(metrics.by_country), "country");
    HotelCharts.renderBarChart(byId("country-chart"), countryRows, "country", "bookings", (value) => numberFormat.format(value));

    const allocations = new Map();
    filtered(metrics.by_room_allocation).forEach((row) => {
      const label = row.reserved_room_type === row.assigned_room_type ? "Same room type" : "Different room type";
      allocations.set(label, (allocations.get(label) || 0) + Number(row.bookings || 0));
    });
    HotelCharts.renderBarChart(
      byId("room-chart"),
      Array.from(allocations, ([room_allocation, bookings]) => ({ room_allocation, bookings })),
      "room_allocation",
      "bookings",
      (value) => numberFormat.format(value),
    );

    const reservedRooms = aggregateBreakdown(filtered(metrics.by_reserved_room), "reserved_room_type");
    HotelCharts.renderBarChart(byId("room-demand-chart"), reservedRooms, "reserved_room_type", "bookings", (value) => numberFormat.format(value));

    const requests = new Map();
    filtered(metrics.by_special_requests).forEach((row) => {
      const label = String(row.total_of_special_requests ?? "Unknown");
      requests.set(label, (requests.get(label) || 0) + Number(row.bookings || 0));
    });
    HotelCharts.renderBarChart(
      byId("requests-chart"),
      Array.from(requests, ([request_count, bookings]) => ({ request_count: `${request_count} requests`, bookings })),
      "request_count",
      "bookings",
      (value) => numberFormat.format(value),
    );

    const performance = selectedPerformance(metrics);
    HotelCharts.renderBarChart(
      byId("stay-chart"),
      [
        { stay_type: "Weekend nights / booking", nights: performance.bookings ? performance.weekend_nights / performance.bookings : 0 },
        { stay_type: "Weekday nights / booking", nights: performance.bookings ? performance.weekday_nights / performance.bookings : 0 },
      ],
      "stay_type",
      "nights",
      (value) => Number(value).toFixed(2),
    );

    const quarterRows = aggregateBreakdown(filtered(metrics.by_quarter), "arrival_quarter")
      .map((row) => ({ ...row, quarter_label: row.arrival_quarter === null ? "Unknown" : `Q${row.arrival_quarter}` }))
      .sort((a, b) => Number(a.arrival_quarter) - Number(b.arrival_quarter));
    HotelCharts.renderBarChart(byId("quarter-chart"), quarterRows, "quarter_label", "bookings", (value) => numberFormat.format(value));

    const monthly = monthlyAggregates(metrics);
    HotelCharts.renderLineChart(byId("booking-trend"), monthly, "period", "bookings");
    HotelCharts.renderLineChart(byId("adr-chart"), monthly, "period", "average_adr");
    HotelCharts.renderLineChart(byId("revenue-chart"), monthly, "period", "revenue");
  }

  function renderQuality(metadata) {
    const quality = metadata.quality;
    setText(
      "quality-summary",
      `${numberFormat.format(metadata.source_rows)} rows · ${metadata.source_columns.length} source columns · ${numberFormat.format(quality.duplicate_rows)} exact duplicate rows`,
    );
    const exploration = metadata.exploration;
    setText(
      "quality-dates",
      exploration.first_arrival_date
        ? `Arrival coverage: ${exploration.first_arrival_date} to ${exploration.last_arrival_date}`
        : "No valid arrival dates found.",
    );

    const missingList = byId("missing-list");
    missingList.replaceChildren();
    const missing = Object.entries(quality.missing_values);
    if (!missing.length) {
      const item = document.createElement("li");
      item.textContent = "No missing values detected.";
      missingList.append(item);
    } else {
      missing.forEach(([column, count]) => {
        const item = document.createElement("li");
        item.textContent = `${column}: ${numberFormat.format(count)}`;
        missingList.append(item);
      });
    }

    const checksList = byId("checks-list");
    checksList.replaceChildren();
    const checks = Object.entries(quality.consistency_checks);
    if (!checks.length) {
      const item = document.createElement("li");
      item.textContent = "No checks available.";
      checksList.append(item);
    } else {
      checks.forEach(([name, count]) => {
        const item = document.createElement("li");
        item.textContent = `${name.replaceAll("_", " ")}: ${numberFormat.format(count)}`;
        checksList.append(item);
      });
    }

    const dtypeList = byId("dtype-list");
    dtypeList.replaceChildren();
    Object.entries(metadata.dtypes).forEach(([column, dtype]) => {
      const item = document.createElement("li");
      item.textContent = `${column}: ${dtype}`;
      dtypeList.append(item);
    });
  }

  function render() {
    renderKpis(dashboard.metrics);
    renderCharts(dashboard.metrics);
  }

  function populateFilters(metadata) {
    const years = metadata.exploration.arrival_years || [];
    const hotels = metadata.exploration.hotel_values || [];
    years.forEach((year) => {
      const option = document.createElement("option");
      option.value = String(year);
      option.textContent = String(year);
      byId("year-filter").append(option);
    });
    hotels.forEach((hotel) => {
      const option = document.createElement("option");
      option.value = hotel;
      option.textContent = hotel;
      byId("hotel-filter").append(option);
    });
  }

  async function start() {
    try {
      const response = await fetch("assets/dashboard_data.json", { cache: "no-store" });
      if (!response.ok) throw new Error(`Dashboard data request failed (${response.status}).`);
      dashboard = await response.json();
      if (!dashboard.metrics || !dashboard.metadata) throw new Error("Dashboard data is missing required sections.");
    } catch (error) {
      byId("load-error").hidden = false;
      setText("dataset-caption", "Dashboard data is unavailable.");
      byId("load-error").textContent = `Dashboard data could not be loaded. Run python -m backend.main from the project folder, then refresh. Details: ${error.message}`;
      console.error("Unable to load hotel dashboard data:", error);
      return;
    }

    populateFilters(dashboard.metadata);
    renderQuality(dashboard.metadata);
    setText(
      "dataset-caption",
      `${numberFormat.format(dashboard.metadata.source_rows)} bookings · ${dashboard.metadata.exploration.first_arrival_date || "arrival date unavailable"} to ${dashboard.metadata.exploration.last_arrival_date || "arrival date unavailable"}`,
    );
    byId("dashboard-content").hidden = false;
    byId("year-filter").addEventListener("change", render);
    byId("hotel-filter").addEventListener("change", render);
    try {
      render();
    } catch (error) {
      byId("load-error").hidden = false;
      byId("load-error").textContent = `Dashboard data loaded, but chart rendering failed: ${error.message}`;
      console.error("Unable to render hotel dashboard charts:", error);
    }
  }

  start();
})();
