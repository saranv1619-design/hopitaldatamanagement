"use strict";

const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

class MockElement {
  constructor(name) {
    this.name = name;
    this.attributes = {};
    this.children = [];
    this.className = "";
    this.textContent = "";
  }

  append(...children) {
    this.children.push(...children);
  }

  replaceChildren(...children) {
    this.children = children;
  }

  setAttribute(name, value) {
    this.attributes[name] = value;
  }
}

const context = {
  document: {
    createElement: (name) => new MockElement(name),
    createElementNS: (_namespace, name) => new MockElement(name),
  },
  window: {},
};
const script = fs.readFileSync(
  path.join(__dirname, "..", "frontend", "js", "charts.js"),
  "utf8",
);
vm.runInNewContext(script, context);

function container() {
  return {
    children: [],
    clientWidth: 400,
    append(...children) {
      this.children.push(...children);
    },
    replaceChildren(...children) {
      this.children = children;
    },
  };
}

test("bar charts skip undefined values but retain numeric zero", () => {
  const target = container();
  context.window.HotelCharts.renderBarChart(
    target,
    [
      { label: "Unknown", value: null },
      { label: "Zero", value: 0 },
    ],
    "label",
    "value",
  );

  assert.equal(target.children[0].attributes.class, "chart-svg");
  assert.equal(
    target.children[0].children.filter(
      (child) => child.attributes.class === "chart-bar",
    ).length,
    1,
  );
});

test("line charts skip undefined values but retain numeric zero", () => {
  const target = container();
  context.window.HotelCharts.renderLineChart(
    target,
    [
      { label: "Unknown", value: null },
      { label: "Zero", value: 0 },
    ],
    "label",
    "value",
  );

  assert.equal(target.children[0].attributes.class, "chart-svg");
  assert.equal(
    target.children[0].children.filter(
      (child) => child.attributes.class === "chart-point",
    ).length,
    1,
  );
});
