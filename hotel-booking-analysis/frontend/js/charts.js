(function () {
  "use strict";

  const SVG_NS = "http://www.w3.org/2000/svg";

  function svgElement(name, attributes) {
    const element = document.createElementNS(SVG_NS, name);
    Object.entries(attributes || {}).forEach(([key, value]) => element.setAttribute(key, value));
    return element;
  }

  function clearContainer(container) {
    container.replaceChildren();
  }

  function showEmpty(container, message) {
    clearContainer(container);
    const empty = document.createElement("div");
    empty.className = "chart-empty";
    empty.textContent = message || "No data available for this selection.";
    container.append(empty);
  }

  function hasNumericValue(value) {
    return value !== null && value !== undefined && value !== "" && Number.isFinite(Number(value));
  }

  function renderBarChart(container, rows, labelField, valueField, formatter) {
    clearContainer(container);
    const values = rows
      .filter((row) => row[labelField] !== null && hasNumericValue(row[valueField]))
      .sort((a, b) => Number(b[valueField]) - Number(a[valueField]));
    if (!values.length) {
      showEmpty(container);
      return;
    }

    const visible = values.slice(0, 8);
    const width = Math.max(300, container.clientWidth || 440);
    const labelWidth = Math.min(115, Math.max(78, width * 0.29));
    const barArea = width - labelWidth - 57;
    const rowHeight = 24;
    const height = Math.max(visible.length * rowHeight + 8, 92);
    const observedMax = Math.max(...visible.map((row) => Number(row[valueField])));
    const max = observedMax > 0 ? observedMax : 1;
    const svg = svgElement("svg", {
      class: "chart-svg",
      viewBox: `0 0 ${width} ${height}`,
      role: "img",
      "aria-label": `Bar chart of ${valueField} by ${labelField}`,
    });

    visible.forEach((row, index) => {
      const y = index * rowHeight + 3;
      const rawLabel = String(row[labelField]);
      const label = rawLabel.length > 17 ? `${rawLabel.slice(0, 16)}…` : rawLabel;
      const labelText = svgElement("text", { x: 0, y: y + 13, class: "chart-label" });
      labelText.textContent = label;
      const labelTitle = svgElement("title");
      labelTitle.textContent = rawLabel;
      labelText.append(labelTitle);
      svg.append(labelText);

      const barWidth = (Number(row[valueField]) / max) * barArea;
      const bar = svgElement("rect", {
        x: labelWidth,
        y: y + 2,
        width: Math.max(0, barWidth),
        height: 12,
        rx: 4,
        class: "chart-bar",
      });
      const barTitle = svgElement("title");
      barTitle.textContent = `${rawLabel}: ${formatter ? formatter(row[valueField]) : row[valueField]}`;
      bar.append(barTitle);
      svg.append(bar);

      const valueText = svgElement("text", {
        x: labelWidth + barWidth + 6,
        y: y + 12,
        class: "chart-value",
      });
      valueText.textContent = formatter ? formatter(row[valueField]) : String(row[valueField]);
      svg.append(valueText);
    });
    container.append(svg);
  }

  function renderLineChart(container, rows, labelField, valueField) {
    clearContainer(container);
    const values = rows.filter((row) => hasNumericValue(row[valueField]));
    if (!values.length) {
      showEmpty(container);
      return;
    }

    const width = Math.max(360, container.clientWidth || 800);
    const height = 220;
    const left = 34;
    const right = 18;
    const top = 14;
    const bottom = 38;
    const chartWidth = width - left - right;
    const chartHeight = height - top - bottom;
    const max = Math.max(...values.map((row) => Number(row[valueField])), 1);
    const points = values.map((row, index) => {
      const x = values.length === 1 ? left + chartWidth / 2 : left + (index / (values.length - 1)) * chartWidth;
      const y = top + chartHeight - (Number(row[valueField]) / max) * chartHeight;
      return { x, y, row };
    });
    const svg = svgElement("svg", {
      class: "chart-svg",
      viewBox: `0 0 ${width} ${height}`,
      role: "img",
      "aria-label": `Line chart of ${valueField} by ${labelField}`,
    });

    for (let tick = 0; tick <= 4; tick += 1) {
      const y = top + (chartHeight * tick) / 4;
      const value = Math.round(max * (1 - tick / 4));
      const line = svgElement("line", { x1: left, y1: y, x2: width - right, y2: y, class: "chart-axis" });
      const label = svgElement("text", { x: 0, y: y + 3, class: "chart-label" });
      label.textContent = value.toLocaleString();
      svg.append(line, label);
    }

    const path = svgElement("path", {
      d: points.map((point, index) => `${index ? "L" : "M"} ${point.x} ${point.y}`).join(" "),
      class: "chart-line-path",
    });
    svg.append(path);

    const labelStep = Math.max(1, Math.ceil(values.length / 12));
    points.forEach((point, index) => {
      const circle = svgElement("circle", { cx: point.x, cy: point.y, r: 3.5, class: "chart-point" });
      const title = svgElement("title");
      title.textContent = `${point.row[labelField]}: ${Number(point.row[valueField]).toLocaleString()}`;
      circle.append(title);
      svg.append(circle);
      if (index % labelStep === 0 || index === points.length - 1) {
        const label = svgElement("text", {
          x: point.x,
          y: height - 11,
          class: "chart-label",
          "text-anchor": "middle",
        });
        label.textContent = String(point.row[labelField]);
        svg.append(label);
      }
    });
    container.append(svg);
  }

  window.HotelCharts = { renderBarChart, renderLineChart, showEmpty };
})();
